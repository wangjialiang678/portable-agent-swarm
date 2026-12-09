"""Owner-only directed-message details never cross the shared view boundary."""

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
BOARD_CLI = SCRIPTS / "swarm_board.py"
OWNER_HEADER = "X-Swarm-Owner"
SHARE_TOKEN = "shared-token-for-message-details"
OWNER_TOKEN = "owner-token-for-directed-message-details"
PRIVATE_SUMMARY = "只给板主看的交接摘要"
PRIVATE_BODY = "PRIVATE_MESSAGE_BODY_SENTINEL\n完整私信的第二行与后续细节。"
sys.path.insert(0, str(SCRIPTS))

import swarm_view  # noqa: E402


class DirectMessageDetailsTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-owner-view-")
        self.addCleanup(self.temporary.cleanup)
        self.state_home = Path(self.temporary.name) / "state"
        self.state_home.mkdir(mode=0o700)
        self.environment = dict(os.environ, SWARM_STATE_HOME=str(self.state_home))

    def run_cli(self, *args, check=True):
        result = subprocess.run(
            [sys.executable, str(BOARD_CLI), *map(str, args)],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if check and result.returncode:
            self.fail(f"board CLI exited {result.returncode}: {result.stderr.strip()}")
        return result

    def new_board(self, chat):
        return Path(self.run_cli("init", "--host", "codex", "--chat", chat).stdout.strip())

    def start(self, database, key):
        return json.loads(self.run_cli(
            "start", database, "--key", key, "--title", key,
        ).stdout)

    def post(self, database, run_id, sender, recipient, kind, text, summary=None):
        args = [
            "post", database, "--run", run_id, "--sender", sender, "--to", recipient,
            "--kind", kind, "--text", text,
        ]
        if summary is not None:
            args.extend(("--summary", summary))
        result = self.run_cli(*args)
        return int(result.stdout.strip())

    def start_server(self, database):
        server = swarm_view.ThreadingHTTPServer(("127.0.0.1", 0), swarm_view.ViewHandler)
        server.database = database
        server.host = f"127.0.0.1:{server.server_port}"
        server.token = SHARE_TOKEN
        server.owner_token = OWNER_TOKEN
        server.instance = None
        server.codex_thread = None
        server.chat_host = "codex"
        server.database_key = None
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.stop_server, server, thread)
        return server

    @staticmethod
    def stop_server(server, thread):
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

    def request(self, server, path, *, owner_token=None):
        headers = {OWNER_HEADER: owner_token} if owner_token is not None else {}
        request = Request(f"http://127.0.0.1:{server.server_port}{path}", headers=headers)
        try:
            with urlopen(request, timeout=5) as response:
                body = response.read().decode("utf-8")
                return response.status, json.loads(body) if body else None
        except HTTPError as error:
            body = error.read().decode("utf-8")
            return error.code, body

    def test_short_messages_keep_all_sentences_in_the_owner_lead(self):
        for text in (
            "请补上候选人原话。",
            "请补上候选人原话。再核对跨轮重复题。",
            "先读二面记录。\n再核对终面重复题。",
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    swarm_view.present_private_message(text, None),
                    {"lead": text, "detailStart": None},
                )

    def test_short_technical_tail_is_shown_only_after_the_lead(self):
        lead = "三个工具均已接通。"
        text = lead + "两份清单一致，哈希 4858e893a47f。"
        self.assertEqual(
            swarm_view.present_private_message(text, None),
            {
                "lead": lead,
                "detailStart": len(lead.encode("utf-16-le")) // 2,
            },
        )

    def test_owner_summary_and_single_event_detail_are_separate_from_shared_api(self):
        database = self.new_board("owner-boundary")
        run = self.start(database, "owner-run-1")
        run_id = run["run_id"]
        direct_id = self.post(
            database, run_id, "coordinator", "@alice", "message", PRIVATE_BODY, PRIVATE_SUMMARY,
        )
        handoff_id = self.post(
            database, run_id, "coordinator", "@bob", "handoff", "PRIVATE_HANDOFF_BODY",
            "仅板主可见的派单摘要",
        )
        excerpt_text = "First sentence. PRIVATE_EXCERPT_BODY_SENTINEL\nLonger private detail."
        excerpt_id = self.post(
            database, run_id, "alice", "@coordinator", "message", excerpt_text,
        )
        broadcast_id = self.post(
            database, run_id, "coordinator", "@all", "message", "Public broadcast body",
        )
        system_id = self.post(
            database, run_id, "coordinator", "@alice", "item", "Private-looking system event",
        )
        other_run = self.start(database, "owner-run-2")
        other_run_id = other_run["run_id"]
        other_id = self.post(
            database, other_run_id, "coordinator", "@alice", "message", "Other round body",
            "Other round summary",
        )

        before_invalid_posts = self.run_cli("read", database, "--run", run_id).stdout.splitlines()
        for extra_args in (
            ("--to", "@all", "--kind", "message", "--text", "must not persist", "--summary", "bad"),
            ("--to", "@alice", "--kind", "item", "--text", "must not persist", "--summary", "bad"),
            ("--to", "@alice", "--kind", "message", "--text", "must not persist", "--summary", "   "),
        ):
            invalid = self.run_cli(
                "post", database, "--run", run_id, "--sender", "coordinator", *extra_args,
                check=False,
            )
            self.assertEqual(invalid.returncode, 1)
        after_invalid_posts = self.run_cli("read", database, "--run", run_id).stdout.splitlines()
        self.assertEqual(len(after_invalid_posts), len(before_invalid_posts))

        summaries = json.loads(self.run_cli(
            "message-summaries", database, "--run", run_id,
        ).stdout)
        by_event = {item["event_id"]: item["summary"] for item in summaries}
        self.assertEqual(by_event[direct_id], PRIVATE_SUMMARY)
        self.assertEqual(by_event[handoff_id], "仅板主可见的派单摘要")
        self.assertNotIn(excerpt_id, by_event)
        self.assertNotIn(PRIVATE_BODY, json.dumps(summaries, ensure_ascii=False))

        server = self.start_server(database)
        shared_path = f"/api?token={SHARE_TOKEN}&run={run_id}"
        public_status, public_payload = self.request(server, shared_path)
        self.assertEqual(public_status, 200)
        privileged_header_status, privileged_header_payload = self.request(
            server, shared_path, owner_token=OWNER_TOKEN,
        )
        self.assertEqual(privileged_header_status, 200)
        self.assertEqual(privileged_header_payload, public_payload)
        public_text = json.dumps(public_payload, ensure_ascii=False)
        self.assertNotIn("owner", public_payload)
        self.assertNotIn("privateSummary", public_text)
        self.assertNotIn(PRIVATE_SUMMARY, public_text)
        self.assertNotIn("PRIVATE_HANDOFF_BODY", public_text)
        self.assertNotIn("PRIVATE_MESSAGE_BODY_SENTINEL", public_text)

        owner_status, owner_payload = self.request(
            server, f"/api/owner?token={SHARE_TOKEN}&run={run_id}", owner_token=OWNER_TOKEN,
        )
        self.assertEqual(owner_status, 200)
        self.assertTrue(owner_payload["owner"])
        owner_events = {event["id"]: event for event in owner_payload["events"]}
        self.assertEqual(owner_events[direct_id]["privateSummary"], PRIVATE_SUMMARY)
        self.assertEqual(owner_events[direct_id]["privateSummarySource"], "public")
        self.assertEqual(owner_events[handoff_id]["privateSummarySource"], "public")
        self.assertEqual(owner_events[excerpt_id]["privateSummary"], "First sentence.")
        self.assertEqual(owner_events[excerpt_id]["privateSummarySource"], "excerpt")
        self.assertNotIn("text", owner_events[direct_id])

        detail_status, detail_payload = self.request(
            server,
            f"/api/owner/message?token={SHARE_TOKEN}&run={run_id}&event={direct_id}",
            owner_token=OWNER_TOKEN,
        )
        self.assertEqual(detail_status, 200)
        self.assertEqual(detail_payload, {"text": PRIVATE_BODY})
        self.assertNotIn(excerpt_text, json.dumps(owner_payload, ensure_ascii=False))
        self.assertNotEqual(other_run_id, run_id)
        self.assertGreater(other_id, handoff_id)
        self.assertNotEqual(broadcast_id, system_id)

    def test_explicit_summary_relationships_preserve_unshown_message_text(self):
        database = self.new_board("owner-summary-relations")
        run = self.start(database, "owner-summary-relations-run")
        run_id = run["run_id"]

        same_summary = "两轮材料已核对。"
        same_id = self.post(
            database, run_id, "coordinator", "@alice", "message", same_summary, same_summary,
        )

        prefix_summary = "请复核🧭。"
        prefix_body = prefix_summary + "后面补充了完整原因。"
        prefix_id = self.post(
            database, run_id, "coordinator", "@alice", "message", prefix_body, prefix_summary,
        )

        independent_summary = "请关注候选人跨轮表述的变化。"
        independent_body = "第一轮追问近期交付，第二轮追问了同一件事。"
        independent_id = self.post(
            database, run_id, "coordinator", "@alice", "message",
            independent_body, independent_summary,
        )

        server = self.start_server(database)
        owner_status, owner_payload = self.request(
            server, f"/api/owner?token={SHARE_TOKEN}&run={run_id}", owner_token=OWNER_TOKEN,
        )
        self.assertEqual(owner_status, 200)
        owner_events = {event["id"]: event for event in owner_payload["events"]}

        same = owner_events[same_id]["privateMessage"]
        self.assertEqual(same, {"lead": same_summary, "detailStart": None})
        prefix = owner_events[prefix_id]["privateMessage"]
        expected_start = len(prefix_summary.encode("utf-16-le")) // 2
        self.assertEqual(prefix, {"lead": prefix_summary, "detailStart": expected_start})
        independent = owner_events[independent_id]["privateMessage"]
        self.assertEqual(independent, {"lead": independent_summary, "detailStart": 0})

        def utf16_slice(value, start):
            encoded = value.encode("utf-16-le")
            return encoded[start * 2:].decode("utf-16-le")

        prefix_status, prefix_detail = self.request(
            server,
            f"/api/owner/message?token={SHARE_TOKEN}&run={run_id}&event={prefix_id}",
            owner_token=OWNER_TOKEN,
        )
        self.assertEqual(prefix_status, 200)
        self.assertEqual(prefix_detail, {"text": prefix_body})
        self.assertEqual(
            prefix["lead"] + utf16_slice(prefix_detail["text"], prefix["detailStart"]),
            prefix_body,
        )

        independent_status, independent_detail = self.request(
            server,
            f"/api/owner/message?token={SHARE_TOKEN}&run={run_id}&event={independent_id}",
            owner_token=OWNER_TOKEN,
        )
        self.assertEqual(independent_status, 200)
        self.assertEqual(independent_detail, {"text": independent_body})
        self.assertEqual(utf16_slice(independent_detail["text"], independent["detailStart"]), independent_body)

        shared_status, shared_payload = self.request(
            server, f"/api?token={SHARE_TOKEN}&run={run_id}",
        )
        self.assertEqual(shared_status, 200)
        shared_text = json.dumps(shared_payload, ensure_ascii=False)
        self.assertNotIn("privateMessage", shared_text)
        self.assertNotIn(same_summary, shared_text)
        self.assertNotIn(prefix_body, shared_text)
        self.assertNotIn(independent_summary, shared_text)

    def test_legacy_private_message_gets_a_presentation_without_persisted_summary(self):
        database = self.new_board("owner-legacy-presentation")
        text = "旧消息首句。后续信息不可丢失。"
        message_id = int(self.run_cli(
            "post", database, "--sender", "coordinator", "--to", "@alice",
            "--kind", "message", "--text", text,
        ).stdout.strip())
        with sqlite3.connect(database) as connection:
            connection.execute("DROP TABLE message_summaries")

        server = self.start_server(database)
        status, payload = self.request(
            server, f"/api/owner?token={SHARE_TOKEN}", owner_token=OWNER_TOKEN,
        )
        self.assertEqual(status, 200)
        event = next(event for event in payload["events"] if event["id"] == message_id)
        presentation = event["privateMessage"]
        self.assertEqual(presentation, {"lead": text, "detailStart": None})
        detail_status, detail = self.request(
            server,
            f"/api/owner/message?token={SHARE_TOKEN}&run=legacy&event={message_id}",
            owner_token=OWNER_TOKEN,
        )
        self.assertEqual(detail_status, 200)
        self.assertEqual(detail["text"], text)

        shared_status, shared_payload = self.request(server, f"/api?token={SHARE_TOKEN}")
        self.assertEqual(shared_status, 200)
        shared_text = json.dumps(shared_payload, ensure_ascii=False)
        self.assertNotIn("privateMessage", shared_text)
        self.assertNotIn("privateSummary", shared_text)
        self.assertNotIn(text, shared_text)

    def test_owner_detail_requires_separate_credential_and_same_run_targeted_event(self):
        database = self.new_board("owner-auth")
        run = self.start(database, "owner-auth-run-1")
        run_id = run["run_id"]
        direct_id = self.post(database, run_id, "coordinator", "@alice", "message", "Targeted body")
        broadcast_id = self.post(database, run_id, "coordinator", "@all", "message", "Broadcast body")
        system_id = self.post(database, run_id, "coordinator", "@alice", "review", "System body")
        other = self.start(database, "owner-auth-run-2")
        other_id = self.post(database, other["run_id"], "coordinator", "@alice", "message", "Other run")
        server = self.start_server(database)

        owner_url = f"/api/owner?token={SHARE_TOKEN}&run={run_id}"
        owner_detail = f"/api/owner/message?token={SHARE_TOKEN}&run={run_id}&event={direct_id}"
        self.assertEqual(self.request(server, owner_url)[0], 404)
        self.assertEqual(self.request(server, owner_url, owner_token="wrong-owner-token")[0], 404)
        self.assertEqual(self.request(server, owner_url.replace(SHARE_TOKEN, "wrong-share-token"),
                                      owner_token=OWNER_TOKEN)[0], 404)
        self.assertEqual(self.request(server, owner_detail)[0], 404)
        self.assertEqual(self.request(server, owner_detail, owner_token="wrong-owner-token")[0], 404)

        for event_id, selected_run in (
            (broadcast_id, run_id),
            (system_id, run_id),
            (direct_id, other["run_id"]),
            (other_id, run_id),
            (999_999_999, run_id),
        ):
            path = (
                f"/api/owner/message?token={SHARE_TOKEN}&run={selected_run}&event={event_id}"
            )
            status, _ = self.request(server, path, owner_token=OWNER_TOKEN)
            self.assertEqual(status, 404, path)

        status, public_payload = self.request(
            server, f"/api?token={SHARE_TOKEN}&run={run_id}", owner_token=OWNER_TOKEN,
        )
        self.assertEqual(status, 200)
        self.assertNotIn("owner", public_payload)
        self.assertFalse(any("privateSummary" in event for event in public_payload["events"]))

    def test_unscoped_legacy_events_work_without_summary_table(self):
        database = self.new_board("owner-legacy")
        legacy_message = "Legacy owner detail excerpt. Legacy private body."
        message_id = int(self.run_cli(
            "post", database, "--sender", "coordinator", "--to", "@alice",
            "--kind", "message", "--text", legacy_message,
        ).stdout.strip())
        handoff_text = "Legacy pending handoff body."
        handoff_id = int(self.run_cli(
            "post", database, "--sender", "coordinator", "--to", "@bob",
            "--kind", "handoff", "--text", handoff_text,
        ).stdout.strip())

        # This board predates the summary table; reads must remain safe and expose only an excerpt.
        with sqlite3.connect(database) as connection:
            connection.execute("DROP TABLE message_summaries")

        server = self.start_server(database)
        status, payload = self.request(
            server, f"/api/owner?token={SHARE_TOKEN}", owner_token=OWNER_TOKEN,
        )
        self.assertEqual(status, 200)
        self.assertIsNone(payload["run_id"])
        events = {event["id"]: event for event in payload["events"]}
        self.assertEqual(events[message_id]["privateSummary"], "Legacy owner detail excerpt.")
        self.assertEqual(events[message_id]["privateSummarySource"], "excerpt")

        detail_status, detail = self.request(
            server,
            f"/api/owner/message?token={SHARE_TOKEN}&run=legacy&event={message_id}",
            owner_token=OWNER_TOKEN,
        )
        self.assertEqual(detail_status, 200)
        self.assertEqual(detail, {"text": legacy_message})

        summaries = json.loads(self.run_cli(
            "message-summaries", database, "--event", message_id,
        ).stdout)
        self.assertEqual(summaries, [])
        pending = [json.loads(line) for line in self.run_cli(
            "pending", database, "--recipient", "bob",
        ).stdout.splitlines()]
        self.assertEqual([event["id"] for event in pending], [handoff_id])
        self.assertEqual(set(pending[0]), {"id", "sender", "to", "kind", "text"})
        self.assertEqual(pending[0]["text"], handoff_text)


if __name__ == "__main__":
    unittest.main()
