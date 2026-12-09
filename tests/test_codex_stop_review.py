"""Behavior tests for the optional Codex Stop review reminder hook."""

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
BOARD_CLI = SCRIPTS / "swarm_board.py"
HOOK = ROOT / "adapters" / "codex" / "stop_review.py"
ROOT_CHAT = "00000000-0000-4000-8000-000000000001"
FOREIGN_CHAT = "00000000-0000-4000-8000-000000000002"


class CodexStopReviewTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-codex-hook-")
        self.addCleanup(self.temporary.cleanup)
        self.state_home = Path(self.temporary.name) / "state"
        self.state_home.mkdir(mode=0o700)
        self.environment = dict(
            os.environ,
            SWARM_STATE_HOME=str(self.state_home),
            CODEX_THREAD_ID=ROOT_CHAT,
        )

    def run_cli(self, script, *args, check=True, input_text=None):
        result = subprocess.run(
            [sys.executable, str(script), *map(str, args)],
            env=self.environment,
            input=input_text,
            capture_output=True,
            text=True,
            timeout=20,
        )
        if check and result.returncode:
            self.fail(f"{script.name} exited {result.returncode}: {result.stderr.strip()}")
        return result

    def new_board(self, chat_id):
        result = self.run_cli(BOARD_CLI, "init", "--host", "codex", "--chat", chat_id)
        return Path(result.stdout.strip())

    def open_run(self, database, key):
        run = json.loads(self.run_cli(
            BOARD_CLI, "start", database, "--key", key, "--title", key
        ).stdout)
        self.run_cli(
            BOARD_CLI, "post", database, "--sender", "coordinator", "--to", "@all",
            "--kind", "mode", "--text", "swarm=on",
        )
        return run

    def arm(self, run_id, turn_id):
        return self.run_cli(HOOK, "arm", "--run", run_id, "--turn", turn_id, check=False)

    def stop(self, session_id, turn_id):
        payload = json.dumps({
            "hook_event_name": "Stop",
            "session_id": session_id,
            "turn_id": turn_id,
        })
        result = self.run_cli(HOOK, input_text=payload, check=False)
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        return result.stdout.strip()

    def test_only_armed_open_run_and_exact_chat_turn_get_one_reminder(self):
        root_board = self.new_board(ROOT_CHAT)
        root_run = self.open_run(root_board, "root-task")
        foreign_board = self.new_board(FOREIGN_CHAT)
        self.open_run(foreign_board, "foreign-task")

        # An open run alone does not make Stop responsible for the conversation.
        self.assertEqual(self.stop(ROOT_CHAT, "turn_root_1"), "")
        # The same turn ID in a different root chat has no access to this chat's binding.
        self.assertEqual(self.stop(FOREIGN_CHAT, "turn_root_1"), "")

        armed = self.arm(root_run["run_id"], "turn_root_1")
        self.assertEqual(armed.returncode, 0, armed.stderr.strip())
        self.assertEqual(self.stop(ROOT_CHAT, "different_turn"), "")

        first = json.loads(self.stop(ROOT_CHAT, "turn_root_1"))
        self.assertEqual(
            first["systemMessage"],
            f"蜂群轮次 {root_run['run_id']} 尚未收尾。请恢复任务，或核对交付后按实际结果结束本轮。",
        )
        self.assertNotIn("复盘", first["systemMessage"])
        self.assertEqual(self.stop(ROOT_CHAT, "turn_root_1"), "")
        with sqlite3.connect(f"file:{root_board}?mode=ro", uri=True) as connection:
            finished, outcome = connection.execute(
                "SELECT finished_at_ms, outcome FROM runs WHERE run_id = ?",
                (root_run["run_id"],),
            ).fetchone()
        self.assertIsNone(finished, "the reminder must not finish the run")
        self.assertIsNone(outcome)

        second_turn = self.arm(root_run["run_id"], "turn_root_2")
        self.assertEqual(second_turn.returncode, 0, second_turn.stderr.strip())
        self.run_cli(
            BOARD_CLI, "finish", root_board, "--run", root_run["run_id"],
            "--outcome", "completed",
        )
        self.assertEqual(self.stop(ROOT_CHAT, "turn_root_2"), "")


if __name__ == "__main__":
    unittest.main()
