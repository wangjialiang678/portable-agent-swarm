#!/usr/bin/env python3
"""Serve a read-only, loopback-only view of a swarm board."""

import argparse
from base64 import b64encode
from contextlib import ExitStack, contextmanager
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
from threading import Lock
import time
from urllib.parse import parse_qsl

from swarm_board import (
    handoff_acknowledgements, has_runs, item_notice_metadata, iter_events, list_runs,
    open_board, owner_message_summaries, public_items, resolve_run, stored_findings, target_name,
)
from swarm_codex import codex_thread_id, iso_time, merge_codex_members
from swarm_panel import HTML, SCRIPT, STYLE


BROADCAST = {"@all", "all"}
COORDINATOR = "coordinator"
VIEW_PROTOCOL_VERSION = 9
VIEW_VERSION = f"{VIEW_PROTOCOL_VERSION}:{sha256(HTML).hexdigest()}"
MANAGED_LIFECYCLE_VERSION = 1
MANAGED_IDLE_SECONDS = 30 * 60
MANAGED_POLL_SECONDS = 0.25
MANAGED_START_SECONDS = 10
CHAT_HOSTS = ("codex", "workbuddy", "dsh")
OWNER_HEADER = "X-Swarm-Owner"
OWNER_API = "/api/owner"
MESSAGE_API = "/api/owner/message"
SYSTEM_EVENT_KINDS = {"mode", "member", "review", "item"}
SUMMARY_LIMIT = 96
SHORT_MULTILINE_LIMIT = 64
LINE_BREAK = re.compile(r"\r\n?|\n")
SENTENCE_BREAK = re.compile(r"(?<=[。！？])|(?<=[.!?])(?=\s|$)")
HASH_EVIDENCE = re.compile(
    r"(?:哈希(?:值)?|(?<![a-z0-9_-])(?:hash|sha-?256)(?:[ \t]*(?:摘要|digest))?)"
    r"[ \t]*(?:[:：=][ \t]*)?`?[0-9a-f]{8,}(?![a-z0-9])",
    re.I,
)
ACTION_REQUEST = re.compile(r"(?:^|[。！？.!?；;，,：:\s])(?:请(?!求|假|款)|麻烦|下一步|接下来|please\b)", re.I)
LEAD_PUNCTUATION = re.compile(r"[。！？；：，]+|[.!?,;:]+(?=\s|$)")
LEAD_SEPARATOR = re.compile(r"(?:[^\S\r\n]*(?:\r\n?|\n))+|[^\S\r\n]+")
MESSAGE_LINK = re.compile(r"\[[^\]\r\n]+\]\(https?://[^\s<>()]+\)|https?://[^\s<>、，。；！？）】]+", re.I)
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


class UnknownPrivateMessage(ValueError):
    pass


def is_private_message(sender, recipient, kind):
    if not display_value(kind) or kind.strip().casefold() in SYSTEM_EVENT_KINDS:
        return False
    try:
        target_name(display_value(sender) or "")
        target_name(display_value(recipient) or "")
    except ValueError:
        return False
    return True


def summarize_message(message, registered_summary):
    if registered_summary := display_value(registered_summary):
        text, source = registered_summary, "public"
    elif message := display_value(message):
        text = re.split(r"[\r\n]|(?<=[。！？])|(?<=[.!?])\s+", message, maxsplit=1)[0]
        source = "excerpt"
    else:
        return None, None
    text = " ".join(text.split())
    if len(text) > SUMMARY_LIMIT:
        text = text[:SUMMARY_LIMIT - 1].rstrip() + "…"
    return text, source


def hash_evidence_boundary(body, start):
    evidence = HASH_EVIDENCE.search(body, start)
    if not evidence:
        return None
    boundary = None
    for sentence in SENTENCE_BREAK.finditer(body, start):
        if sentence.start() > evidence.start():
            break
        boundary = sentence.start()
    # A separate evidence sentence can fold away. Keep an actionable continuation visible.
    if boundary is not None and not ACTION_REQUEST.search(body[boundary:]):
        return boundary
    return None


def present_private_message(message, registered_summary):
    """Give the owner a lead and the browser's UTF-16 offset into the stored body."""
    body = message.rstrip()
    start = len(body) - len(body.lstrip())
    summary = display_value(registered_summary)
    if not body:
        return {"lead": summary, "detailStart": None}

    if summary:
        # Match whole text or a genuine prefix, allowing different line endings and trailing spaces.
        pattern = r"[^\S\r\n]*(?:\r\n?|\n)".join(
            re.escape(line.rstrip()) for line in LINE_BREAK.split(summary)
        )
        match = re.compile(pattern).match(body, start)
        if not match:
            return {"lead": summary, "detailStart": 0}
        end = match.end()
        punctuation = LEAD_PUNCTUATION.match(body, end)
        if punctuation:
            end = punctuation.end()
        elif end < len(body) and not (body[end].isspace() or body[end - 1] in "。！？；："):
            return {"lead": summary, "detailStart": 0}
    else:
        first_line = LINE_BREAK.search(body, start)
        length = len(body) - start
        if length <= SUMMARY_LIMIT and (not first_line or (
            length <= SHORT_MULTILINE_LIMIT and len(LINE_BREAK.split(body[start:], maxsplit=3)) <= 3
        )):
            end = hash_evidence_boundary(body, start)
            if end is None:
                return {"lead": body[start:], "detailStart": None}
        else:
            first_line_end = first_line.start() if first_line else len(body)
            end = min(start + SUMMARY_LIMIT, first_line_end)
            if end < first_line_end:
                sentences = list(SENTENCE_BREAK.finditer(body, start, end))
                words = list(re.finditer(r"\s+", body[start:end]))
                if sentences:
                    end = sentences[-1].start()
                elif words and words[-1].start() >= SUMMARY_LIMIT // 2:
                    end = start + words[-1].start()
                for link in MESSAGE_LINK.finditer(body, start):
                    if link.start() >= end:
                        break
                    if end < link.end():
                        end = link.start() if link.start() > start else link.end()
                        break

    # Keep indentation within subsequent paragraphs, skipping the separator between blocks.
    separator = LEAD_SEPARATOR.match(body, end)
    detail = separator.end() if separator else end
    return {
        "lead": body[start:end].rstrip(),
        "detailStart": len(body[:detail].encode("utf-16-le", errors="surrogatepass")) // 2
        if detail < len(body) else None,
    }


def read_private_message(database, run_id, event_id):
    with open_board(database, "ro") as connection:
        connection.execute("BEGIN")
        if has_runs(connection):
            row = connection.execute(
                "SELECT sender, recipient, kind, text FROM events WHERE id = ? AND run_id IS ?",
                (event_id, run_id),
            ).fetchone()
        elif run_id is None:
            row = connection.execute(
                "SELECT sender, recipient, kind, text FROM events WHERE id = ?", (event_id,),
            ).fetchone()
        else:
            row = None
    if row is None or not isinstance(row[3], str) or not is_private_message(*row[:3]):
        raise UnknownPrivateMessage("message not found")
    return {"text": row[3]}


def codex_window(runs, selected):
    for index, run in enumerate(runs):
        if run["run_id"] == selected:
            end = run["finished_at_ms"]
            if index:
                next_start = runs[index - 1]["started_at_ms"]
                end = next_start if end is None else min(end, next_start)
            return run["started_at_ms"], end
    return None


def read_snapshot(database, codex_thread=None, run_id=None, *, chat_host=None, owner=False):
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
        items = public_items(connection, selected) if selected is not None else []
        item_notices = item_notice_metadata(connection, selected) if selected is not None else {}
        message_summaries = {
            entry["event_id"]: entry["summary"] for entry in owner_message_summaries(connection, selected)
        } if owner else {}

    members, events = {}, []
    item_changes = {change["event_id"] for item in items for change in item["timeline"]}
    item_summaries = {
        (item["id"], change["version"]): display_value(change["summary"]) or item["title"]
        for item in items for change in item["timeline"]
    } if owner else {}

    def get_member(name):
        return members.setdefault(name, {"name": name, "state": "unknown"})

    for event_id, sender, recipient, kind, message, timestamp in rows:
        notice = item_notices.get(event_id)
        # The public item projection already represents changes and answers.
        if event_id in item_changes or (not owner and notice and notice["notification"] == "decision_answer"):
            continue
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
        elif owner and isinstance(message, str) and is_private_message(sender, recipient, kind):
            summary = message_summaries.get(event_id)
            if not summary and notice:
                summary = item_summaries.get((notice["item_id"], notice["item_version"]))
            event["privateSummary"], event["privateSummarySource"] = summarize_message(message, summary)
            event["privateMessage"] = present_private_message(message, summary)
        if kind == "handoff":
            acknowledged_at = acknowledgements.get(event_id)
            event.update(
                acknowledged=acknowledged_at is not None,
                acknowledged_at_ms=acknowledged_at,
                acknowledgedAt=iso_time(acknowledged_at),
            )
        if notice:
            event["itemNotice"] = {
                field: notice[field]
                for field in ("item_id", "item_version", "notification", "canceled", "delivery_status")
            }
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
    if chat_host is None and codex_thread:
        chat_host = "codex"
    thread_id = codex_thread_id(codex_thread) if chat_host == "codex" and codex_thread else None
    chat = {"host": chat_host, "url": f"codex://threads/{thread_id}" if thread_id else None}
    snapshot = {
        "members": member_rows, "events": events, "runs": runs, "run_id": selected,
        "findings": findings, "items": items, "chat": chat,
    }
    if owner:
        snapshot["owner"] = True
    return snapshot


def csp_hash(value):
    return "sha256-" + b64encode(sha256(value.encode("utf-8")).digest()).decode("ascii")


CSP = (
    "default-src 'none'; connect-src 'self'; frame-ancestors 'none'; "
    f"script-src '{csp_hash(SCRIPT)}'; style-src '{csp_hash(STYLE)}'"
)


def health_proof(instance, challenge):
    return hmac.digest(instance.encode("ascii"), challenge.encode("ascii"), "sha256").hex()


def view_query(query, token, *, detail=False):
    allowed = {"token", "run", "event"} if detail else {"token", "run"}
    try:
        fields = parse_qsl(
            query, keep_blank_values=True, strict_parsing=True, errors="strict", max_num_fields=len(allowed),
        )
    except ValueError:
        return None
    values = dict(fields)
    if len(values) != len(fields) or not values.keys() <= allowed or (detail and values.keys() != allowed):
        return None
    supplied = values.get("token", "").encode("utf-8")
    if not secrets.compare_digest(supplied, token.encode("ascii")):
        return None
    for key in values.keys() - {"token"}:
        value = values[key]
        if detail and key == "run" and value == "legacy":
            values[key] = None
        elif re.fullmatch(r"[1-9][0-9]{0,18}", value) and int(value) < 2**63:
            values[key] = int(value)
        else:
            return None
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
        try:
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            return
        if status == 200 and proof is None and isinstance(self.server, ManagedViewServer):
            self.server.record_activity()

    def do_GET(self):
        path, _, query = self.path.partition("?")
        challenge = re.fullmatch(r"challenge=([A-Za-z0-9_-]{32})", query)
        owner = path in {OWNER_API, MESSAGE_API}
        params = view_query(query, self.server.token, detail=path == MESSAGE_API) if (
            owner or path in {"/", "/api"}
        ) else None
        authorized_probe = path == "/health" and self.server.instance and challenge
        if (self.headers.get_all("Host") != [self.server.host] or not (params or authorized_probe)
                or (owner and not self.owner_authorized())):
            self.reply(404, "text/plain; charset=utf-8", b"Not found")
            return
        try:
            self.check_database_identity()
            if isinstance(self.server, ManagedViewServer) and not self.server.is_active():
                raise ValueError("view expired")
            if authorized_probe:
                proof = health_proof(self.server.instance, challenge.group(1))
                self.reply(200, "text/plain; charset=utf-8", b"", proof=proof)
                return
            if path == "/":
                self.reply(200, "text/html; charset=utf-8", HTML)
                return
            if path == MESSAGE_API:
                payload = read_private_message(self.server.database, params["run"], params["event"])
            else:
                payload = read_snapshot(
                    self.server.database, self.server.codex_thread, params.get("run"),
                    chat_host=getattr(self.server, "chat_host", None), owner=owner,
                )
            self.check_database_identity()
        except UnknownRun:
            self.reply(404, "application/json", b'{"error":"run not found"}')
            return
        except UnknownPrivateMessage:
            self.reply(404, "application/json", b'{"error":"message not found"}')
            return
        except (OSError, ValueError, sqlite3.Error):
            self.reply(503, "application/json", b'{"error":"board unavailable"}')
            return
        self.reply(200, "application/json", json.dumps(payload, ensure_ascii=False).encode("utf-8"))

    def owner_authorized(self):
        token = getattr(self.server, "owner_token", None)
        supplied = self.headers.get_all(OWNER_HEADER)
        return bool(token and token != self.server.token and supplied and len(supplied) == 1 and secrets.compare_digest(
            supplied[0].encode("utf-8"), token.encode("ascii"),
        ))

    def check_database_identity(self):
        if self.server.database_key and database_key(self.server.database) != self.server.database_key:
            raise ValueError("board was replaced")


class ManagedViewServer(ThreadingHTTPServer):
    def serve_until_retired(self, path):
        self.activity_lock = Lock()
        self.record_activity()
        self.timeout = MANAGED_POLL_SECONDS
        while self.is_active():
            try:
                require_private_board_dir(self.database)
                current = read_metadata(path)
                if (not current or current["instance"] != self.instance
                        or current.get("database") != self.database_key
                        or database_key(self.database) != self.database_key):
                    return
            except (OSError, ValueError):
                return
            self.handle_request()

    def record_activity(self):
        with self.activity_lock:
            self.last_activity = time.monotonic()

    def is_active(self):
        with self.activity_lock:
            return time.monotonic() - self.last_activity < MANAGED_IDLE_SECONDS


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


def new_view_token(token_file, retired_tokens=()):
    if token_file:
        token = read_token(token_file)
        if token in retired_tokens:
            raise ValueError("--token-file must use a new token when the Codex root changes")
        return token
    while True:
        token = secrets.token_urlsafe(24)
        if token not in retired_tokens:
            return token


def metadata_path(database):
    return database.with_name(f".{database.name}.swarm-view.json")


def lifetime_lock_path(database):
    return database.with_name(f".{database.name}.swarm-view-lifecycle.lock")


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
    owner_token = metadata.get("owner_token")
    if (not isinstance(owner_token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}", owner_token)
            or owner_token in (metadata["token"], metadata["instance"])):
        metadata.pop("owner_token", None)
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


def view_url(port, token, owner_token=None):
    host = "127.0.0.1" if port == 80 else f"127.0.0.1:{port}"
    fragment = f"#owner={owner_token}" if owner_token else ""
    return f"http://{host}/?token={token}{fragment}"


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


def acquire_managed_lifetime(lock, timeout=MANAGED_START_SECONDS):
    import fcntl

    deadline = time.monotonic() + timeout
    while True:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except BlockingIOError:
            if time.monotonic() >= deadline:
                raise ValueError("the previous local swarm view did not retire") from None
            time.sleep(.05)


def changes_codex_scope(previous, codex_thread, chat_host):
    old_root = previous.get("codex_thread")
    old_host = previous.get("chat_host")
    other_hosts = ("workbuddy", "dsh")
    return (
        old_host == "codex" and bool(old_root) and chat_host in other_hosts and codex_thread is None
        or chat_host == "codex" and bool(codex_thread) and old_host in other_hosts and old_root is None
    )


def ensure_view(database, port, token_file, codex_thread, chat_host=None, *, owner=False):
    chat_host = chat_host or ("codex" if codex_thread else None)
    require_private_board_dir(database)
    import fcntl

    with open_board(database, "ro"):
        pass
    lock_path = database.with_name(f".{database.name}.swarm-view.lock")
    path = metadata_path(database)
    with open_private_file(lock_path, os.O_RDWR | os.O_CREAT) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        previous = read_metadata(path)
        same_board = previous is not None and previous.get("database") == database_key(database)
        rotate_tokens = same_board and previous.get("codex_thread") != codex_thread
        reuse_token = False
        if same_board and view_is_live(previous):
            if previous.get("lifecycle_version") != MANAGED_LIFECYCLE_VERSION:
                raise ValueError("stop this board's older managed local swarm view, then retry --ensure")
            if rotate_tokens and not changes_codex_scope(previous, codex_thread, chat_host):
                raise ValueError("the local view is already running with a different Codex root")
            if (not rotate_tokens and previous.get("view_version") == VIEW_VERSION
                    and previous.get("chat_host") == chat_host and (not owner or previous.get("owner_token"))):
                return view_url(previous["port"], previous["token"], previous.get("owner_token") if owner else None)
            reuse_token = not rotate_tokens
        elif rotate_tokens:
            # A failed probe can race either retirement or an unresponsive listener.
            # Confirm that no managed view still owns the board before changing scope.
            try:
                with open_private_file(lifetime_lock_path(database), os.O_RDWR) as lifetime_lock:
                    acquire_managed_lifetime(lifetime_lock, timeout=2 * MANAGED_POLL_SECONDS)
            except FileNotFoundError:
                pass
        if (reuse_token or rotate_tokens) and port == previous["port"]:
            port = 0

        command = [
            sys.executable, str(Path(__file__).resolve()), "--board", str(database),
            "--port", str(port), "--ensure-lock-fd", str(lock.fileno()),
        ]
        if reuse_token:
            command.append("--ensure-reuse-token")
        else:
            if rotate_tokens:
                command.append("--ensure-rotate-tokens")
            if token_file:
                retired_tokens = (previous["token"], previous.get("owner_token")) if rotate_tokens else ()
                new_view_token(token_file, retired_tokens)
                command.extend(("--token-file", str(token_file.absolute())))
        if codex_thread:
            command.extend(("--codex-thread", codex_thread))
        if chat_host:
            command.extend(("--chat-host", chat_host))
        process = subprocess.Popen(
            command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, start_new_session=True, pass_fds=(lock.fileno(),),
        )
        try:
            deadline = time.monotonic() + MANAGED_START_SECONDS
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise ValueError("could not start the local swarm view")
                current = read_metadata(path)
                if (current and current != previous and current.get("view_version") == VIEW_VERSION
                        and (not owner or current.get("owner_token")) and view_is_live(current)):
                    return view_url(current["port"], current["token"], current.get("owner_token") if owner else None)
                time.sleep(.05)
            raise ValueError("timed out starting the local swarm view")
        except BaseException:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            raise


def serve_view(database, port, token_file, lock_fd, codex_thread, reuse_token=False, *,
               chat_host=None, owner=False, rotate_tokens=False):
    chat_host = chat_host or ("codex" if codex_thread else None)
    if lock_fd is not None:
        require_private_board_dir(database)
    key = database_key(database)
    read_snapshot(database, codex_thread, chat_host=chat_host)
    if database_key(database) != key:
        raise ValueError("board was replaced during startup")
    owner_token = None
    retired_tokens = ()
    if reuse_token or rotate_tokens:
        previous = read_metadata(metadata_path(database))
        if not previous or previous.get("database") != key:
            raise ValueError("could not verify the previous local swarm view")
    if reuse_token:
        token = previous["token"]
        owner_token = previous.get("owner_token")
    else:
        if rotate_tokens:
            retired_tokens = (previous["token"], previous.get("owner_token"))
        token = new_view_token(token_file, retired_tokens)
    # A managed listener can serve both links without exposing its owner credential
    # in the shared link. Standalone listeners grant owner access only when requested.
    if owner or lock_fd is not None:
        while owner_token is None or owner_token == token or owner_token in retired_tokens:
            owner_token = secrets.token_urlsafe(32)
    with ExitStack() as stack:
        if lock_fd is not None:
            ensure_lock = stack.enter_context(os.fdopen(lock_fd, "rb"))
            # ExitStack closes the listener before releasing its lifecycle lock.
            lifetime_lock = stack.enter_context(open_private_file(
                lifetime_lock_path(database), os.O_RDWR | os.O_CREAT,
            ))
        server_type = ThreadingHTTPServer if lock_fd is None else ManagedViewServer
        server = server_type(("127.0.0.1", port), ViewHandler)
        if rotate_tokens and server.server_port == previous["port"]:
            # If the previous view expired, the OS may have reassigned its port.
            with server:
                server = server_type(("127.0.0.1", 0), ViewHandler)
        stack.enter_context(server)
        server.database = database
        server.host = "127.0.0.1" if server.server_port == 80 else f"127.0.0.1:{server.server_port}"
        server.token = token
        server.owner_token = owner_token
        server.instance = None
        server.codex_thread = codex_thread
        server.chat_host = chat_host
        server.database_key = key
        if lock_fd is None:
            print(view_url(server.server_port, token, owner_token), flush=True)
            server.serve_forever()
            return

        server.instance = secrets.token_urlsafe(24)
        path = metadata_path(database)
        # Publish the handoff after binding. Start handling requests after the previous
        # listener observes the handoff, closes, and releases its lock.
        write_metadata(path, {
            "port": server.server_port, "token": token, "owner_token": owner_token, "instance": server.instance,
            "database": server.database_key, "codex_thread": codex_thread, "chat_host": chat_host,
            "view_version": VIEW_VERSION, "lifecycle_version": MANAGED_LIFECYCLE_VERSION,
        })
        acquire_managed_lifetime(lifetime_lock)
        ensure_lock.close()
        server.serve_until_retired(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", required=True, type=Path, metavar="DB")
    parser.add_argument("--port", default=0, type=int)
    parser.add_argument("--token-file", type=Path, metavar="FILE", help="reuse a private token on POSIX")
    parser.add_argument("--ensure", action="store_true", help="print or start a managed local view")
    parser.add_argument("--owner", action="store_true", help="print a private link for reading directed messages")
    parser.add_argument("--codex-thread", metavar="ROOT_ID", help="include members of this Codex root")
    parser.add_argument("--chat-host", choices=CHAT_HOSTS, help="identify the original chat for decision replies")
    parser.add_argument("--ensure-lock-fd", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--ensure-reuse-token", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--ensure-rotate-tokens", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    if args.ensure and args.ensure_lock_fd is not None:
        parser.error("--ensure and the managed child options cannot be combined")
    if args.ensure_reuse_token and (args.ensure_lock_fd is None or args.token_file is not None):
        parser.error("managed token reuse requires the managed child lock and no token file")
    if args.ensure_rotate_tokens and (args.ensure_lock_fd is None or args.ensure_reuse_token):
        parser.error("managed token rotation requires the managed child lock and cannot reuse tokens")
    if args.codex_thread and args.chat_host not in (None, "codex"):
        parser.error("--codex-thread requires the Codex chat host")
    try:
        database = args.board.resolve(strict=True)
        if args.ensure:
            url = ensure_view(database, args.port, args.token_file, args.codex_thread, args.chat_host, owner=args.owner)
            print(url, flush=True)
        else:
            serve_view(database, args.port, args.token_file, args.ensure_lock_fd, args.codex_thread,
                       args.ensure_reuse_token, chat_host=args.chat_host, owner=args.owner,
                       rotate_tokens=args.ensure_rotate_tokens)
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
