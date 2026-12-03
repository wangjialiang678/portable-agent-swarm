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

from swarm_board import open_board


BROADCAST = {"@all", "all"}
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


def read_snapshot(database, codex_thread=None):
    with open_board(database, "ro") as connection:
        columns = {column[1] for column in connection.execute("PRAGMA table_info(events)")}
        time_column = next(
            (name for name in ("created_at", "timestamp", "time", "updated", "updated_at")
             if name in columns),
            "NULL",
        )
        rows = connection.execute(
            f"SELECT id, sender, recipient, kind, text, {time_column} FROM events ORDER BY id"
        ).fetchall()

    members, events = {}, []

    def get_member(name):
        return members.setdefault(name, {"name": name, "state": "unknown"})

    for event_id, sender, recipient, kind, message, timestamp in rows:
        sender_name = member_name(sender)
        recipient_name = member_name(recipient)
        if sender_name:
            get_member(sender_name)
        if recipient_name:
            get_member(recipient_name)

        event = {
            "id": event_id,
            "sender": sender,
            "to": recipient,
            "kind": kind,
            "time": display_value(timestamp),
        }
        if kind == "member":
            try:
                snapshot = json.loads(message)
            except (TypeError, ValueError, RecursionError):
                snapshot = None
            if isinstance(snapshot, dict) and (name := member_name(snapshot.get("name"))):
                state = display_value(snapshot.get("state")) or "unknown"
                updated = display_value(snapshot.get("updated")) or event["time"]
                get_member(name).update(
                    role=display_value(snapshot.get("role")),
                    task=display_value(snapshot.get("task")),
                    state=STATES.get(state.casefold(), "unknown"),
                    dependency=display_value(snapshot.get("dependency")),
                    updated=updated,
                    updateId=event_id,
                )
                event.update(member=name, state=members[name]["state"], time=updated)
        else:
            broadcast = (display_value(recipient) or "").casefold() in BROADCAST
            if broadcast:
                event["text"] = message
                if sender_name:
                    get_member(sender_name)["message"] = event
        events.append(event)
    member_rows = list(members.values())
    if codex_thread:
        from swarm_codex import merge_codex_members

        member_rows = merge_codex_members(database, member_rows, thread_id=codex_thread)
    return {"members": member_rows, "events": events}


STYLE = """
:root {
  color-scheme: light;
  font: 15px/1.4 system-ui, sans-serif;
  color: #182230;
  background: #f6f8fb;
}
* { box-sizing: border-box; }
body { margin: 0; }
main { max-width: 88rem; margin: auto; padding: clamp(.75rem, 2.4vw, 2rem); }
header { display: flex; justify-content: space-between; align-items: baseline; gap: .5rem 1rem;
  flex-wrap: wrap; margin-bottom: .8rem; }
h1, h2, p, dl, dd { margin: 0; }
h1 { font-size: clamp(1.5rem, 4vw, 2rem); letter-spacing: -.025em; }
h2 { font-size: 1rem; margin-bottom: .55rem; }
#connection, .role, .empty, dt, .event-time, .preview-message { color: #526178; }
#connection { font-size: .875rem; }
#connection[data-error] { color: #a32121; }
#counts { list-style: none; padding: 0; margin: 0 0 .75rem; display: grid; gap: .45rem;
  grid-template-columns: repeat(5, minmax(0, 1fr)); }
.count { display: flex; align-items: center; justify-content: space-between; gap: .35rem;
  padding: .35rem .65rem; border: 1px solid #dbe3ee; border-radius: .5rem; background: #fff; }
.count strong { font-size: 1.1rem; font-variant-numeric: tabular-nums; }
.status { display: inline-flex; align-items: center; gap: .35rem; white-space: nowrap;
  font-size: .84rem; }
.status::before { content: ""; flex: 0 0 .45rem; height: .45rem; border-radius: 50%;
  background: #65758b; }
.status.active::before { background: #1a73e8; }
.status.waiting::before { background: #a65e04; }
.status.complete::before { background: #188350; }
.status.blocked::before { background: #ae3434; }
.table-wrap, #events { background: #fff; border: 1px solid #dbe3ee; border-radius: .5rem; }
.table-wrap { margin-bottom: 1.35rem; overflow: hidden; }
table { width: 100%; table-layout: fixed; border-collapse: collapse; text-align: left; }
th, td { padding: .38rem .65rem; }
thead th { color: #526178; background: #eff3f8; font-size: .8rem; font-weight: 600; }
thead th:nth-child(1) { width: 21%; }
thead th:nth-child(2) { width: 10%; }
thead th:nth-child(4) { width: 20%; }
thead th:nth-child(5) { width: 7rem; }
tbody tr + tr { border-top: 1px solid #e5ebf2; }
.member-row.expandable { cursor: pointer; }
.member-row.expandable:hover, .member-row:focus-within { background: #f4f8ff; }
.member-name, .role, .preview { display: block; overflow: hidden; text-overflow: ellipsis;
  white-space: nowrap; }
.member-name { font-weight: 600; }
.role, .empty, .event-time, .preview-message { font-size: .8rem; }
.event-time { font-variant-numeric: tabular-nums; white-space: nowrap; }
.preview-message, .preview-task { line-height: 1.3; }
.expand { display: flex; align-items: center; width: 100%; gap: .35rem; overflow: hidden;
  padding: 0; border: 0; background: none; color: inherit; cursor: pointer; text-align: left;
  font: inherit; }
.expand::before { content: ""; flex: 0 0 .36rem; height: .36rem;
  border: solid #526178; border-width: 0 1px 1px 0; transform: rotate(-45deg); }
.expand[aria-expanded="true"]::before { transform: rotate(45deg) translateY(-.1rem); }
.expand:focus-visible { outline: 2px solid #1a73e8; outline-offset: 2px; }
.detail td { padding: .6rem .9rem; background: #f6f8fb; overflow-wrap: anywhere; }
.detail dl { display: grid; grid-template-columns: max-content minmax(0, 1fr);
  gap: .45rem .7rem; font-size: .9rem; }
.detail dd { white-space: pre-wrap; }
.detail .event-time { display: block; }
#events { list-style: none; padding: 0; margin: 0; overflow-wrap: anywhere; }
#events li { display: grid; gap: .15rem; padding: .625rem .875rem; }
#events li + li { border-top: 1px solid #e5ebf2; }
.event-meta { display: flex; flex-wrap: wrap; justify-content: space-between; gap: .2rem .75rem; }
.event-text { white-space: pre-wrap; }
@media (max-width: 42rem) {
  #counts { gap: .25rem; }
  .count { padding: .3rem .25rem; justify-content: center; gap: .2rem; }
  .count strong, .count .status { font-size: .8rem; }
  .count .status::before { display: none; }
  thead { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
  table, tbody { display: block; }
  .member-row { display: grid; grid-template-columns: minmax(0, 1fr) auto auto;
    grid-template-areas: "name status time" "task task task" "dependency dependency dependency";
    align-items: baseline; column-gap: .65rem; row-gap: .2rem; padding: .45rem .65rem; }
  .member-row td { padding: 0; min-width: 0; }
  .name-cell { grid-area: name; }
  .status-cell { grid-area: status; }
  .task-cell { grid-area: task; }
  .dependency-cell { grid-area: dependency; font-size: .8rem; color: #526178; }
  .time-cell { grid-area: time; }
  .detail:not([hidden]), .detail td { display: block; }
}
"""


SCRIPT = """
const states = { active: "活跃", waiting: "等待", complete: "完成", blocked: "阻塞", unknown: "未知" };
const kinds = { mode: "模式", member: "成员状态", ready: "交付", task: "任务",
  assign: "分派", message: "消息", check: "验收", handoff: "交接" };
const membersNode = document.getElementById("members");
const countsNode = document.getElementById("counts");
const eventsNode = document.getElementById("events");
const connection = document.getElementById("connection");
const countNodes = new Map();
const expandedMembers = new Set();
const timeFormat = new Intl.DateTimeFormat("zh-CN", {
  hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23"
});
let previous = "";

function node(tag, value, className) {
  const result = document.createElement(tag);
  if (value !== undefined) result.textContent = value;
  if (className) result.className = className;
  return result;
}

function eventTime(value, id) {
  if (!value) return node("span", id ? "#" + id : "—", "event-time");
  const date = new Date(value);
  const parsed = !Number.isNaN(date.getTime());
  const result = node(parsed ? "time" : "span", parsed ? timeFormat.format(date) : value, "event-time");
  result.title = value;
  if (parsed) result.dateTime = date.toISOString();
  return result;
}

function status(state) {
  return node("span", states[state], "status " + state);
}

for (const state of Object.keys(states)) {
  const item = node("li", undefined, "count");
  const count = node("strong", "0");
  item.append(status(state), count);
  countNodes.set(state, count);
  countsNode.append(item);
}

function cell(className) {
  const result = node("td", undefined, className);
  result.setAttribute("role", "cell");
  return result;
}

function memberRow(member, index, rows) {
  const row = node("tr", undefined, "member-row");
  row.setAttribute("role", "row");
  const name = cell("name-cell");
  const nameText = node("span", member.name, "member-name");
  nameText.title = member.name;
  const memberStatus = cell("status-cell");
  memberStatus.append(status(member.state));
  const activity = cell("task-cell");
  const recent = member.message;
  const model = [member.model, member.reasoningEffort ? "推理档位 " + member.reasoningEffort : null]
    .filter(Boolean).join(" · ");
  activity.append(node("p", member.task || (member.source === "codex" ? "任务说明待上报" : "—"),
    "preview preview-task"));
  if (recent?.text) activity.append(node("p", recent.text, "preview preview-message"));
  const dependency = cell("dependency-cell");
  dependency.append(node("p", member.dependency || "—", "preview"));
  const time = cell("time-cell");
  time.append(recent?.id > (member.updateId || 0)
    ? eventTime(recent.time, recent.id) : eventTime(member.updated, member.updateId));
  row.append(name, memberStatus, activity, dependency, time);
  rows.append(row);

  if (!member.task && !member.dependency && !recent?.text && !model) {
    name.append(nameText);
  } else {
    const button = node("button", undefined, "expand");
    button.type = "button";
    button.dataset.member = member.name;
    button.append(nameText);
    name.append(button);
    row.classList.add("expandable");
    const detail = node("tr", undefined, "detail");
    detail.setAttribute("role", "row");
    detail.id = "member-detail-" + index;
    button.setAttribute("aria-controls", detail.id);
    const detailCell = cell();
    detailCell.colSpan = 5;
    const fields = node("dl");
    for (const [label, value] of [["当前任务", member.task], ["依赖 / 下一步", member.dependency],
      ["最近公开消息", recent?.text], ["模型", model]]) {
      if (!value) continue;
      const field = node("dd", value);
      if (label === "最近公开消息") field.append(eventTime(recent.time, recent.id));
      fields.append(node("dt", label), field);
    }
    detailCell.append(fields);
    detail.append(detailCell);
    rows.append(detail);

    function setExpanded(open) {
      detail.hidden = !open;
      button.setAttribute("aria-expanded", String(open));
      if (open) expandedMembers.add(member.name);
      else expandedMembers.delete(member.name);
    }
    setExpanded(expandedMembers.has(member.name));
    button.addEventListener("click", () => setExpanded(detail.hidden));
    row.addEventListener("click", event => {
      if (!button.contains(event.target) && !window.getSelection()?.toString()) {
        setExpanded(detail.hidden);
      }
    });
  }
  const role = [member.role, member.source === "codex" ? "来自 Codex" : null].filter(Boolean).join(" · ");
  if (role) name.append(node("p", role, "role"));
}

function eventRow(event) {
  const row = node("li");
  const meta = node("div", undefined, "event-meta");
  const label = Object.hasOwn(kinds, event.kind) ? kinds[event.kind] : event.kind;
  meta.append(node("span", label + " · " + event.sender + " → " + event.to),
    eventTime(event.time, event.id));
  row.append(meta);
  if (event.member) {
    row.append(node("p", event.member + " · " + states[event.state], "event-text"));
  } else if (event.kind !== "member") {
    row.append(node("p", event.text ?? "定向消息", "event-text"));
  }
  return row;
}

function render(data) {
  const focusedMember = document.activeElement.dataset.member;
  const memberRows = document.createDocumentFragment();
  let index = 0;
  for (const [state, count] of countNodes) {
    const matching = data.members.filter(member => member.state === state);
    count.textContent = matching.length;
    for (const member of matching) memberRow(member, ++index, memberRows);
  }
  if (!index) {
    const row = node("tr");
    const empty = cell("empty");
    empty.colSpan = 5;
    empty.textContent = "暂无成员";
    row.append(empty);
    memberRows.append(row);
  }
  membersNode.replaceChildren(memberRows);
  if (focusedMember) {
    const button = Array.from(membersNode.querySelectorAll(".expand"))
      .find(candidate => candidate.dataset.member === focusedMember);
    button?.focus({ preventScroll: true });
  }
  const rows = document.createDocumentFragment();
  for (const event of data.events.slice().reverse()) rows.append(eventRow(event));
  if (!rows.childNodes.length) rows.append(node("li", "暂无事件", "empty"));
  eventsNode.replaceChildren(rows);
}

async function refresh() {
  try {
    const response = await fetch("/api" + location.search, { cache: "no-store" });
    if (!response.ok) throw new Error("board unavailable");
    const payload = await response.text();
    if (payload !== previous) {
      render(JSON.parse(payload));
      previous = payload;
    }
    connection.removeAttribute("data-error");
    connection.textContent = "每 2 秒更新";
  } catch (error) {
    connection.setAttribute("data-error", "");
    connection.textContent = "连接中断，正在重试";
  } finally {
    setTimeout(refresh, 2000);
  }
}

refresh();
"""


HTML = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>蜂群进度</title>
  <style>{STYLE}</style>
</head>
<body>
  <main>
    <header><h1>蜂群进度</h1><p id="connection" role="status">读取任务板…</p></header>
    <ul id="counts" aria-label="成员状态人数"></ul>
    <div class="table-wrap">
      <table aria-label="成员状态" role="table">
        <thead role="rowgroup">
          <tr role="row">
            <th scope="col">成员</th><th scope="col">状态</th><th scope="col">任务 / 最近公开消息</th>
            <th scope="col">依赖 / 下一步</th><th scope="col">最近更新</th>
          </tr>
        </thead>
        <tbody id="members" role="rowgroup"></tbody>
      </table>
    </div>
    <section aria-labelledby="events-heading">
      <h2 id="events-heading">整队事件流</h2>
      <ol id="events"></ol>
    </section>
  </main>
  <script>{SCRIPT}</script>
</body>
</html>
""".encode("utf-8")


def csp_hash(value):
    return "sha256-" + b64encode(sha256(value.encode("utf-8")).digest()).decode("ascii")


CSP = (
    "default-src 'none'; connect-src 'self'; frame-ancestors 'none'; "
    f"script-src '{csp_hash(SCRIPT)}'; style-src '{csp_hash(STYLE)}'"
)


def health_proof(instance, challenge):
    return hmac.digest(instance.encode("ascii"), challenge.encode("ascii"), "sha256").hex()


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
        authorized_view = path in {"/", "/api"} and secrets.compare_digest(
            query.encode("latin-1"), self.server.query
        )
        authorized_probe = path == "/health" and self.server.instance and challenge
        if self.headers.get_all("Host") != [self.server.host] or not (authorized_view or authorized_probe):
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
            snapshot = read_snapshot(self.server.database, self.server.codex_thread)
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
        if previous and previous.get("database") == database_key(database) and view_is_live(previous):
            if previous.get("codex_thread") != codex_thread:
                raise ValueError("the local view is already running with a different Codex root")
            return view_url(previous["port"], previous["token"])

        command = [
            sys.executable, str(Path(__file__).resolve()), "--board", str(database),
            "--port", str(port), "--ensure-lock-fd", str(lock.fileno()),
        ]
        if token_file:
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
                if current and current != previous and view_is_live(current):
                    return view_url(current["port"], current["token"])
                time.sleep(.05)
            raise ValueError("timed out starting the local swarm view")
        except BaseException:
            if process.poll() is None:
                process.terminate()
            raise


def serve_view(database, port, token_file, lock_fd, codex_thread):
    if lock_fd is not None:
        require_private_board_dir(database)
    read_snapshot(database, codex_thread)
    token = read_token(token_file) if token_file else secrets.token_urlsafe(24)
    with ThreadingHTTPServer(("127.0.0.1", port), ViewHandler) as server:
        server.database = database
        server.host = "127.0.0.1" if server.server_port == 80 else f"127.0.0.1:{server.server_port}"
        server.query = f"token={token}".encode("ascii")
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
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    if args.ensure and args.ensure_lock_fd is not None:
        parser.error("--ensure and the managed child options cannot be combined")
    try:
        database = args.board.resolve(strict=True)
        if args.ensure:
            print(ensure_view(database, args.port, args.token_file, args.codex_thread), flush=True)
        else:
            serve_view(database, args.port, args.token_file, args.ensure_lock_fd, args.codex_thread)
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
