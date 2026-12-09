"""Snapshot regressions for display names and the coordinator row per run."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
CLI = SCRIPTS / "swarm_board.py"
sys.path.insert(0, str(SCRIPTS))

import swarm_view  # noqa: E402


class ViewSnapshotTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-view-snapshot-")
        self.addCleanup(self.temporary.cleanup)
        self.environment = dict(
            os.environ,
            SWARM_STATE_HOME=str(Path(self.temporary.name) / "state"),
        )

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

    def member(self, database, run_id, name, state, *, display_name=None):
        args = [
            "member", database, "--run", run_id, "--name", name, "--role", "reviewer",
            "--task", "review evidence", "--state", state,
        ]
        if display_name is not None:
            args.extend(("--display-name", display_name))
        return int(self.run_cli(*args))

    def members_by_name(self, snapshot):
        return {member["name"]: member for member in snapshot["members"]}

    def test_latest_explicit_display_name_survives_snapshots_that_omit_it(self):
        database = Path(self.run_cli("init", "--host", "codex", "--chat", "display-name"))
        run = json.loads(self.run_cli("start", database, "--key", "names", "--title", "Display names"))

        first_id = self.member(database, run["run_id"], "audit_alias", "active", display_name="姚瑶复核")
        inherited_id = self.member(database, run["run_id"], "audit_alias", "waiting")
        updated_id = self.member(database, run["run_id"], "audit_alias", "completed", display_name="资深复核员")
        snapshot = swarm_view.read_snapshot(database, run_id=run["run_id"])

        member = self.members_by_name(snapshot)["audit_alias"]
        self.assertEqual(member["displayName"], "资深复核员")
        self.assertEqual(member["state"], "complete")
        rows = {event["id"]: event for event in snapshot["events"]}
        self.assertEqual(rows[first_id]["displayName"], "姚瑶复核")
        self.assertEqual(rows[inherited_id]["displayName"], "姚瑶复核")
        self.assertEqual(rows[updated_id]["displayName"], "资深复核员")

        self.run_cli("finish", database, "--run", run["run_id"], "--outcome", "completed")
        followup = json.loads(self.run_cli(
            "start", database, "--key", "next-task", "--title", "Next task"
        ))
        followup_id = self.member(database, followup["run_id"], "audit_alias", "active")
        followup_snapshot = swarm_view.read_snapshot(database, run_id=followup["run_id"])
        followup_member = self.members_by_name(followup_snapshot)["audit_alias"]
        self.assertEqual(followup_member["displayName"], "资深复核员")
        followup_event = next(
            event for event in followup_snapshot["events"] if event["id"] == followup_id
        )
        self.assertEqual(followup_event["displayName"], "资深复核员")

    def test_unreported_coordinator_has_run_source_and_real_report_takes_precedence(self):
        database = Path(self.run_cli("init", "--host", "codex", "--chat", "coordinator-row"))
        empty_run = json.loads(self.run_cli(
            "start", database, "--key", "empty", "--title", "No member reports"
        ))

        open_snapshot = swarm_view.read_snapshot(database, run_id=empty_run["run_id"])
        coordinator = self.members_by_name(open_snapshot)["coordinator"]
        self.assertTrue(coordinator["isCoordinator"])
        self.assertEqual(coordinator["stateSource"], "run")
        self.assertEqual(coordinator["stateLabel"], "负责统筹")
        self.assertEqual(coordinator["state"], "unknown")
        self.assertEqual(coordinator["updated"], swarm_view.iso_time(empty_run["started_at_ms"]))

        finished = json.loads(self.run_cli(
            "finish", database, "--run", empty_run["run_id"], "--outcome", "completed"
        ))
        closed_snapshot = swarm_view.read_snapshot(database, run_id=empty_run["run_id"])
        closed_coordinator = self.members_by_name(closed_snapshot)["coordinator"]
        self.assertEqual(closed_coordinator["stateSource"], "run")
        self.assertEqual(closed_coordinator["stateLabel"], "本轮已收尾")
        self.assertEqual(closed_coordinator["updated"], swarm_view.iso_time(finished["finished_at_ms"]))

        reported_run = json.loads(self.run_cli(
            "start", database, "--key", "reported", "--title", "Coordinator reported"
        ))
        self.member(
            database, reported_run["run_id"], "coordinator", "active", display_name="现场协调者"
        )
        reported_snapshot = swarm_view.read_snapshot(database, run_id=reported_run["run_id"])
        reported = self.members_by_name(reported_snapshot)["coordinator"]
        self.assertTrue(reported["isCoordinator"])
        self.assertEqual(reported["stateSource"], "member")
        self.assertEqual(reported["state"], "active")
        self.assertEqual(reported["displayName"], "现场协调者")


if __name__ == "__main__":
    unittest.main()
