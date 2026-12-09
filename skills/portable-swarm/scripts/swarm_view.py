#!/usr/bin/env python3
"""Serve a read-only, loopback-only view of a swarm board."""

import argparse
from base64 import b64encode
from contextlib import contextmanager
from hashlib import sha256
import hmac
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import parse_qsl

from swarm_board import handoff_acknowledgements, iter_events, list_runs, open_board, resolve_run, stored_findings
from swarm_codex import iso_time, merge_codex_members
from swarm_panel import HTML, SCRIPT, STYLE


BROADCAST = {"@all", "all"}
COORDINATOR = "coordinator"
VIEW_PROTOCOL_VERSION = 5
VIEW_VERSION = f"{VIEW_PROTOCOL_VERSION}:{sha256(HTML).hexdigest()}"
STATES = {
    "active": "active", "running": "active", "working": "active", "活跃": "active",
    "waiting": "waiting", "idle": "waiting", "等待": "waiting",
    "complete": "complete", "completed": "complete", "done": "complete", "完成": "complete",
    "blocked": "blocked", "阻塞": "blocked",
}


def display_value(value):
    if isinstance(value, str):
        return value.strip() or None
    return None


def member_name(value):
    name = display_value(value)
    if name and name.casefold() not in BROADCAST:
        return name.lstrip("@") or None
    return None


class UnknownRun(ValueError):
    pass


def codex_window(runs, selected):
    for index, run in enumerate(runs):
        if run["run_id"] == selected:
            end = run["finished_at_ms"]
            if index:
                next_start = runs[index - 1]["started_at_ms"]
                end = next_start if end is None else min(end, next_start)
            return run["started_at_ms"], end
    return None


def read_snapshot(database, codex_thread=None, run_id=None):
    with open_board(database, "ro") as connection:
        connection.execute("BEGIN")
        try:
            selected = resolve_run(connection, run_id)
        except ValueError as error:
            raise UnknownRun("run not found") from error
        runs = list_runs(connection)
        rows = list(iter_events(connection, run_id=selected))
        findings = stored_findings(connection, selected, rows=rows)
        acknowledgements = handoff_acknowledgements(connection, selected)

    members, events = {}, []

    def get_member(name):
        return members.setdefault(name, {"name": name, "state": "unknown"})

    for event_id, sender, recipient, kind, message, timestamp in rows:
        sender_name = member_name(sender)
        recipient_name = member_name(recipient)
        if kind != "mode":
            if sender_name:
                get_member(sender_name)
            if recipient_name:
                get_member(recipient_name)

        event = {
            "id": event_id,
            "sender": sender,
            "to": recipient,
            "kind": kind,
            "time": iso_time(timestamp) if type(timestamp) is int else display_value(timestamp),
        }
        broadcast = (display_value(recipient) or "").casefold() in BROADCAST
        if kind == "member" and broadcast:
            try:
                snapshot = json.loads(message)
            except (TypeError, ValueError, RecursionError):
                snapshot = None
            if isinstance(snapshot, dict) and (name := member_name(snapshot.get("name"))):
                state = display_value(snapshot.get("state")) or "unknown"
                updated = display_value(snapshot.get("updated")) or event["time"]
                member = get_member(name)
                member.update(
                    role=display_value(snapshot.get("role")),
                    task=display_value(snapshot.get("task")),
                    state=STATES.get(state.casefold(), "unknown"),
                    stateSource="member",
                    dependency=display_value(snapshot.get("dependency")),
                    updated=updated,
                    updateId=event_id,
                )
                if display_name := display_value(snapshot.get("displayName")):
                    member["displayName"] = display_name
                event.update(
                    member=name,
                    displayName=member.get("displayName", name),
                    state=member["state"],
                    time=updated,
                )
        elif broadcast:
            event["text"] = message
            if sender_name and kind != "mode":
                get_member(sender_name)["message"] = event
        if kind == "handoff":
            acknowledged_at = acknowledgements.get(event_id)
            event.update(
                acknowledged=acknowledged_at is not None,
                acknowledged_at_ms=acknowledged_at,
                acknowledgedAt=iso_time(acknowledged_at),
            )
        events.append(event)
    run = next((run for run in runs if run["run_id"] == selected), None)
    coordinator = None
    if run is not None:
        coordinator = get_member(COORDINATOR)
        coordinator["isCoordinator"] = True
        coordinator.setdefault("displayName", "协调者")
        if not coordinator.get("role"):
            coordinator["role"] = "主代理"
        if not coordinator.get("updateId"):
            finished_at = run["finished_at_ms"]
            coordinator.update(
                stateSource="run",
                stateLabel="负责统筹" if finished_at is None else "本轮已收尾",
                updated=iso_time(run["started_at_ms"] if finished_at is None else finished_at),
            )
        del members[COORDINATOR]

    member_rows = list(members.values())
    if codex_thread:
        window = codex_window(runs, selected)
        member_rows = merge_codex_members(database, member_rows, thread_id=codex_thread, window=window)
    if coordinator is not None:
        member_rows = [coordinator, *(member for member in member_rows if member["name"] != COORDINATOR)]
    for member in member_rows:
        member.setdefault("displayName", member["name"])
    return {"members": member_rows, "events": events, "runs": runs, "run_id": selected, "findings": findings}


def csp_hash(value):
    return "sha256-" + b64encode(sha256(value.encode("utf-8")).digest()).decode("ascii")


CSP = (
    "default-src 'none'; connect-src 'self'; frame-ancestors 'none'; "
    f"script-src '{csp_hash(SCRIPT)}'; style-src '{csp_hash(STYLE)}'"
)


def health_proof(instance, challenge):
    return hmac.digest(instance.encode("ascii"), challenge.encode("ascii"), "sha256").hex()


def view_query(query, token):
    try:
        fields = parse_qsl(query, keep_blank_values=True, strict_parsing=True, errors="strict", max_num_fields=2)
    except ValueError:
        return None
    values = dict(fields)
    if len(values) != len(fields) or not values.keys() <= {"token", "run"}:
        return None
    supplied = values.get("token", "").encode("utf-8")
    if not secrets.compare_digest(supplied, token.encode("ascii")):
        return None
    value = values.get("run")
    if value is None:
        return values
    if not re.fullmatch(r"[1-9][0-9]{0,18}", value) or int(value) >= 2**63:
        return None
    values["run"] = int(value)
    return values


class ViewHandler(BaseHTTPRequestHandler):
    server_version = "SwarmView"
    sys_version = ""

    def log_message(self, format_string, *args):
        pass

    def reply(self, status, content_type, body, *, proof=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        if proof is not None:
            self.send_header("X-Swarm-View-Proof", proof)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        path, _, query = self.path.partition("?")
        challenge = re.fullmatch(r"challenge=([A-Za-z0-9_-]{32})", query)
        params = view_query(query, self.server.token) if path in {"/", "/api"} else None
        authorized_probe = path == "/health" and self.server.instance and challenge
        if self.headers.get_all("Host") != [self.server.host] or not (params or authorized_probe):
            self.reply(404, "text/plain; charset=utf-8", b"Not found")
            return
        try:
            if self.server.database_key and database_key(self.server.database) != self.server.database_key:
                raise ValueError("board was replaced")
            if authorized_probe:
                proof = health_proof(self.server.instance, challenge.group(1))
                self.reply(200, "text/plain; charset=utf-8", b"", proof=proof)
                return
            if path == "/":
                self.reply(200, "text/html; charset=utf-8", HTML)
                return
            snapshot = read_snapshot(self.server.database, self.server.codex_thread, params.get("run"))
        except UnknownRun:
            self.reply(404, "application/json", b'{"error":"run not found"}')
            return
        except (OSError, ValueError, sqlite3.Error):
            self.reply(503, "application/json", b'{"error":"board unavailable"}')
            return
        self.reply(200, "application/json", json.dumps(snapshot, ensure_ascii=False).encode("utf-8"))


@contextmanager
def open_private_file(path, flags=os.O_RDONLY):
    descriptor = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(descriptor, "rb") as file:
        info = os.fstat(file.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise ValueError("expected a private regular file owned by the current user")
        yield file


def read_token(path):
    if os.name != "posix":
        raise ValueError("--token-file requires POSIX file permissions")
    with open_private_file(path) as token_file:
        token = token_file.read(130)
    if not re.fullmatch(rb"[A-Za-z0-9_-]{32,128}\n?", token):
        raise ValueError("--token-file must contain a URL-safe token of 32 to 128 characters")
    return token.rstrip(b"\n").decode("ascii")


def metadata_path(database):
    return database.with_name(f".{database.name}.swarm-view.json")


def database_key(database):
    info = database.stat()
    return [info.st_dev, info.st_ino]


def read_metadata(path):
    try:
        with open_private_file(path) as file:
            metadata = json.loads(file.read(2048))
    except (FileNotFoundError, UnicodeError, json.JSONDecodeError, RecursionError):
        return None
    if not isinstance(metadata, dict):
        return None
    port = metadata.get("port")
    if type(port) is not int or not 0 < port <= 65535:
        return None
    for key in ("token", "instance"):
        value = metadata.get(key)
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", value):
            return None
    return metadata


def write_metadata(path, metadata):
    file = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", delete=False
    )
    temporary = Path(file.name)
    try:
        with file:
            json.dump(metadata, file)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def view_url(port, token):
    host = "127.0.0.1" if port == 80 else f"127.0.0.1:{port}"
    return f"http://{host}/?token={token}"


def view_is_live(metadata):
    challenge = secrets.token_urlsafe(24)
    expected = health_proof(metadata["instance"], challenge).encode("ascii")
    connection = HTTPConnection("127.0.0.1", metadata["port"], timeout=1)
    try:
        connection.request("GET", f"/health?challenge={challenge}")
        response = connection.getresponse()
        proof = response.getheader("X-Swarm-View-Proof")
        return (
            response.status == 200
            and proof is not None
            and secrets.compare_digest(proof.encode("latin-1"), expected)
        )
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def require_private_board_dir(database):
    if os.name != "posix":
        raise ValueError("--ensure requires POSIX file permissions and locking")
    info = database.parent.stat()
    if info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise ValueError("--ensure requires a private board directory owned by the current user")


def ensure_view(database, port, token_file, codex_thread):
    require_private_board_dir(database)
    import fcntl

    with open_board(database, "ro"):
        pass
    lock_path = database.with_name(f".{database.name}.swarm-view.lock")
    path = metadata_path(database)
    with open_private_file(lock_path, os.O_RDWR | os.O_CREAT) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        previous = read_metadata(path)
        reuse_token = False
        if previous and previous.get("database") == database_key(database) and view_is_live(previous):
            if previous.get("codex_thread") != codex_thread:
                raise ValueError("the local view is already running with a different Codex root")
            if previous.get("view_version") == VIEW_VERSION:
                return view_url(previous["port"], previous["token"])
            # Older servers cannot authenticate a shutdown request. Replace their discovery
            # record only once a new listener is ready, leaving their process and port alone.
            reuse_token = True
            if port == previous["port"]:
                port = 0

        command = [
            sys.executable, str(Path(__file__).resolve()), "--board", str(database),
            "--port", str(port), "--ensure-lock-fd", str(lock.fileno()),
        ]
        if reuse_token:
            command.append("--ensure-reuse-token")
        elif token_file:
            read_token(token_file)
            command.extend(("--token-file", str(token_file.absolute())))
        if codex_thread:
            command.extend(("--codex-thread", codex_thread))
        process = subprocess.Popen(
            command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, start_new_session=True, pass_fds=(lock.fileno(),),
        )
        try:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise ValueError("could not start the local swarm view")
                current = read_metadata(path)
                if (current and current != previous and current.get("view_version") == VIEW_VERSION
                        and view_is_live(current)):
                    return view_url(current["port"], current["token"])
                time.sleep(.05)
            raise ValueError("timed out starting the local swarm view")
        except BaseException:
            if process.poll() is None:
                process.terminate()
            raise


def serve_view(database, port, token_file, lock_fd, codex_thread, reuse_token=False):
    if lock_fd is not None:
        require_private_board_dir(database)
    read_snapshot(database, codex_thread)
    if reuse_token:
        previous = read_metadata(metadata_path(database))
        if not previous or previous.get("database") != database_key(database):
            raise ValueError("could not preserve the previous view token")
        token = previous["token"]
    else:
        token = read_token(token_file) if token_file else secrets.token_urlsafe(24)
    with ThreadingHTTPServer(("127.0.0.1", port), ViewHandler) as server:
        server.database = database
        server.host = "127.0.0.1" if server.server_port == 80 else f"127.0.0.1:{server.server_port}"
        server.token = token
        server.instance = None
        server.codex_thread = codex_thread
        server.database_key = None
        if lock_fd is None:
            print(view_url(server.server_port, token), flush=True)
        else:
            with os.fdopen(lock_fd, "rb"):
                server.instance = secrets.token_urlsafe(24)
                server.database_key = database_key(database)
                write_metadata(metadata_path(database), {
                    "port": server.server_port, "token": token, "instance": server.instance,
                    "database": server.database_key, "codex_thread": codex_thread,
                    "view_version": VIEW_VERSION,
                })
        server.serve_forever()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", required=True, type=Path, metavar="DB")
    parser.add_argument("--port", default=0, type=int)
    parser.add_argument("--token-file", type=Path, metavar="FILE", help="reuse a private token on POSIX")
    parser.add_argument("--ensure", action="store_true", help="print or start a managed local view")
    parser.add_argument("--codex-thread", metavar="ROOT_ID", help="include members of this Codex root")
    parser.add_argument("--ensure-lock-fd", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--ensure-reuse-token", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    if args.ensure and args.ensure_lock_fd is not None:
        parser.error("--ensure and the managed child options cannot be combined")
    if args.ensure_reuse_token and (args.ensure_lock_fd is None or args.token_file is not None):
        parser.error("managed token reuse requires the managed child lock and no token file")
    try:
        database = args.board.resolve(strict=True)
        if args.ensure:
            print(ensure_view(database, args.port, args.token_file, args.codex_thread), flush=True)
        else:
            serve_view(database, args.port, args.token_file, args.ensure_lock_fd, args.codex_thread, args.ensure_reuse_token)
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
