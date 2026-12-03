"""Regression coverage for Codex-backed progress and managed view lifecycle."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from urllib.request import urlopen
from urllib.parse import urlsplit, urlunsplit
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
BOARD_CLI = SCRIPTS / "swarm_board.py"
VIEW_CLI = SCRIPTS / "swarm_view.py"
sys.path.insert(0, str(SCRIPTS))

import swarm_board  # noqa: E402
import swarm_codex  # noqa: E402
import swarm_view  # noqa: E402


PRIVATE_BOARD_TEXT = "PRIVATE_BOARD_SENTINEL"
PRIVATE_ROLLOUT_TEXT = "PRIVATE_ROLLOUT_SENTINEL"


def utc_text(milliseconds):
    return datetime.fromtimestamp(milliseconds / 1000, timezone.utc).isoformat().replace("+00:00", "Z")


class ProgressRegressionTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-progress-")
        self.addCleanup(self.temporary.cleanup)
        self.root_dir = Path(self.temporary.name)
        self.home = self.root_dir / "home"
        self.codex_home = self.root_dir / "codex-home"
        self.tmp = self.root_dir / "tmp"
        for directory in (self.home, self.codex_home, self.tmp):
            directory.mkdir(mode=0o700)

        # The fixture never reads the operator's real home or Codex database.
        unrelated_thread = str(uuid4())
        self.environment = os.environ.copy()
        self.environment.update({
            "HOME": str(self.home),
            "CODEX_HOME": str(self.codex_home),
            "CODEX_THREAD_ID": unrelated_thread,
            "TMPDIR": str(self.tmp),
        })
        environment_patch = patch.dict(os.environ, self.environment)
        environment_patch.start()
        self.addCleanup(environment_patch.stop)

    def run_script(self, script, *args, check=True, timeout=30):
        result = subprocess.run(
            [sys.executable, str(script), *map(str, args)],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if check and result.returncode:
            self.fail(f"{script.name} exited {result.returncode}: {result.stderr.strip()}")
        return result

    def new_board(self):
        result = self.run_script(BOARD_CLI, "init")
        database = Path(result.stdout.strip())
        self.assertTrue(database.is_file())
        self.assertTrue(database.parent.stat().st_mode & 0o700)
        with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as connection:
            created = connection.execute("SELECT created_at_ms FROM board_metadata").fetchone()
        self.assertIsNotNone(created)
        self.assertGreater(created[0], 0)
        return database

    def create_codex_state(self, start_ms, root_id, *, include_children=True):
        state_path = self.codex_home / "state_5.sqlite"
        connection = sqlite3.connect(state_path)
        connection.executescript(
            """
            CREATE TABLE threads (
                id TEXT PRIMARY KEY,
                rollout_path TEXT,
                agent_path TEXT,
                agent_nickname TEXT,
                agent_role TEXT,
                model TEXT,
                reasoning_effort TEXT,
                created_at_ms INTEGER,
                updated_at_ms INTEGER,
                created_at INTEGER,
                updated_at INTEGER
            );
            CREATE TABLE thread_spawn_edges (
                parent_thread_id TEXT NOT NULL,
                child_thread_id TEXT NOT NULL,
                status TEXT NOT NULL,
                PRIMARY KEY (parent_thread_id, child_thread_id)
            );
            """
        )

        def add_thread(thread_id, *, path="", role="", model="", effort="", created_ms=start_ms,
                       updated_ms=None, rollout_kind=None, partial_tail=False):
            updated_ms = updated_ms or max(created_ms, start_ms)
            rollout_path = ""
            if rollout_kind:
                relative = Path("sessions") / "2026" / "12" / "03" / f"rollout-{thread_id}.jsonl"
                target = self.codex_home / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                marker_time = utc_text(max(start_ms, created_ms))
                records = [{
                    "type": "event_msg",
                    "timestamp": marker_time,
                    "payload": {
                        "type": "task_started",
                        "time": marker_time,
                        "turn_id": str(uuid4()),
                        "task": PRIVATE_ROLLOUT_TEXT,
                    },
                }]
                if rollout_kind == "complete":
                    records.append({
                        "type": "event_msg",
                        "timestamp": marker_time,
                        "payload": {
                            "type": "task_complete",
                            "time": marker_time,
                            "turn_id": str(uuid4()),
                        },
                    })
                target.write_bytes(b"\n".join(json.dumps(item).encode() for item in records) + b"\n")
                if partial_tail:
                    with target.open("ab") as log:
                        log.write(b'{"type":"event_msg","payload":{"type":"task_complete"')
                rollout_path = str(relative)

            connection.execute(
                """INSERT INTO threads
                   (id, rollout_path, agent_path, agent_nickname, agent_role, model,
                    reasoning_effort, created_at_ms, updated_at_ms, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (thread_id, rollout_path, path, Path(path).name if path else None,
                 role or None, model or None, effort or None, created_ms, updated_ms,
                 created_ms // 1000, updated_ms // 1000),
            )

        add_thread(root_id)
        if include_children:
            started = max(start_ms + 1, time.time_ns() // 1_000_000 - 1000)
            now = max(started, time.time_ns() // 1_000_000)
            reviewer, builder = str(uuid4()), str(uuid4())
            other_root, foreign = str(uuid4()), str(uuid4())
            nested, legacy = str(uuid4()), str(uuid4())
            add_thread(reviewer, path="agents/reviewer", role="Codex review role", model="gpt-review",
                       effort="high", created_ms=started, updated_ms=now,
                       rollout_kind="active", partial_tail=True)
            add_thread(builder, path="agents/builder", role="Codex build role", model="gpt-build",
                       effort="medium", created_ms=started + 1, updated_ms=now,
                       rollout_kind="complete")
            add_thread(other_root)
            add_thread(foreign, path="agents/foreign", role="Foreign root child", created_ms=started,
                       updated_ms=now, rollout_kind="active")
            add_thread(nested, path="agents/nested", role="Nested child", created_ms=started,
                       updated_ms=now, rollout_kind="active")
            add_thread(legacy, path="agents/legacy", role="Old task", created_ms=max(1, start_ms - 86_400_000),
                       updated_ms=max(1, start_ms - 86_400_000), rollout_kind="complete")
            connection.executemany(
                "INSERT INTO thread_spawn_edges VALUES (?, ?, ?)",
                [
                    (root_id, reviewer, "open"),
                    (root_id, builder, "open"),
                    (other_root, foreign, "open"),
                    (reviewer, nested, "open"),
                    (root_id, legacy, "closed"),
                ],
            )
        connection.commit()
        connection.close()
        return state_path

    def managed_view_pids(self, database):
        if os.name != "posix":
            return []
        result = subprocess.run(
            ["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=5
        )
        matches = []
        expected = f"--board {database}"
        for line in result.stdout.splitlines():
            parts = line.strip().split(None, 1)
            if len(parts) != 2:
                continue
            try:
                pid = int(parts[0])
            except ValueError:
                continue
            command = parts[1]
            if str(VIEW_CLI) in command and expected in command and "--ensure-lock-fd" in command:
                matches.append(pid)
        return matches

    def stop_managed_view(self, database):
        pids = self.managed_view_pids(database)
        for pid in pids:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline and self.managed_view_pids(database):
            time.sleep(0.05)
        for pid in self.managed_view_pids(database):
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def test_codex_merge_limits_children_preserves_board_dependency_and_hides_private_text(self):
        database = self.new_board()
        with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as connection:
            (started,) = connection.execute("SELECT created_at_ms FROM board_metadata").fetchone()

        root_id = str(uuid4())
        self.create_codex_state(started, root_id)
        self.assertTrue((self.codex_home / "state_5.sqlite").is_file())

        recorded_member = {
            "name": "reviewer",
            "role": "人工复核员",
            "task": "核对访谈证据",
            "state": "waiting",
            "updated": utc_text(started),
            "dependency": "等待第二轮逐字稿",
        }
        swarm_board.post(database, "reviewer", "@all", "member", json.dumps(recorded_member))
        swarm_board.post(database, "coordinator", "reviewer", "message", PRIVATE_BOARD_TEXT)

        with patch.dict(os.environ, self.environment):
            snapshot = swarm_view.read_snapshot(database, root_id)

        members = {member["name"]: member for member in snapshot["members"]}
        self.assertIn("reviewer", members)
        self.assertIn("builder", members)  # Direct Codex child, not registered on the board.
        self.assertNotIn("foreign", members)  # Child of a different root.
        self.assertNotIn("nested", members)  # Grandchild, not a direct child of this root.
        self.assertNotIn("legacy", members)  # Thread predates this board.

        self.assertEqual(members["reviewer"]["task"], "核对访谈证据")
        self.assertEqual(members["reviewer"]["dependency"], "等待第二轮逐字稿")
        self.assertEqual(members["reviewer"]["state"], "waiting")
        self.assertEqual(members["reviewer"]["role"], "人工复核员")
        self.assertEqual(members["reviewer"]["model"], "gpt-review")

        self.assertEqual(members["builder"]["state"], "complete")
        self.assertEqual(members["builder"]["role"], "Codex build role")
        self.assertEqual(members["builder"]["model"], "gpt-build")
        self.assertEqual(members["builder"]["reasoningEffort"], "medium")
        rendered_data = json.dumps(snapshot, ensure_ascii=False)
        self.assertNotIn(PRIVATE_BOARD_TEXT, rendered_data)
        self.assertNotIn(PRIVATE_ROLLOUT_TEXT, rendered_data)

    @unittest.skipUnless(os.name == "posix", "managed views require POSIX permissions and signals")
    def test_ensure_reuses_link_recovers_stale_service_and_keeps_private_message_off_page(self):
        database = self.new_board()
        self.addCleanup(self.stop_managed_view, database)
        root_id = str(uuid4())
        self.create_codex_state(1, root_id, include_children=False)
        swarm_board.post(database, "coordinator", "worker", "message", PRIVATE_BOARD_TEXT)

        # Seed valid but stale per-board metadata pointing at a closed ephemeral port.
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            stale_port = listener.getsockname()[1]
        stale = {
            "port": stale_port,
            "token": "staleToken_" * 4,
            "instance": "staleInstance_" * 3,
            "database": swarm_view.database_key(database),
            "codex_thread": root_id,
        }
        metadata = swarm_view.metadata_path(database)
        metadata.write_text(json.dumps(stale), encoding="utf-8")
        metadata.chmod(0o600)

        def ensure():
            result = self.run_script(
                VIEW_CLI, "--board", database, "--port", "0", "--ensure", "--codex-thread", root_id
            )
            return result.stdout.strip()

        first_link = ensure()
        self.assertTrue(first_link.startswith("http://127.0.0.1:"))
        self.assertNotEqual(first_link, swarm_view.view_url(stale_port, stale["token"]))
        self.assertEqual(ensure(), first_link)

        first = urlsplit(first_link)
        page_url = urlunsplit((first.scheme, first.netloc, "/", first.query, ""))
        api_url = urlunsplit((first.scheme, first.netloc, "/api", first.query, ""))
        with urlopen(page_url, timeout=5) as response:
            page = response.read().decode("utf-8")
        with urlopen(api_url, timeout=5) as response:
            api = response.read().decode("utf-8")
        self.assertNotIn(PRIVATE_BOARD_TEXT, page)
        self.assertNotIn(PRIVATE_BOARD_TEXT, api)

        # Kill only this test's managed child; the next ensure must replace its stale metadata.
        first_pids = self.managed_view_pids(database)
        self.assertTrue(first_pids, "expected --ensure to own a managed view process")
        for pid in first_pids:
            os.kill(pid, signal.SIGTERM)
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and self.managed_view_pids(database):
            time.sleep(0.05)

        recovered_link = ensure()
        self.assertNotEqual(recovered_link, first_link)
        self.assertEqual(ensure(), recovered_link)
        saved = swarm_view.read_metadata(metadata)
        self.assertEqual(saved["codex_thread"], root_id)
        self.assertEqual(saved["database"], swarm_view.database_key(database))


if __name__ == "__main__":
    unittest.main()
