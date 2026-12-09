"""Lifecycle findings stay separate from persisted raw review diagnostics."""

import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
BOARD_CLI = SCRIPTS / "swarm_board.py"
DSH_ADAPTER = ROOT / "adapters" / "dsh" / "index.mjs"
PRIVATE_HANDOFF = "PRIVATE_HANDOFF_BODY_SENTINEL"
BLOCKER_DEPENDENCY = "等待外部审批"
sys.path.insert(0, str(SCRIPTS))

import swarm_view  # noqa: E402


class LifecycleFindingsTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-findings-")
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

    def new_board(self, chat="findings"):
        return Path(self.run_cli("init", "--host", "codex", "--chat", chat).stdout.strip())

    def start(self, database, key):
        return json.loads(self.run_cli(
            "start", database, "--key", key, "--title", key,
        ).stdout)

    def member(self, database, run_id, name, state, *, dependency=""):
        args = [
            "member", database, "--run", run_id, "--name", name, "--role", "reviewer",
            "--task", "review evidence", "--state", state,
        ]
        if dependency:
            args.extend(("--dependency", dependency))
        return int(self.run_cli(*args).stdout.strip())

    def handoff(self, database, run_id, recipient, text):
        return int(self.run_cli(
            "post", database, "--run", run_id, "--sender", "coordinator", "--to",
            "@" + recipient, "--kind", "handoff", "--text", text,
        ).stdout.strip())

    def snapshot(self, database, run_id):
        return swarm_view.read_snapshot(database, run_id=run_id)

    def api_snapshot(self, database, run_id):
        server = swarm_view.ThreadingHTTPServer(("127.0.0.1", 0), swarm_view.ViewHandler)
        server.database = database
        server.host = f"127.0.0.1:{server.server_port}"
        server.token = "test_findings_api_token"
        server.instance = None
        server.codex_thread = None
        server.database_key = None
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/api?token={server.token}&run={run_id}"
            with urlopen(url, timeout=5) as response:
                return json.loads(response.read().decode("utf-8"))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    def test_open_and_clean_long_wait_have_no_findings_but_keep_raw_diagnostics(self):
        database = self.new_board()
        run = self.start(database, "clean-long-wait")
        run_id = run["run_id"]
        active_id = self.member(database, run_id, "alice", "active")
        waiting_id = self.member(database, run_id, "alice", "waiting")

        # The still-open waiting interval is not a closed-round finding.
        open_snapshot = self.snapshot(database, run_id)
        self.assertEqual(open_snapshot["findings"], [])
        self.assertNotIn("review", open_snapshot)

        completed_id = self.member(database, run_id, "alice", "completed")
        base_ms = time.time_ns() // 1_000_000 - 180_000
        with sqlite3.connect(database) as connection:
            connection.execute(
                "UPDATE runs SET started_at_ms = ? WHERE run_id = ?", (base_ms, run_id)
            )
            connection.executemany(
                "UPDATE events SET created_at_ms = ? WHERE id = ?",
                [
                    (base_ms, active_id),
                    (base_ms + 1_000, waiting_id),
                    (base_ms + 150_000, completed_id),
                ],
            )

        finished = json.loads(self.run_cli(
            "finish", database, "--run", run_id, "--outcome", "completed",
        ).stdout)
        self.assertGreaterEqual(
            finished["members"]["longest_wait"]["duration_ms"], 60_000,
        )
        self.assertTrue(any("等待依赖" in item for item in finished["recommendations"]))

        closed_snapshot = self.snapshot(database, run_id)
        self.assertEqual(closed_snapshot["findings"], [])
        self.assertNotIn("review", closed_snapshot)
        empty_cli = self.run_cli("review", database, "--run", run_id, "--findings-only")
        self.assertEqual(empty_cli.stdout, "")
        empty_finish = self.run_cli(
            "finish", database, "--run", run_id, "--outcome", "completed", "--findings-only",
        )
        self.assertEqual(empty_finish.stdout, "")

        # The original v1 JSON review remains unchanged for existing consumers.
        raw_review = json.loads(self.run_cli("review", database, "--run", run_id).stdout)
        self.assertEqual(raw_review, finished)
        self.assertEqual(raw_review["schema_version"], 1)
        self.assertIn("recommendations", raw_review)
        self.assertNotIn("findings", raw_review)

    def test_real_findings_are_specific_public_and_stable_in_history(self):
        database = self.new_board()
        run = self.start(database, "abnormal-close")
        run_id = run["run_id"]
        handoff_id = self.handoff(database, run_id, "alice", PRIVATE_HANDOFF)
        blocked_id = self.member(
            database, run_id, "alice", "blocked", dependency=BLOCKER_DEPENDENCY,
        )
        self.run_cli(
            "post", database, "--run", run_id, "--sender", "coordinator", "--to",
            "@alice", "--kind", "message", "--text", "PRIVATE_DIRECT_MESSAGE_SENTINEL",
        )
        recovered_blocked_id = self.member(
            database, run_id, "bob", "blocked", dependency="等待接口说明",
        )
        self.member(database, run_id, "bob", "completed")

        raw_finish = json.loads(self.run_cli(
            "finish", database, "--run", run_id, "--outcome", "failed",
        ).stdout)
        self.assertEqual(
            json.loads(self.run_cli("review", database, "--run", run_id).stdout), raw_finish,
        )
        findings = self.snapshot(database, run_id)["findings"]
        by_code = {item["code"]: item for item in findings}
        self.assertEqual(set(by_code), {"unacknowledged_handoffs", "recorded_blockers"})
        for finding in findings:
            self.assertEqual(
                set(finding), {"code", "title", "evidence", "impact", "action"},
            )
            self.assertTrue(all(isinstance(value, str) and value.strip()
                                for value in finding.values()))
        self.assertIn(str(handoff_id), by_code["unacknowledged_handoffs"]["evidence"])
        self.assertIn(str(blocked_id), by_code["recorded_blockers"]["evidence"])
        self.assertIn(BLOCKER_DEPENDENCY, by_code["recorded_blockers"]["evidence"])
        self.assertIn(str(recovered_blocked_id), by_code["recorded_blockers"]["evidence"])
        self.assertIn("等待接口说明", by_code["recorded_blockers"]["evidence"])
        self.assertTrue(by_code["unacknowledged_handoffs"]["action"].strip())
        self.assertTrue(by_code["recorded_blockers"]["action"].strip())

        output = self.run_cli(
            "review", database, "--run", run_id, "--findings-only",
        ).stdout
        self.assertIn("事实", output)
        self.assertIn("影响", output)
        self.assertIn("改法", output)
        self.assertIn(str(handoff_id), output)
        self.assertNotIn(PRIVATE_HANDOFF, output)
        self.assertNotIn("schema_version", output)
        self.assertNotIn("wall_clock_ms", output)
        self.assertNotIn("recommendations", output)

        serialized_findings = json.dumps(findings, ensure_ascii=False)
        self.assertNotIn(PRIVATE_HANDOFF, serialized_findings)
        self.assertNotIn("PRIVATE_DIRECT_MESSAGE_SENTINEL", serialized_findings)
        api = self.api_snapshot(database, run_id)
        self.assertEqual(api["findings"], findings)
        self.assertNotIn("review", api)
        self.assertNotIn(PRIVATE_HANDOFF, json.dumps(api["findings"], ensure_ascii=False))

        # A later run must not change the historical findings or the persisted v1 review.
        with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as connection:
            (stored_before,) = connection.execute(
                "SELECT review_json FROM runs WHERE run_id = ?", (run_id,),
            ).fetchone()
        next_run = self.start(database, "following-run")
        self.member(database, next_run["run_id"], "bob", "active")
        historical = self.snapshot(database, run_id)
        self.assertEqual(historical["findings"], findings)
        self.assertNotIn("review", historical)
        with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as connection:
            (stored_after,) = connection.execute(
                "SELECT review_json FROM runs WHERE run_id = ?", (run_id,),
            ).fetchone()
        self.assertEqual(stored_after, stored_before)
        self.assertNotIn("findings", json.loads(stored_after))

    def test_completed_round_reports_a_member_that_was_left_active(self):
        database = self.new_board("unclosed-member")
        run = self.start(database, "completed-with-active-member")
        self.member(database, run["run_id"], "alice", "active")
        self.run_cli(
            "finish", database, "--run", run["run_id"], "--outcome", "completed",
        )

        findings = self.snapshot(database, run["run_id"])["findings"]
        self.assertIn("unclosed_members", {item["code"] for item in findings})
        finding = next(item for item in findings if item["code"] == "unclosed_members")
        self.assertIn("alice", finding["evidence"])
        self.assertTrue(finding["action"].strip())

    def test_blocker_finding_needs_a_dependency_or_blocked_final_state(self):
        database = self.new_board("blocker-evidence")
        recovered = self.start(database, "recovered-blocker")
        self.member(database, recovered["run_id"], "alice", "blocked")
        self.member(database, recovered["run_id"], "alice", "completed")
        self.member(
            database, recovered["run_id"], "bob", "blocked", dependency="等待接口说明",
        )
        self.member(database, recovered["run_id"], "bob", "completed")
        self.run_cli(
            "finish", database, "--run", recovered["run_id"], "--outcome", "failed",
        )
        recovered_findings = self.snapshot(database, recovered["run_id"])["findings"]
        self.assertEqual([item["code"] for item in recovered_findings], ["recorded_blockers"])
        self.assertIn("bob", recovered_findings[0]["evidence"])
        self.assertIn("等待接口说明", recovered_findings[0]["evidence"])
        self.assertNotIn("alice", recovered_findings[0]["evidence"])

        still_blocked = self.start(database, "blocked-at-close")
        blocked_id = self.member(database, still_blocked["run_id"], "carol", "blocked")
        self.run_cli(
            "finish", database, "--run", still_blocked["run_id"], "--outcome", "failed",
        )
        blocked_findings = self.snapshot(database, still_blocked["run_id"])["findings"]
        self.assertEqual([item["code"] for item in blocked_findings], ["recorded_blockers"])
        self.assertIn(str(blocked_id), blocked_findings[0]["evidence"])
        self.assertIn("carol", blocked_findings[0]["evidence"])


@unittest.skipUnless(shutil.which("node"), "DSH lifecycle dialog regression requires Node.js")
class DshFindingsDialogTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-dsh-findings-")
        self.addCleanup(self.temporary.cleanup)
        root = Path(self.temporary.name)
        self.dsh_home = root / "dsh-home"
        self.state_home = root / "state-home"
        self.dsh_home.mkdir(mode=0o700)
        self.state_home.mkdir(mode=0o700)
        self.environment = dict(
            os.environ,
            DSH_HOME=str(self.dsh_home),
            SWARM_STATE_HOME=str(self.state_home),
        )
        result = self.run_cli("init", "--host", "dsh", "--chat", "dsh-findings-root")
        self.database = Path(result.stdout.strip())

    def run_cli(self, *args):
        result = subprocess.run(
            [sys.executable, str(BOARD_CLI), *map(str, args)],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        return result

    def run_adapter(self, raw_input):
        script = f"""
const {{ apply }} = await import({json.dumps(DSH_ADAPTER.as_uri())})
const commands = {{}}
const ctx = {{
  inject(_features, install) {{ install({{ commands: {{ register(command) {{ commands[command.name] = command }} }} }}) }},
  on() {{}},
  agents: {{ get() {{ return undefined }} }},
  subagents: {{ async listChildren() {{ return [] }} }},
}}
apply(ctx)
const agent = {{ id: 'dsh-findings-root', session: {{ header: {{ parentSession: null }} }} }}
const signal = {{ throwIfAborted() {{}} }}
const result = await commands.swarm.handler({{ agent, rawInput: {json.dumps(raw_input)}, signal }})
console.log(JSON.stringify(result))
"""
        result = subprocess.run(
            [shutil.which("node"), "--input-type=module", "-e", script],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=45,
        )
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        return json.loads(result.stdout)

    def test_finish_and_review_show_findings_only_and_clean_close_stays_quiet(self):
        run = json.loads(self.run_cli(
            "start", self.database, "--key", "dsh-abnormal", "--title", "Abnormal close",
        ).stdout)
        run_id = run["run_id"]
        self.run_cli(
            "post", self.database, "--run", run_id, "--sender", "coordinator", "--to",
            "@alice", "--kind", "handoff", "--text", PRIVATE_HANDOFF,
        )
        self.run_cli(
            "member", self.database, "--run", run_id, "--name", "alice", "--role",
            "reviewer", "--task", "review evidence", "--state", "blocked",
            "--dependency", BLOCKER_DEPENDENCY,
        )

        finished = self.run_adapter("finish interrupted")
        self.assertEqual(finished["kind"], "success")
        self.assertIn("事实", finished["text"])
        self.assertIn("影响", finished["text"])
        self.assertIn("改法", finished["text"])
        self.assertIn(BLOCKER_DEPENDENCY, finished["text"])
        self.assertNotIn(PRIVATE_HANDOFF, finished["text"])
        self.assertNotIn("schema_version", finished["text"])
        self.assertNotIn("wall_clock_ms", finished["text"])
        self.assertNotIn("recommendations", finished["text"])

        reviewed = self.run_adapter(f"review {run_id}")
        self.assertEqual(reviewed["kind"], "success")
        status, separator, finish_findings = finished["text"].partition("\n\n")
        self.assertEqual(status, f"第 {run_id} 轮已中止。")
        self.assertEqual(separator, "\n\n")
        self.assertEqual(reviewed["text"], finish_findings)

        clean = json.loads(self.run_cli(
            "start", self.database, "--key", "dsh-clean", "--title", "Clean close",
        ).stdout)
        clean_finish = self.run_adapter("finish completed")
        self.assertEqual(clean_finish["kind"], "success")
        self.assertEqual(clean_finish["text"], f"第 {clean['run_id']} 轮已完成。")
        self.assertNotIn("事实", clean_finish["text"])
        self.assertNotIn("改法", clean_finish["text"])
        clean_review = self.run_adapter(f"review {clean['run_id']}")
        self.assertEqual(clean_review["kind"], "success")
        self.assertEqual(clean_review["text"], "")


if __name__ == "__main__":
    unittest.main()
