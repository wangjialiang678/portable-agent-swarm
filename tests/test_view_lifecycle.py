"""Managed view lifetime regressions, isolated from the user's swarm state."""

import concurrent.futures
import hmac
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from http.client import HTTPConnection, HTTPException
from urllib.parse import parse_qs, urlencode, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SOURCE_SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
OWNER_HEADER = "X-Swarm-Owner"
PRIVATE_BODY = "LIFECYCLE_PRIVATE_MESSAGE_SENTINEL"
TEST_IDLE_SECONDS = 2.0


class ViewLifecycleTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-view-lifecycle-")
        self.addCleanup(self.temporary.cleanup)
        root = Path(self.temporary.name)
        self.scripts = root / "scripts"
        shutil.copytree(SOURCE_SCRIPTS, self.scripts, ignore=shutil.ignore_patterns("__pycache__"))
        self.view_script = self.scripts / "swarm_view.py"
        self.board_script = self.scripts / "swarm_board.py"

        # Make only this disposable copy expire quickly; never edit the checked-out source.
        source = self.view_script.read_text(encoding="utf-8")
        source, replacements = re.subn(
            r"(?m)^MANAGED_IDLE_SECONDS\s*=\s*30\s*\*\s*60\s*$",
            f"MANAGED_IDLE_SECONDS = {TEST_IDLE_SECONDS}",
            source,
        )
        if replacements != 1:
            self.fail("expected one default managed idle timeout in the copied view script")
        self.view_script.write_text(source, encoding="utf-8")

        self.state_home = root / "state"
        self.state_home.mkdir(mode=0o700)
        self.state_home.chmod(0o700)
        self.environment = dict(os.environ, SWARM_STATE_HOME=str(self.state_home))
        self.addCleanup(self.stop_test_services)

    def run_cli(self, script, *args, check=True):
        result = subprocess.run(
            [sys.executable, str(script), *map(str, args)],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=15,
        )
        if check and result.returncode:
            self.fail(f"{script.name} exited {result.returncode}: {result.stderr.strip()}")
        return result

    def new_board(self, chat):
        result = self.run_cli(self.board_script, "init", "--host", "codex", "--chat", chat)
        return Path(result.stdout.strip())

    def start_run(self, database, key="lifecycle"):
        result = self.run_cli(
            self.board_script, "start", database, "--key", key, "--title", key,
        )
        return json.loads(result.stdout)

    def add_private_message(self, database, run_id):
        result = self.run_cli(
            self.board_script, "post", database, "--run", run_id,
            "--sender", "coordinator", "--to", "reviewer", "--kind", "message",
            "--text", PRIVATE_BODY,
        )
        return int(result.stdout.strip())

    def ensure(self, database, *, chat_host="codex", codex_thread=None, port=0, owner=False):
        args = [
            "--ensure", "--board", database, "--port", port, "--chat-host", chat_host,
        ]
        if codex_thread:
            args.extend(("--codex-thread", codex_thread))
        if owner:
            args.append("--owner")
        result = self.run_cli(self.view_script, *args)
        url = result.stdout.strip()
        self.assertTrue(url.startswith("http://127.0.0.1"), url)
        return url

    @staticmethod
    def metadata(database):
        path = database.with_name(f".{database.name}.swarm-view.json")
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def url_parts(url):
        parsed = urlsplit(url)
        query = parse_qs(parsed.query)
        fragment = parse_qs(parsed.fragment)
        return parsed.hostname, parsed.port or 80, query, fragment

    def request(self, url, route, *, run_id=None, event_id=None, owner_token=None):
        host, port, query, _ = self.url_parts(url)
        params = {"token": query["token"][0]}
        if run_id is not None:
            params["run"] = run_id
        if event_id is not None:
            params["event"] = event_id
        headers = {OWNER_HEADER: owner_token} if owner_token else {}
        connection = HTTPConnection(host, port, timeout=2)
        try:
            connection.request("GET", f"{route}?{urlencode(params)}", headers=headers)
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()

    def health_probe(self, metadata):
        challenge = "A" * 32
        expected = hmac.digest(
            metadata["instance"].encode("ascii"), challenge.encode("ascii"), "sha256",
        ).hex()
        connection = HTTPConnection("127.0.0.1", metadata["port"], timeout=0.25)
        try:
            connection.request("GET", f"/health?challenge={challenge}")
            response = connection.getresponse()
            proof = response.getheader("X-Swarm-View-Proof")
            response.read()
            return response.status == 200 and proof is not None and hmac.compare_digest(proof, expected)
        except (OSError, HTTPException):
            return False
        finally:
            connection.close()

    @staticmethod
    def port_is_open(port):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return True
        except OSError:
            return False

    def wait_for_port_closed(self, port, timeout=5):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if not self.port_is_open(port):
                return
            time.sleep(0.05)
        self.fail(f"managed view still listens on 127.0.0.1:{port}")

    def managed_pids(self):
        result = subprocess.run(
            ["ps", "-ww", "-axo", "pid=,command="],
            capture_output=True,
            text=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        pids = []
        for line in result.stdout.splitlines():
            fields = line.strip().split(maxsplit=1)
            if (len(fields) == 2 and str(self.view_script) in fields[1]
                    and "--ensure-lock-fd" in fields[1]):
                try:
                    pids.append(int(fields[0]))
                except ValueError:
                    continue
        return pids

    def wait_for_managed_count(self, expected, timeout=5):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            pids = self.managed_pids()
            if len(pids) == expected:
                return pids
            time.sleep(0.05)
        self.fail(f"expected {expected} managed view process(es), found {self.managed_pids()}")

    def stop_test_services(self):
        # Only processes launched from this test's unique temporary scripts directory.
        for pid in self.managed_pids():
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline and self.managed_pids():
            time.sleep(0.05)

    def change_copied_html(self):
        panel_script = self.scripts / "swarm_panel.py"
        source = panel_script.read_text(encoding="utf-8")
        marker = '</html>\n"""'
        self.assertIn(marker, source)
        panel_script.write_text(
            source.replace(marker, '<!-- lifecycle version change -->\n' + marker, 1),
            encoding="utf-8",
        )

    def test_concurrent_repeated_ensure_is_idempotent_and_board_local(self):
        first = self.new_board("lifecycle-first")
        second = self.new_board("lifecycle-second")
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            urls = list(executor.map(lambda _: self.ensure(first), range(4)))

        self.assertEqual(len(set(urls)), 1)
        first_host, first_port, _, _ = self.url_parts(urls[0])
        self.assertEqual(first_host, "127.0.0.1")
        self.wait_for_managed_count(1)

        second_url = self.ensure(second)
        _, second_port, _, _ = self.url_parts(second_url)
        self.assertNotEqual(first_port, second_port)
        self.assertTrue(self.port_is_open(first_port))
        self.assertTrue(self.port_is_open(second_port))
        self.assertEqual(len(self.managed_pids()), 2)

    def test_host_and_html_switches_close_old_ports_and_keep_owner_credentials(self):
        database = self.new_board("lifecycle-switch")
        initial = self.ensure(database, chat_host="workbuddy", owner=True)
        _, initial_port, _, initial_fragment = self.url_parts(initial)
        initial_meta = self.metadata(database)
        self.assertEqual(initial_meta.get("lifecycle_version"), 1)
        self.assertEqual(initial_meta.get("owner_token"), initial_fragment["owner"][0])

        # Supplying the old port explicitly while switching host must fall back to a new port.
        switched = self.ensure(
            database, chat_host="codex", port=initial_port, owner=True,
        )
        _, switched_port, _, switched_fragment = self.url_parts(switched)
        switched_meta = self.metadata(database)
        self.assertNotEqual(switched_port, initial_port)
        self.wait_for_port_closed(initial_port)
        self.assertEqual(switched_meta["token"], initial_meta["token"])
        self.assertEqual(switched_meta["owner_token"], initial_meta["owner_token"])
        self.assertEqual(switched_fragment["owner"][0], initial_fragment["owner"][0])
        self.assertEqual(switched_meta["chat_host"], "codex")
        self.assertEqual(len(self.wait_for_managed_count(1)), 1)

        # Change only the disposable HTML source, then request its current port explicitly.
        self.change_copied_html()
        versioned = self.ensure(database, chat_host="codex", port=switched_port, owner=True)
        _, versioned_port, _, versioned_fragment = self.url_parts(versioned)
        versioned_meta = self.metadata(database)
        self.assertNotEqual(versioned_port, switched_port)
        self.wait_for_port_closed(switched_port)
        self.assertNotEqual(versioned_meta["view_version"], switched_meta["view_version"])
        self.assertEqual(versioned_meta["token"], initial_meta["token"])
        self.assertEqual(versioned_meta["owner_token"], initial_meta["owner_token"])
        self.assertEqual(versioned_fragment["owner"][0], initial_fragment["owner"][0])
        self.assertEqual(len(self.wait_for_managed_count(1)), 1)

        # The share link remains public-only; only its separate owner credential opens details.
        run = self.start_run(database)
        event_id = self.add_private_message(database, run["run_id"])
        share_status, share_body = self.request(
            versioned, "/api", run_id=run["run_id"],
        )
        owner_status, owner_body = self.request(
            versioned, "/api/owner/message", run_id=run["run_id"], event_id=event_id,
            owner_token=versioned_fragment["owner"][0],
        )
        denied_status, _ = self.request(
            versioned, "/api/owner/message", run_id=run["run_id"], event_id=event_id,
        )
        self.assertEqual(share_status, 200)
        self.assertNotIn(PRIVATE_BODY.encode(), share_body)
        self.assertEqual(owner_status, 200)
        self.assertIn(PRIVATE_BODY.encode(), owner_body)
        self.assertEqual(denied_status, 404)

    def test_health_and_repeated_ensure_do_not_renew_idle_deadline(self):
        database = self.new_board("lifecycle-no-renew")
        url = self.ensure(database)
        _, port, _, _ = self.url_parts(url)
        metadata = self.metadata(database)
        start = time.monotonic()

        time.sleep(TEST_IDLE_SECONDS * 0.4)
        self.assertEqual(self.ensure(database), url)
        deadline = start + TEST_IDLE_SECONDS + 0.5
        while time.monotonic() < deadline:
            self.health_probe(metadata)
            time.sleep(0.15)

        self.wait_for_port_closed(port)
        self.wait_for_managed_count(0)

    def test_successful_shared_and_owner_data_requests_renew_then_expire(self):
        database = self.new_board("lifecycle-renew")
        run = self.start_run(database)
        event_id = self.add_private_message(database, run["run_id"])
        url = self.ensure(database, owner=True)
        _, port, _, fragment = self.url_parts(url)

        time.sleep(TEST_IDLE_SECONDS * 0.65)
        shared_status, shared_body = self.request(url, "/api", run_id=run["run_id"])
        owner_status, owner_body = self.request(
            url, "/api/owner/message", run_id=run["run_id"], event_id=event_id,
            owner_token=fragment["owner"][0],
        )
        self.assertEqual(shared_status, 200)
        self.assertNotIn(PRIVATE_BODY.encode(), shared_body)
        self.assertEqual(owner_status, 200)
        self.assertIn(PRIVATE_BODY.encode(), owner_body)

        # This passes the original deadline but stays inside the renewed lease.
        time.sleep(TEST_IDLE_SECONDS * 0.65)
        self.assertTrue(self.port_is_open(port))
        self.wait_for_port_closed(port, timeout=4)
        self.wait_for_managed_count(0)

    def test_cross_host_codex_root_switch_rotates_credentials_but_same_host_root_change_is_rejected(self):
        database = self.new_board("lifecycle-root-switch")
        workbuddy_url = self.ensure(database, chat_host="workbuddy", owner=True)
        _, workbuddy_port, workbuddy_query, workbuddy_fragment = self.url_parts(workbuddy_url)
        workbuddy_meta = self.metadata(database)

        codex_url = self.ensure(
            database, chat_host="codex", codex_thread="root-one",
            port=workbuddy_port, owner=True,
        )
        _, codex_port, codex_query, codex_fragment = self.url_parts(codex_url)
        codex_meta = self.metadata(database)
        self.assertNotEqual(codex_port, workbuddy_port)
        self.wait_for_port_closed(workbuddy_port)
        self.assertNotEqual(codex_query["token"][0], workbuddy_query["token"][0])
        self.assertNotEqual(codex_fragment["owner"][0], workbuddy_fragment["owner"][0])
        self.assertEqual(codex_meta["chat_host"], "codex")
        self.assertEqual(codex_meta["codex_thread"], "root-one")
        self.assertEqual(len(self.wait_for_managed_count(1)), 1)

        rejected = self.run_cli(
            self.view_script, "--ensure", "--board", database, "--port", codex_port,
            "--chat-host", "codex", "--codex-thread", "root-two", "--owner", check=False,
        )
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn("different Codex root", rejected.stderr)
        self.assertEqual(self.metadata(database), codex_meta)
        self.assertTrue(self.port_is_open(codex_port))
        self.assertEqual(len(self.wait_for_managed_count(1)), 1)

        # Switching back to a rootless host also retires the Codex-root view and rotates both links.
        back_to_workbuddy = self.ensure(
            database, chat_host="workbuddy", port=codex_port, owner=True,
        )
        _, back_port, back_query, back_fragment = self.url_parts(back_to_workbuddy)
        back_meta = self.metadata(database)
        self.assertNotEqual(back_port, codex_port)
        self.wait_for_port_closed(codex_port)
        self.assertNotEqual(back_query["token"][0], codex_query["token"][0])
        self.assertNotEqual(back_fragment["owner"][0], codex_fragment["owner"][0])
        self.assertEqual(back_meta["chat_host"], "workbuddy")
        self.assertIsNone(back_meta["codex_thread"])
        self.assertEqual(len(self.wait_for_managed_count(1)), 1)


if __name__ == "__main__":
    unittest.main()
