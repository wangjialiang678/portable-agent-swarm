"""CLI-level tests for the local SQLite swarm board (standard library only)."""

import concurrent.futures
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills" / "portable-swarm" / "scripts" / "swarm_board.py"


class BoardCliTest(unittest.TestCase):
    def run_cli(self, *args, check=True):
        result = subprocess.run(
            [sys.executable, str(CLI), *map(str, args)],
            capture_output=True,
            text=True,
            timeout=45,
        )
        if check and result.returncode != 0:
            self.fail(f"CLI exited {result.returncode}: {result.stderr.strip()}")
        return result

    def new_board(self):
        result = self.run_cli("init")
        database = Path(result.stdout.strip())
        self.assertTrue(database.is_absolute())
        self.assertTrue(database.is_file())
        return database

    def post(self, database, sender, kind, text):
        result = self.run_cli(
            "post",
            database,
            "--sender",
            sender,
            "--to",
            "coordinator",
            "--kind",
            kind,
            "--text",
            text,
        )
        return int(result.stdout.strip())

    def read(self, database, after=0):
        result = self.run_cli("read", database, "--after", after)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def test_ten_concurrent_writers_are_retained_and_read_after_is_ordered(self):
        database = self.new_board()
        count = 10
        start = threading.Barrier(count)

        def writer(index):
            start.wait(timeout=15)
            return self.run_cli(
                "post",
                database,
                "--sender",
                f"writer-{index:02d}",
                "--to",
                "coordinator",
                "--kind",
                "work",
                "--text",
                f"message-{index:02d}",
                check=False,
            )

        with concurrent.futures.ThreadPoolExecutor(max_workers=count) as pool:
            results = list(pool.map(writer, range(count)))

        failures = [f"{item.returncode}: {item.stderr.strip()}" for item in results if item.returncode]
        self.assertEqual(failures, [], f"concurrent post failed: {failures}")

        events = self.read(database)
        self.assertEqual(len(events), count)
        self.assertCountEqual(
            [event["text"] for event in events],
            [f"message-{index:02d}" for index in range(count)],
        )
        event_ids = [event["id"] for event in events]
        self.assertEqual(event_ids, sorted(event_ids))
        self.assertEqual(len(set(event_ids)), count)

        after = event_ids[4]
        later_events = self.read(database, after=after)
        self.assertEqual(
            [event["id"] for event in later_events],
            [event_id for event_id in event_ids if event_id > after],
        )

    def test_mode_events_stay_on_their_board(self):
        first_board = self.new_board()
        second_board = self.new_board()
        self.assertNotEqual(first_board, second_board)

        self.post(first_board, "coordinator", "mode", "swarm=on")
        self.post(first_board, "coordinator", "mode", "swarm=off")
        self.post(second_board, "coordinator", "mode", "swarm=on")

        first_events = self.read(first_board)
        second_events = self.read(second_board)
        self.assertEqual([event["text"] for event in first_events], ["swarm=on", "swarm=off"])
        self.assertEqual([event["text"] for event in second_events], ["swarm=on"])
        self.assertTrue(all(event["kind"] == "mode" for event in first_events + second_events))
        self.assertEqual(
            [event["id"] for event in first_events],
            sorted(event["id"] for event in first_events),
        )

        # The board stores mode messages only; this does not exercise host mode behavior.

    def test_post_to_missing_path_does_not_create_it(self):
        with tempfile.TemporaryDirectory() as temporary:
            missing_directory = Path(temporary) / "not-created"
            database = missing_directory / "board.sqlite3"
            result = self.run_cli(
                "post",
                database,
                "--sender",
                "writer",
                "--to",
                "coordinator",
                "--kind",
                "work",
                "--text",
                "must-not-create-a-board",
                check=False,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(missing_directory.exists())
            self.assertFalse(database.exists())


if __name__ == "__main__":
    unittest.main()
