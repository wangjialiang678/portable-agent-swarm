"""Behavior tests for the WorkBuddy Stop hook's open-run and pending handoff guard."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
BOARD_CLI = SCRIPTS / "swarm_board.py"
HOOK_SOURCE = ROOT / "adapters" / "workbuddy" / "project" / ".codebuddy" / "hooks" / "portable_swarm.py"
CHAT_ID = "workbuddy-test-root"
GENERATION_ID = "generation-1"
TASK_KEY = f"workbuddy:{GENERATION_ID}"


class WorkbuddyStopTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-workbuddy-stop-")
        self.addCleanup(self.temporary.cleanup)
        root = Path(self.temporary.name)
        self.state_home = root / "state"
        self.state_home.mkdir(mode=0o700)
        project_meta = root / "project" / ".codebuddy"
        self.hook_script = project_meta / "hooks" / "portable_swarm.py"
        board_scripts = project_meta / "skills" / "portable-swarm" / "scripts"
        self.hook_script.parent.mkdir(parents=True)
        board_scripts.mkdir(parents=True)
        shutil.copy2(HOOK_SOURCE, self.hook_script)
        for script in SCRIPTS.glob("*.py"):
            shutil.copy2(script, board_scripts / script.name)
        self.environment = dict(os.environ, SWARM_STATE_HOME=str(self.state_home))
        self.database = Path(self.run_cli(
            BOARD_CLI, "init", "--host", "workbuddy", "--chat", CHAT_ID
        ).stdout.strip())
        self.run_cli(
            BOARD_CLI, "post", self.database, "--sender", "coordinator", "--to", "@all",
            "--kind", "mode", "--text", "swarm=on",
        )
        run = json.loads(self.run_cli(
            BOARD_CLI, "start", self.database, "--key", TASK_KEY, "--title", "Stop hook task"
        ).stdout)
        self.run_id = run["run_id"]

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

    def run_hook(self, *, generation_id=GENERATION_ID, stop_hook_active=False):
        payload = json.dumps({
            "hook_event_name": "Stop",
            "session_id": CHAT_ID,
            "generation_id": generation_id,
            "stop_hook_active": stop_hook_active,
        })
        return self.run_cli(self.hook_script, input_text=payload, check=False)

    def test_only_open_keyed_run_requests_finish_and_pending_instructions(self):
        # An open current task is enough to request a coordinator review, even with no handoff.
        no_pending = self.run_hook()
        self.assertEqual(no_pending.returncode, 2)
        self.assertIn("仍开放", no_pending.stderr)
        self.assertIn("finish", no_pending.stderr)
        self.assertNotIn("有待领取交接", no_pending.stderr)

        handoff_id = int(self.run_cli(
            BOARD_CLI, "post", self.database, "--run", self.run_id, "--sender", "coordinator",
            "--to", "@reviewer", "--kind", "handoff", "--text", "inspect results",
        ).stdout.strip())
        pending = self.run_hook()
        self.assertEqual(pending.returncode, 2)
        self.assertIn("有待领取交接", pending.stderr)
        self.assertIn("按事件编号去重", pending.stderr)
        remaining = self.run_cli(
            BOARD_CLI, "pending", self.database, "--run", self.run_id
        ).stdout.splitlines()
        self.assertEqual([json.loads(line)["id"] for line in remaining], [handoff_id])

        guarded = self.run_hook(stop_hook_active=True)
        self.assertEqual(guarded.returncode, 0)
        self.assertEqual(guarded.stderr, "")

        self.run_cli(
            BOARD_CLI, "finish", self.database, "--run", self.run_id, "--outcome", "completed"
        )
        closed = self.run_hook()
        self.assertEqual(closed.returncode, 0)
        self.assertEqual(closed.stderr, "")


if __name__ == "__main__":
    unittest.main()
