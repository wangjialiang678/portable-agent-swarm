"""Ensure the authenticated progress API exposes broadcasts but not private bodies."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
CLI = SCRIPTS / "swarm_board.py"
sys.path.insert(0, str(SCRIPTS))

import swarm_view  # noqa: E402


PRIVATE_MESSAGE = "PRIVATE_DIRECTED_MESSAGE_SENTINEL"
PRIVATE_MEMBER = "PRIVATE_DIRECTED_MEMBER_SENTINEL"


class ViewPrivacyTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-view-privacy-")
        self.addCleanup(self.temporary.cleanup)
        self.environment = {
            **os.environ,
            "SWARM_STATE_HOME": str(Path(self.temporary.name) / "state"),
        }

    def run_cli(self, *args):
        result = subprocess.run(
            [sys.executable, str(CLI), *map(str, args)],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        return result.stdout.strip()

    @staticmethod
    def stop_server(server, thread):
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

    def test_api_omits_directed_message_and_member_payloads(self):
        database = Path(self.run_cli("init", "--host", "codex", "--chat", "private-api"))
        run = json.loads(self.run_cli("start", database, "--key", "api-check", "--title", "API privacy"))
        run_id = run["run_id"]
        private_message_id = int(self.run_cli(
            "post", database, "--run", run_id, "--sender", "coordinator", "--to", "reviewer",
            "--kind", "message", "--text", PRIVATE_MESSAGE,
        ))
        private_member_id = int(self.run_cli(
            "post", database, "--run", run_id, "--sender", "coordinator", "--to", "@reviewer",
            "--kind", "member", "--text",
            json.dumps({"name": "forged-private-member", "state": "active", "task": PRIVATE_MEMBER}),
        ))
        public_member_id = int(self.run_cli(
            "member", database, "--run", run_id, "--name", "reviewer", "--role", "review",
            "--task", "public task", "--state", "active",
        ))

        server = swarm_view.ThreadingHTTPServer(("127.0.0.1", 0), swarm_view.ViewHandler)
        server.database = database
        server.host = f"127.0.0.1:{server.server_port}"
        server.token = "test_view_token_for_privacy"
        server.instance = None
        server.codex_thread = None
        server.database_key = None
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.stop_server, server, thread)

        api_url = (
            f"http://127.0.0.1:{server.server_port}/api?token={server.token}&run={run_id}"
        )
        with urlopen(api_url, timeout=5) as response:
            payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(response.headers.get("Cache-Control"), "no-store")

        serialized = json.dumps(payload, ensure_ascii=False)
        self.assertNotIn(PRIVATE_MESSAGE, serialized)
        self.assertNotIn(PRIVATE_MEMBER, serialized)
        self.assertNotIn("forged-private-member", serialized)
        self.assertIn("public task", serialized)
        events = {event["id"]: event for event in payload["events"]}
        self.assertIn(private_message_id, events)
        self.assertIn(private_member_id, events)
        self.assertIn(public_member_id, events)
        self.assertNotIn("text", events[private_message_id])
        self.assertNotIn("text", events[private_member_id])
        self.assertEqual(events[private_member_id]["kind"], "member")
        self.assertIn("reviewer", {member["name"] for member in payload["members"]})

        wrong_run = f"http://127.0.0.1:{server.server_port}/api?token={server.token}&run=999999"
        with self.assertRaises(HTTPError) as failure:
            urlopen(wrong_run, timeout=5)
        self.assertEqual(failure.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
