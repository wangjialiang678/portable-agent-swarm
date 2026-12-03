#!/usr/bin/env python3
"""Serve a read-only, loopback-only view of a swarm board."""

import argparse
from base64 import b64encode
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import secrets
import sqlite3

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


def read_snapshot(database):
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
    return {"members": list(members.values()), "events": events}


STYLE = """
:root {
  color-scheme: light;
  font: 16px/1.55 system-ui, sans-serif;
  color: #182230;
  background: #f6f8fb;
}
* { box-sizing: border-box; }
body { margin: 0; }
main { max-width: 76rem; margin: auto; padding: clamp(1rem, 4vw, 3rem); }
header { display: flex; justify-content: space-between; align-items: baseline; gap: .5rem 1rem;
  flex-wrap: wrap; margin-bottom: 1.5rem; }
h1, h2, h3, p, dl { margin: 0; }
h1 { font-size: clamp(1.5rem, 4vw, 2.25rem); letter-spacing: -.025em; }
h2 { font-size: 1.125rem; margin-bottom: .75rem; }
h3 { font-size: 1rem; }
#connection, .count, .role, .empty, dt, time { color: #526178; }
#connection { font-size: .875rem; }
#connection[data-error] { color: #a32121; }
#members { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
  align-items: start; gap: 1rem; margin-bottom: 2rem; }
.group { border: 1px solid #dbe3ee; border-radius: .75rem; background: #eff3f8; padding: .75rem;
  min-width: 0; }
.group h2 { display: flex; align-items: center; gap: .5rem; }
.dot { width: .5rem; height: .5rem; border-radius: 50%; background: #65758b; }
.active .dot { background: #1a73e8; }
.waiting .dot { background: #a65e04; }
.complete .dot { background: #188350; }
.blocked .dot { background: #ae3434; }
.count, .empty, dt, time { font-size: .8125rem; }
.count { margin-left: auto; }
.card, #events { background: #fff; border: 1px solid #dbe3ee; border-radius: .5rem; }
.card { padding: .75rem; margin-top: .625rem; overflow-wrap: anywhere; }
.role { font-size: .875rem; }
dl { display: grid; row-gap: .5rem; margin-top: .65rem; }
dd { margin: 0; white-space: pre-wrap; }
.update { display: block; margin-top: .65rem; }
#events { list-style: none; padding: 0; margin: 0; overflow-wrap: anywhere; }
#events li { display: grid; gap: .15rem; padding: .625rem .875rem; }
#events li + li { border-top: 1px solid #e5ebf2; }
.event-meta { display: flex; flex-wrap: wrap; justify-content: space-between; gap: .2rem .75rem; }
.event-text { white-space: pre-wrap; }
"""


SCRIPT = """
const states = { active: "活跃", waiting: "等待", complete: "完成", blocked: "阻塞", unknown: "未知" };
const kinds = { mode: "模式", member: "成员状态", ready: "交付", task: "任务",
  assign: "分派", message: "消息", check: "验收", handoff: "交接" };
const membersNode = document.getElementById("members");
const eventsNode = document.getElementById("events");
const connection = document.getElementById("connection");
const groups = new Map();
let previous = "";

function node(tag, value, className) {
  const result = document.createElement(tag);
  if (value !== undefined) result.textContent = value;
  if (className) result.className = className;
  return result;
}

function eventTime(value, id, className) {
  const result = node(value ? "time" : "span", value || "#" + id, className);
  if (value) result.dateTime = value;
  return result;
}

for (const [state, label] of Object.entries(states)) {
  const group = node("section", undefined, "group " + state);
  const title = node("h2");
  const dot = node("span", undefined, "dot");
  dot.setAttribute("aria-hidden", "true");
  const count = node("span", undefined, "count");
  const cards = node("div");
  title.append(dot, node("span", label), count);
  group.append(title, cards);
  groups.set(state, { count, cards });
  membersNode.append(group);
}

function memberCard(member) {
  const card = node("article", undefined, "card");
  card.append(node("h3", member.name), node("p", member.role || "角色未登记", "role"));
  const details = node("dl");
  const recent = member.message;
  const message = recent ? (recent.text ?? "定向消息") : "暂无消息";
  for (const [label, value] of [["当前任务", member.task || "未登记"],
    ["依赖 / 下一步", member.dependency || "未登记"], ["最近消息", message]]) {
    const field = node("div");
    field.append(node("dt", label), node("dd", value));
    if (label === "最近消息" && recent) {
      field.append(eventTime(recent.time, recent.id, "event-time"));
    }
    details.append(field);
  }
  card.append(details);
  if (member.updateId) {
    const update = node("p", "状态更新 ", "update");
    update.append(eventTime(member.updated, member.updateId));
    card.append(update);
  }
  return card;
}

function eventRow(event) {
  const row = node("li");
  const meta = node("div", undefined, "event-meta");
  const label = Object.hasOwn(kinds, event.kind) ? kinds[event.kind] : event.kind;
  meta.append(node("span", label + " · " + event.sender + " → " + event.to),
    eventTime(event.time, event.id, "event-time"));
  row.append(meta);
  if (event.member) {
    row.append(node("p", event.member + " · " + states[event.state], "event-text"));
  } else if (event.kind !== "member") {
    row.append(node("p", event.text ?? "定向消息", "event-text"));
  }
  return row;
}

function render(data) {
  for (const [state, { count, cards }] of groups) {
    const matching = data.members.filter(member => member.state === state);
    count.textContent = matching.length;
    cards.replaceChildren(...(matching.length ? matching.map(memberCard) : [node("p", "暂无成员", "empty")]));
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
    <div id="members" aria-label="成员状态"></div>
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


class ViewHandler(BaseHTTPRequestHandler):
    server_version = "SwarmView"
    sys_version = ""

    def log_message(self, format_string, *args):
        pass

    def reply(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if (
            self.headers.get_all("Host") != [self.server.host]
            or path not in {"/", "/api"}
            or not secrets.compare_digest(query.encode("latin-1"), self.server.query)
        ):
            self.reply(404, "text/plain; charset=utf-8", b"Not found")
            return
        if path == "/":
            self.reply(200, "text/html; charset=utf-8", HTML)
            return
        try:
            snapshot = read_snapshot(self.server.database)
        except (OSError, ValueError, sqlite3.Error):
            self.reply(503, "application/json", b'{"error":"board unavailable"}')
            return
        self.reply(200, "application/json", json.dumps(snapshot, ensure_ascii=False).encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", required=True, type=Path, metavar="DB")
    parser.add_argument("--port", default=0, type=int)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    try:
        database = args.board.resolve(strict=True)
        read_snapshot(database)
        with ThreadingHTTPServer(("127.0.0.1", args.port), ViewHandler) as server:
            token = secrets.token_urlsafe(24)
            server.database = database
            server.host = f"127.0.0.1:{server.server_port}"
            server.query = f"token={token}".encode("ascii")
            print(f"http://{server.host}/?token={token}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
