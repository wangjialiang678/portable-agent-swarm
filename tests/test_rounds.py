"""CLI regressions for chat-scoped boards, run isolation, and handoff receipts."""

import concurrent.futures
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills" / "portable-swarm" / "scripts" / "swarm_board.py"


class RunCliTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-runs-")
        self.addCleanup(self.temporary.cleanup)
        self.state_home = Path(self.temporary.name) / "state"
        self.state_home.mkdir(mode=0o700)
        self.environment = dict(os.environ, SWARM_STATE_HOME=str(self.state_home))

    def run_cli(self, *args, check=True):
        result = subprocess.run(
            [sys.executable, str(CLI), *map(str, args)],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=45,
        )
        if check and result.returncode:
            self.fail(f"CLI exited {result.returncode}: {result.stderr.strip()}")
        return result

    def new_board(self, host="codex", chat="root-a"):
        result = self.run_cli("init", "--host", host, "--chat", chat)
        return Path(result.stdout.strip())

    def new_legacy_board(self):
        database = Path(self.run_cli("init").stdout.strip())
        self.addCleanup(shutil.rmtree, database.parent, ignore_errors=True)
        return database

    def start(self, database, key, title=None):
        result = self.run_cli(
            "start", database, "--key", key, "--title", title or key
        )
        return json.loads(result.stdout)

    def post(self, database, run_id, sender, recipient, kind, message):
        return int(self.run_cli(
            "post", database, "--run", run_id, "--sender", sender, "--to", recipient,
            "--kind", kind, "--text", message,
        ).stdout.strip())

    def read(self, database, *scope):
        result = self.run_cli("read", database, *scope)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def pending(self, database, run_id=None, recipient=None):
        args = ["pending", database]
        if recipient:
            args.extend(("--recipient", recipient))
        if run_id is not None:
            args.extend(("--run", run_id))
        result = self.run_cli(*args)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def test_chat_path_and_keyed_run_are_stable_and_separate(self):
        first = self.new_board(chat="root-a")
        same_chat = self.new_board(chat="root-a")
        other_chat = self.new_board(chat="root-b")
        self.assertEqual(first, same_chat)
        self.assertNotEqual(first, other_chat)
        self.assertTrue(first.is_file())

        original = self.start(first, "dsh:turn-7", "Original title")
        duplicate = self.start(first, "dsh:turn-7", "Changed title must not retarget")
        following = self.start(first, "dsh:turn-8", "Following task")
        self.assertEqual(duplicate["run_id"], original["run_id"])
        self.assertEqual(duplicate["title"], "Original title")
        self.assertNotEqual(following["run_id"], original["run_id"])

        first_event = self.post(first, original["run_id"], "alice", "@all", "brief", "old round")
        latest_event = self.post(first, following["run_id"], "bob", "@all", "brief", "new round")
        first_rows = self.read(first, "--run", original["run_id"])
        latest_rows = self.read(first)
        other_rows = self.read(other_chat)
        self.assertIn(first_event, [row["id"] for row in first_rows])
        self.assertNotIn(latest_event, [row["id"] for row in first_rows])
        self.assertEqual([row["text"] for row in latest_rows], ["new round"])
        self.assertEqual(other_rows, [])

    def test_run_creation_and_duplicate_ack_are_safe_under_concurrency(self):
        database = self.new_board(chat="concurrent")
        writers = 8
        start = threading.Barrier(writers)

        def create_same_run(_index):
            start.wait(timeout=15)
            result = self.run_cli(
                "start", database, "--key", "same-logical-task", "--title", "Shared task",
                check=False,
            )
            if result.returncode:
                return result
            return json.loads(result.stdout)

        with concurrent.futures.ThreadPoolExecutor(max_workers=writers) as pool:
            created = list(pool.map(create_same_run, range(writers)))
        failures = [item.stderr.strip() for item in created if isinstance(item, subprocess.CompletedProcess)]
        self.assertEqual(failures, [])
        run_ids = {item["run_id"] for item in created}
        self.assertEqual(len(run_ids), 1)
        with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as connection:
            (run_count,) = connection.execute("SELECT count(*) FROM runs").fetchone()
        self.assertEqual(run_count, 1)

        (run_id,) = run_ids
        event_id = self.post(database, run_id, "coordinator", "@reviewer", "handoff", "review evidence")
        start_ack = threading.Barrier(writers)

        def ack_same_event(_index):
            start_ack.wait(timeout=15)
            return self.run_cli(
                "ack", database, "--run", run_id, "--event", event_id,
                "--recipient", "reviewer", "--json", check=False,
            )

        with concurrent.futures.ThreadPoolExecutor(max_workers=writers) as pool:
            acknowledgements = list(pool.map(ack_same_event, range(writers)))
        ack_failures = [item.stderr.strip() for item in acknowledgements if item.returncode]
        self.assertEqual(ack_failures, [])
        claims = [json.loads(item.stdout) for item in acknowledgements]
        self.assertEqual([item["event_id"] for item in claims], [event_id] * writers)
        self.assertEqual(sum(item["claimed"] for item in claims), 1)
        self.assertEqual(self.pending(database, run_id, "@reviewer"), [])

    def test_legacy_migration_and_pending_only_include_direct_handoffs(self):
        legacy = self.new_legacy_board()
        mode_id = int(self.run_cli(
            "post", legacy, "--sender", "coordinator", "--to", "@all", "--kind", "mode",
            "--text", "swarm=on",
        ).stdout.strip())
        ready_id = int(self.run_cli(
            "post", legacy, "--sender", "coordinator", "--to", "@reviewer", "--kind", "ready",
            "--text", "legacy delivery record",
        ).stdout.strip())
        with self.subTest("legacy ready is not actionable"):
            self.assertEqual(self.pending(legacy), [])

        migrated = Path(self.run_cli(
            "init", "--host", "dsh", "--chat", "legacy-root", "--legacy-board", legacy
        ).stdout.strip())
        legacy_events = self.read(migrated, "--legacy")
        self.assertEqual([row["id"] for row in legacy_events], [mode_id, ready_id])
        self.assertEqual([row["text"] for row in legacy_events], ["swarm=on", "legacy delivery record"])
        self.assertEqual(self.pending(migrated, recipient="reviewer"), [])

        run = self.start(migrated, "after-migration")
        handoff_id = self.post(migrated, run["run_id"], "coordinator", "@reviewer", "handoff", "take over")
        self.post(migrated, run["run_id"], "coordinator", "reviewer", "message", "private note")
        self.assertEqual([item["id"] for item in self.pending(migrated, run["run_id"], "reviewer")], [handoff_id])

        wrong_recipient = self.run_cli(
            "ack", migrated, "--run", run["run_id"], "--event", handoff_id,
            "--recipient", "different-member", check=False,
        )
        self.assertNotEqual(wrong_recipient.returncode, 0)
        ack = json.loads(self.run_cli(
            "ack", migrated, "--run", run["run_id"], "--event", handoff_id,
            "--recipient", "reviewer", "--json",
        ).stdout)
        duplicate_ack = json.loads(self.run_cli(
            "ack", migrated, "--run", run["run_id"], "--event", handoff_id,
            "--recipient", "@reviewer", "--json",
        ).stdout)
        self.assertEqual(ack, {"event_id": handoff_id, "claimed": True})
        self.assertEqual(duplicate_ack, {"event_id": handoff_id, "claimed": False})
        self.assertEqual(self.pending(migrated, run["run_id"], "reviewer"), [])

        other_run = self.start(migrated, "another-run")
        foreign_ack = self.run_cli(
            "ack", migrated, "--run", other_run["run_id"], "--event", handoff_id,
            "--recipient", "reviewer", check=False,
        )
        self.assertNotEqual(foreign_ack.returncode, 0)

    def test_interrupted_finish_persists_its_review_and_freezes_acknowledgements(self):
        database = self.new_board(chat="finish-review")
        run = self.start(database, "task-1", "Interrupted review")
        run_id = run["run_id"]
        self.run_cli(
            "member", database, "--run", run_id, "--name", "alice", "--role", "review",
            "--task", "inspect evidence", "--state", "active",
        )
        acknowledged_event = self.post(
            database, run_id, "coordinator", "@alice", "handoff", "inspect first batch"
        )
        unacknowledged_event = self.post(
            database, run_id, "coordinator", "bob", "handoff", "inspect second batch"
        )
        self.run_cli("ack", database, "--run", run_id, "--event", acknowledged_event,
                     "--recipient", "alice")

        finished = json.loads(self.run_cli(
            "finish", database, "--run", run_id, "--outcome", "interrupted"
        ).stdout)
        loaded = json.loads(self.run_cli("review", database, "--run", run_id).stdout)
        repeated_finish = json.loads(self.run_cli(
            "finish", database, "--run", run_id, "--outcome", "completed"
        ).stdout)
        self.assertEqual(finished, loaded)
        self.assertEqual(finished, repeated_finish)
        self.assertEqual(finished["run_id"], run_id)
        self.assertEqual(finished["outcome"], "interrupted")
        self.assertIsNotNone(finished["finished_at_ms"])
        omissions = {item["code"]: item for item in finished["omissions"]}
        self.assertEqual(omissions["unacknowledged_handoffs"]["event_ids"], [unacknowledged_event])

        repeated_ack = json.loads(self.run_cli(
            "ack", database, "--run", run_id, "--event", acknowledged_event,
            "--recipient", "@alice", "--json",
        ).stdout)
        self.assertFalse(repeated_ack["claimed"])
        self.assertEqual(json.loads(self.run_cli("review", database, "--run", run_id).stdout), finished)

        new_ack = self.run_cli(
            "ack", database, "--run", run_id, "--event", unacknowledged_event,
            "--recipient", "bob", check=False,
        )
        new_event = self.run_cli(
            "post", database, "--run", run_id, "--sender", "alice", "--to", "@all",
            "--kind", "brief", "--text", "too late for this run", check=False,
        )
        self.assertNotEqual(new_ack.returncode, 0)
        self.assertNotEqual(new_event.returncode, 0)

    def test_completed_finish_can_require_ack_without_changing_default_api(self):
        database = self.new_board(chat="finish-require-ack")
        run = self.start(database, "gated-task", "Require acknowledged handoffs")
        run_id = run["run_id"]
        handoff_id = self.post(
            database, run_id, "coordinator", "@reviewer", "handoff", "review before close"
        )
        finish_args = (
            "finish", database, "--run", run_id, "--outcome", "completed", "--require-ack"
        )

        rejected = self.run_cli(*finish_args, check=False)
        self.assertEqual(rejected.returncode, 1)
        self.assertIn(f"run {run_id}", rejected.stderr)
        self.assertIn(f"#{handoff_id} (@reviewer)", rejected.stderr)
        current = json.loads(self.run_cli("current", database, "--key", "gated-task").stdout)
        self.assertIsNone(current["finished_at_ms"])
        self.assertIsNone(current["outcome"])

        self.run_cli(
            "ack", database, "--run", run_id, "--event", handoff_id, "--recipient", "reviewer"
        )
        closed = json.loads(self.run_cli(*finish_args).stdout)
        repeated = json.loads(self.run_cli(*finish_args).stdout)
        self.assertEqual(closed["outcome"], "completed")
        self.assertEqual(closed, repeated)
        self.assertEqual(self.pending(database, run_id, "reviewer"), [])

        # The acknowledgement requirement is opt-in, preserving existing callers.
        default_run = self.start(database, "legacy-finish", "Default finish behavior")
        self.post(
            database, default_run["run_id"], "coordinator", "@reviewer", "handoff",
            "unacknowledged but allowed by the existing finish command",
        )
        default_result = json.loads(self.run_cli(
            "finish", database, "--run", default_run["run_id"], "--outcome", "completed"
        ).stdout)
        self.assertEqual(default_result["outcome"], "completed")
        self.assertEqual(default_result["handoffs"]["unacknowledged"], 1)


if __name__ == "__main__":
    unittest.main()
