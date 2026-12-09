#!/usr/bin/env python3
"""Manage a private, local SQLite board for a swarm chat."""

import argparse
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import stat
import tempfile
import time

import swarm_items
from swarm_review import build_review, format_findings, project_findings


APPLICATION_ID = 0x53574244  # SWBD
LOCK_TIMEOUT_SECONDS = 30
OUTCOMES = ("completed", "failed", "interrupted")
RUN_COLUMNS = ("run_id", "key", "title", "started_at_ms", "finished_at_ms", "outcome")
EVENT_COLUMNS = ("id", "sender", "recipient", "kind", "text")
EVENT_TIME_COLUMNS = ("created_at_ms", "created_at", "timestamp", "time", "updated", "updated_at")


def now_ms():
    return time.time_ns() // 1_000_000


def connect(path, mode):
    connection = sqlite3.connect(
        f"{path.as_uri()}?mode={mode}", uri=True, timeout=LOCK_TIMEOUT_SECONDS
    )
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def has_runs(connection):
    return connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'runs'"
    ).fetchone() is not None


def event_time_column(connection):
    columns = {row[1] for row in connection.execute("PRAGMA table_info(events)")}
    names = [name for name in EVENT_TIME_COLUMNS if name in columns]
    if len(names) > 1:
        return f"COALESCE({', '.join(names)})"
    return names[0] if names else "NULL"


def require_private(path, expected_type):
    metadata = path.lstat()
    if not expected_type(metadata.st_mode):
        raise ValueError(f"unexpected file type for private board path: {path}")
    if os.name == "posix" and (metadata.st_uid != os.getuid() or metadata.st_mode & 0o077):
        raise ValueError(f"board path must be owned by this user and private: {path}")


def board_path(host, chat):
    if not host or not host.strip() or not chat or not chat.strip():
        raise ValueError("--host and --chat must both be nonempty")
    state = os.environ.get("SWARM_STATE_HOME")
    if state:
        root = Path(state).expanduser()
    else:
        state = os.environ.get("XDG_STATE_HOME")
        root = Path(state).expanduser() if state else Path.home() / ".local" / "state"
        root = root / "portable-swarm"
    identity = json.dumps([host, chat], ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return root.absolute() / sha256(identity).hexdigest() / "board.sqlite3"


def create_base(connection):
    connection.execute(
        """CREATE TABLE events (
            id INTEGER PRIMARY KEY,
            sender TEXT NOT NULL,
            recipient TEXT NOT NULL,
            kind TEXT NOT NULL,
            text TEXT NOT NULL
        )"""
    )
    connection.execute("CREATE TABLE board_metadata (created_at_ms INTEGER NOT NULL)")
    connection.execute("INSERT INTO board_metadata VALUES (?)", (now_ms(),))
    connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")


def upgrade_runs(connection):
    if has_runs(connection):
        return
    connection.execute(
        """CREATE TABLE runs (
            run_id INTEGER PRIMARY KEY,
            key TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            started_at_ms INTEGER NOT NULL,
            finished_at_ms INTEGER,
            outcome TEXT CHECK (outcome IN ('completed', 'failed', 'interrupted')),
            review_json TEXT
        )"""
    )
    connection.execute("ALTER TABLE events ADD COLUMN run_id INTEGER REFERENCES runs(run_id)")
    if "created_at_ms" not in {row[1] for row in connection.execute("PRAGMA table_info(events)")}:
        connection.execute("ALTER TABLE events ADD COLUMN created_at_ms INTEGER")
    connection.execute("CREATE INDEX events_by_run ON events (run_id, id)")
    connection.execute(
        """CREATE TABLE handoff_acknowledgements (
            event_id INTEGER PRIMARY KEY REFERENCES events(id),
            recipient TEXT NOT NULL,
            acknowledged_at_ms INTEGER NOT NULL
        )"""
    )


def upgrade(connection):
    upgrade_runs(connection)
    swarm_items.upgrade(connection)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS message_summaries (
            event_id INTEGER PRIMARY KEY REFERENCES events(id),
            summary TEXT NOT NULL
        )"""
    )


def has_message_summaries(connection):
    return connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'message_summaries'"
    ).fetchone() is not None


@contextmanager
def open_board(database, mode):
    database = database.resolve(strict=True)
    if not database.is_file():
        raise ValueError(f"expected a swarm board database file: {database}")
    with closing(connect(database, mode)) as connection:
        (application_id,) = connection.execute("PRAGMA application_id").fetchone()
        if application_id != APPLICATION_ID:
            raise ValueError(f"database was not initialized as a swarm board: {database}")
        yield connection


@contextmanager
def write_board(database):
    with open_board(database, "rw") as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        upgrade(connection)
        yield connection


def copy_previous_board(connection, previous):
    with open_board(previous, "ro") as source:
        source.execute("BEGIN")
        if has_runs(source):
            tables = {
                "runs": (*RUN_COLUMNS, "review_json"),
                "events": (*EVENT_COLUMNS, "run_id", "created_at_ms"),
                "handoff_acknowledgements": ("event_id", "recipient", "acknowledged_at_ms"),
            }
            if swarm_items.has_items(source):
                tables.update(swarm_items.TABLES)
            if has_message_summaries(source):
                tables["message_summaries"] = ("event_id", "summary")
            for table, columns in tables.items():
                names = ", ".join(columns)
                values = ", ".join("?" for _ in columns)
                connection.executemany(
                    f"INSERT INTO {table} ({names}) VALUES ({values})",
                    source.execute(f"SELECT {names} FROM {table}"),
                )
        else:
            names = ", ".join(EVENT_COLUMNS)
            timestamp = event_time_column(source)
            connection.executemany(
                f"INSERT INTO events ({names}, created_at_ms) VALUES (?, ?, ?, ?, ?, ?)",
                source.execute(f"SELECT {names}, {timestamp} FROM events"),
            )
        if source.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'board_metadata'"
        ).fetchone():
            metadata = source.execute("SELECT created_at_ms FROM board_metadata LIMIT 1").fetchone()
            if metadata:
                connection.execute("UPDATE board_metadata SET created_at_ms = ?", metadata)


def initialize_database(database, legacy_board):
    try:
        os.close(os.open(database, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    except FileExistsError:
        pass
    require_private(database, stat.S_ISREG)
    with closing(connect(database, "rw")) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        (application_id,) = connection.execute("PRAGMA application_id").fetchone()
        if application_id == APPLICATION_ID:
            upgrade(connection)
        elif application_id == 0 and not connection.execute(
            "SELECT 1 FROM sqlite_master LIMIT 1"
        ).fetchone():
            create_base(connection)
            upgrade(connection)
            if legacy_board is not None:
                copy_previous_board(connection, legacy_board)
        else:
            raise ValueError(f"database was not initialized as a swarm board: {database}")


def init_board(host=None, chat=None, legacy_board=None):
    if host is None and chat is None:
        if legacy_board is not None:
            raise ValueError("--legacy-board requires --host and --chat")
        directory = Path(tempfile.mkdtemp(prefix="swarm-board-")).resolve()
        database = directory / "board.sqlite3"
        try:
            initialize_database(database, None)
        except BaseException:
            shutil.rmtree(directory, ignore_errors=True)
            raise
        return database

    database = board_path(host, chat)
    directory = database.parent
    root = directory.parent
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    require_private(root, stat.S_ISDIR)
    if not os.path.lexists(directory):
        staging = Path(tempfile.mkdtemp(prefix=".initializing-", dir=root))
        try:
            initialize_database(staging / database.name, legacy_board)
            try:
                staging.rename(directory)
            except OSError:
                if not os.path.lexists(directory):
                    raise
            else:
                return database
        finally:
            shutil.rmtree(staging, ignore_errors=True)
    require_private(directory, stat.S_ISDIR)
    initialize_database(database, legacy_board)
    return database


def list_runs(connection):
    if not has_runs(connection):
        return []
    columns = ", ".join(RUN_COLUMNS)
    return [
        dict(zip(RUN_COLUMNS, row))
        for row in connection.execute(f"SELECT {columns} FROM runs ORDER BY run_id DESC")
    ]


def resolve_run(connection, run_id=None):
    if has_runs(connection):
        if run_id is None:
            row = connection.execute("SELECT run_id FROM runs ORDER BY run_id DESC LIMIT 1").fetchone()
        else:
            row = connection.execute("SELECT run_id FROM runs WHERE run_id = ?", (run_id,)).fetchone()
        if row:
            return row[0]
    if run_id is not None:
        raise ValueError(f"unknown run: {run_id}")
    return None


def run_details(connection, run_id):
    columns = ", ".join(RUN_COLUMNS)
    row = connection.execute(f"SELECT {columns} FROM runs WHERE run_id = ?", (run_id,)).fetchone()
    return dict(zip(RUN_COLUMNS, row))


def current_run(database, key=None):
    with open_board(database, "ro") as connection:
        connection.execute("BEGIN")
        if not has_runs(connection):
            return None
        columns = ", ".join(RUN_COLUMNS)
        if key is None:
            row = connection.execute(f"SELECT {columns} FROM runs ORDER BY run_id DESC LIMIT 1").fetchone()
        else:
            row = connection.execute(f"SELECT {columns} FROM runs WHERE key = ?", (key,)).fetchone()
        return dict(zip(RUN_COLUMNS, row)) if row else None


def start_run(database, key, title):
    if not key.strip() or not title.strip():
        raise ValueError("--key and --title must both be nonempty")
    with write_board(database) as connection:
        connection.execute(
            """INSERT INTO runs (key, title, started_at_ms) VALUES (?, ?, ?)
               ON CONFLICT(key) DO NOTHING""",
            (key, title, now_ms()),
        )
        (run_id,) = connection.execute("SELECT run_id FROM runs WHERE key = ?", (key,)).fetchone()
        return run_details(connection, run_id)


def target_name(recipient):
    name = recipient.strip()
    if name.startswith("@"):
        name = name[1:]
    if not name or name.startswith("@") or name.casefold() in {"all", "*"}:
        raise ValueError("handoffs require one named recipient")
    return name


def require_open_run(connection, run_id):
    if run_id is not None and run_details(connection, run_id)["finished_at_ms"] is not None:
        raise ValueError(f"run is already finished: {run_id}")


def insert_event(connection, sender, recipient, kind, message, run_id):
    cursor = connection.execute(
        """INSERT INTO events (sender, recipient, kind, text, run_id, created_at_ms)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (sender, recipient, kind, message, run_id, now_ms()),
    )
    return cursor.lastrowid


def post(database, sender, recipient, kind, message, run_id=None, *, summary=None):
    if summary is not None:
        if kind not in {"handoff", "message"}:
            raise ValueError("--summary requires a directed handoff or message")
        if not summary.strip():
            raise ValueError("--summary must be nonempty")
        target_name(recipient)
    if kind == "handoff":
        target_name(recipient)
        recipient = recipient.strip()
    with write_board(database) as connection:
        selected = resolve_run(connection, run_id)
        if kind == "mode":
            selected = None
        require_open_run(connection, selected)
        event_id = insert_event(connection, sender, recipient, kind, message, selected)
        if summary is not None:
            connection.execute("INSERT INTO message_summaries VALUES (?, ?)", (event_id, summary))
        return event_id


def latest_display_name(connection, name):
    rows = connection.execute(
        """SELECT text FROM events WHERE sender = ? AND kind = 'member'
           AND lower(trim(recipient)) IN ('@all', 'all') ORDER BY id DESC""",
        (name,),
    )
    for (text,) in rows:
        try:
            snapshot = json.loads(text)
        except (TypeError, ValueError, RecursionError):
            continue
        if isinstance(snapshot, dict) and snapshot.get("name") == name:
            label = snapshot.get("displayName")
            if isinstance(label, str) and label.strip():
                return label.strip()
    return None


def record_member(database, name, role, task, state, dependency, run_id=None, *, display_name=None):
    if display_name is not None:
        display_name = display_name.strip()
        if not display_name:
            raise ValueError("--display-name must be nonempty")
    with write_board(database) as connection:
        selected = resolve_run(connection, run_id)
        require_open_run(connection, selected)
        label = display_name if display_name is not None else latest_display_name(connection, name)
        snapshot = {
            "name": name,
            "role": role,
            "task": task,
            "state": state,
            "updated": datetime.now(timezone.utc).isoformat(),
            "dependency": dependency,
        }
        if label is not None:
            snapshot["displayName"] = label
        return insert_event(connection, name, "@all", "member", json.dumps(snapshot), selected)


def iter_events(connection, after=0, run_id=None, *, legacy=False):
    """Yield event rows with their timestamps in order."""
    selected = None if legacy else resolve_run(connection, run_id)
    timestamp = event_time_column(connection)
    if not has_runs(connection):
        return connection.execute(
            f"SELECT id, sender, recipient, kind, text, {timestamp} FROM events WHERE id > ? ORDER BY id",
            (after,),
        )
    return connection.execute(
        f"""SELECT id, sender, recipient, kind, text, {timestamp} FROM events
            WHERE id > ? AND (run_id IS ? OR (run_id IS NULL AND kind = 'mode')) ORDER BY id""",
        (after, selected),
    )


def event_record(event_id, sender, recipient, kind, message):
    return {"id": event_id, "sender": sender, "to": recipient, "kind": kind, "text": message}


def read(database, after, run_id=None, *, legacy=False):
    with open_board(database, "ro") as connection:
        connection.execute("BEGIN")
        for event in iter_events(connection, after, run_id, legacy=legacy):
            print(json.dumps(event_record(*event[:5])))


def owner_message_summaries(connection, run_id=None, event_id=None):
    """Read directed-message summaries for a caller that has authorized the board owner."""
    selected = resolve_run(connection, run_id)
    if not has_message_summaries(connection):
        return []
    columns = ("event_id", "run_id", "sender", "to", "kind", "summary")
    rows = connection.execute(
        """SELECT events.id, events.run_id, sender, recipient, kind, summary
           FROM message_summaries JOIN events ON events.id = message_summaries.event_id
           WHERE events.run_id IS ? AND (? IS NULL OR events.id = ?) ORDER BY events.id""",
        (selected, event_id, event_id),
    )
    return [dict(zip(columns, row)) for row in rows]


def public_items(connection, run_id=None):
    return swarm_items.public_items(connection, resolve_run(connection, run_id))


def item_notice_metadata(connection, run_id=None):
    return swarm_items.notice_metadata(connection, resolve_run(connection, run_id))


def mutate_item(database, run_id, action, *, actor=None, item_id=None, version=None,
                title=None, assignee=None, reviewer=None, summary=None, message=None,
                decision_id=None, request_id=None):
    if action not in swarm_items.ACTIONS or run_id is None:
        raise ValueError("item actions require a valid action and explicit run")
    if actor is None and action == "answer":
        actor = "user"
    if actor is None:
        raise ValueError("an actor is required")
    actor = target_name(actor)
    if action in {"create", "reassign"}:
        if assignee is None:
            raise ValueError("an assignee is required")
        assignee = target_name(assignee)
    if action == "create":
        reviewer = target_name(reviewer) if reviewer is not None else actor
    elif item_id is None or version is None:
        raise ValueError("an item ID and expected version are required")
    if action == "answer" and decision_id is None:
        raise ValueError("a decision ID is required")
    with write_board(database) as connection:
        selected = resolve_run(connection, run_id)
        require_open_run(connection, selected)
        return swarm_items.mutate(
            connection, selected, action, actor, now_ms(), item_id=item_id, version=version,
            title=title, assignee=assignee, reviewer=reviewer, summary=summary, message=message,
            decision_id=decision_id, request_id=request_id,
        )


def iter_pending(connection, run_id=None, recipient=None):
    selected = resolve_run(connection, run_id)
    recipient = target_name(recipient) if recipient is not None else None
    notices = swarm_items.notice_metadata(connection, selected)
    closed = selected is not None and run_details(connection, selected)["finished_at_ms"] is not None
    if has_runs(connection):
        rows = connection.execute(
            """SELECT id, sender, events.recipient, kind, text FROM events
               LEFT JOIN handoff_acknowledgements ON event_id = id
               WHERE kind = 'handoff' AND run_id IS ? AND event_id IS NULL ORDER BY id""",
            (selected,),
        )
    else:
        rows = connection.execute(
            """SELECT id, sender, recipient, kind, text FROM events
               WHERE kind = 'handoff' ORDER BY id"""
        )
    for row in rows:
        try:
            name = target_name(row[2])
        except ValueError:
            continue
        if recipient is not None and recipient != name:
            continue
        notice = notices.get(row[0])
        if notice is None:
            yield event_record(*row)
        elif not notice["canceled"] and not closed:
            yield {**event_record(*row), **notice}


def acknowledge(database, event_id, recipient, run_id=None):
    name = target_name(recipient)
    with write_board(database) as connection:
        selected = resolve_run(connection, run_id)
        row = connection.execute(
            "SELECT recipient FROM events WHERE id = ? AND run_id IS ? AND kind = 'handoff'",
            (event_id, selected),
        ).fetchone()
        if not row:
            raise ValueError(f"unknown handoff in this run: {event_id}")
        if name != target_name(row[0]):
            raise ValueError(f"handoff is addressed to a different recipient: {event_id}")
        existing = connection.execute(
            "SELECT 1 FROM handoff_acknowledgements WHERE event_id = ?", (event_id,)
        ).fetchone()
        if not existing:
            require_open_run(connection, selected)
            notice = swarm_items.get_notice(connection, event_id)
            if notice is None:
                swarm_items.acknowledge_event(connection, event_id, name, now_ms())
            else:
                swarm_items.acknowledge_notice(connection, selected, notice, name, now_ms())
        return {"event_id": event_id, "claimed": existing is None}


def record_delivery(database, run_id, event_id, recipient, status, attempt=None):
    if run_id is None or status not in {"begin", "sent", "failed"}:
        raise ValueError("delivery requires an explicit run and a valid status")
    if (status == "begin") == (attempt is not None):
        raise ValueError("--attempt is required for sent or failed and omitted for begin")
    name = target_name(recipient)
    with write_board(database) as connection:
        selected = resolve_run(connection, run_id)
        require_open_run(connection, selected)
        return swarm_items.delivery(connection, selected, event_id, name, status, attempt, now_ms())


def handoff_acknowledgements(connection, run_id=None):
    selected = resolve_run(connection, run_id)
    if not has_runs(connection):
        return {}
    return dict(connection.execute(
        """SELECT event_id, acknowledged_at_ms FROM handoff_acknowledgements
           JOIN events ON id = event_id WHERE run_id IS ?""",
        (selected,),
    ))


def stored_review(connection, run_id=None):
    selected = resolve_run(connection, run_id)
    if selected is None:
        return None
    (saved,) = connection.execute("SELECT review_json FROM runs WHERE run_id = ?", (selected,)).fetchone()
    return json.loads(saved) if saved is not None else None


def stored_findings(connection, run_id=None, *, rows=None):
    review = stored_review(connection, run_id)
    if review is None:
        return []
    if rows is None:
        rows = iter_events(connection, run_id=review["run_id"])
    return project_findings(review, (event_record(*row[:5]) for row in rows))


def build_run_review(connection, details, timestamp):
    notices = swarm_items.notice_metadata(connection, details["run_id"])
    rows = connection.execute(
        """SELECT id, sender, events.recipient, kind, text, created_at_ms,
                  acknowledged_at_ms, handoff_acknowledgements.recipient
           FROM events LEFT JOIN handoff_acknowledgements ON event_id = id
           WHERE run_id = ? ORDER BY id""",
        (details["run_id"],),
    )
    events = [
        {
            **event_record(*row[:5]),
            "created_at_ms": row[5],
            "acknowledged_at_ms": row[6],
            "acknowledged_by": row[7],
        }
        for row in rows if not notices.get(row[0], {}).get("canceled")
    ]
    return build_review(round_row=details, events=events, now=timestamp)


def finish_run(database, run_id=None, outcome="completed", *, require_ack=False):
    with write_board(database) as connection:
        selected = resolve_run(connection, run_id)
        if selected is None:
            raise ValueError("no swarm run has been started")
        saved = stored_review(connection, selected)
        if saved is not None:
            return saved
        if outcome == "completed":
            blockers = swarm_items.completion_blockers(connection, selected)
            if blockers:
                raise ValueError(f"run {selected} cannot be completed ({'; '.join(blockers)})")
        if require_ack and outcome == "completed":
            pending = [f"#{event['id']} ({event['to']})" for event in iter_pending(connection, selected)]
            if pending:
                raise ValueError(f"run {selected} has unacknowledged handoffs: {', '.join(pending)}")
        details = run_details(connection, selected)
        timestamp = max(now_ms(), details["started_at_ms"])
        details.update(finished_at_ms=timestamp, outcome=outcome)
        review = build_run_review(connection, details, timestamp)
        connection.execute(
            "UPDATE runs SET finished_at_ms = ?, outcome = ?, review_json = ? WHERE run_id = ?",
            (timestamp, outcome, json.dumps(review), selected),
        )
        return review


def review_run(database, run_id=None):
    with open_board(database, "ro") as connection:
        connection.execute("BEGIN")
        selected = resolve_run(connection, run_id)
        if selected is None:
            raise ValueError("no swarm run has been started")
        saved = stored_review(connection, selected)
        if saved is not None:
            return saved
        return build_run_review(connection, run_details(connection, selected), now_ms())


def print_findings(database, run_id):
    with open_board(database, "ro") as connection:
        connection.execute("BEGIN")
        findings = stored_findings(connection, run_id)
    if findings:
        print(format_findings(findings))


def after_id(value):
    try:
        event_id = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a nonnegative SQLite integer ID") from None
    if not 0 <= event_id < 2**63:
        raise argparse.ArgumentTypeError("expected a nonnegative SQLite integer ID")
    return event_id


def positive_id(value):
    number = after_id(value)
    if number == 0:
        raise argparse.ArgumentTypeError("expected a positive SQLite integer ID")
    return number


def add_item_commands(commands):
    item_parser = commands.add_parser("item", help="record a versioned work-item action")
    actions = item_parser.add_subparsers(dest="action", required=True)
    descriptions = {
        "create": "open an item with an assignee and reviewer",
        "reassign": "assign the item to a different member",
        "claim": "claim the current assignment",
        "deliver": "deliver work to the reviewer",
        "return": "return delivered work for changes",
        "accept": "accept delivered work",
        "ask": "request an explicit user decision",
        "answer": "record a user decision and notify the requester",
    }
    for action in swarm_items.ACTIONS:
        action_parser = actions.add_parser(action, help=descriptions[action])
        action_parser.add_argument("database", type=Path, metavar="DB")
        action_parser.add_argument("--run", required=True, type=positive_id, metavar="ID")
        action_parser.add_argument("--actor", required=action != "answer", help="board member name")
        action_parser.add_argument("--summary", required=action in {"ask", "answer"}, help="public text")
        action_parser.add_argument("--message", help="targeted private message body")
        action_parser.add_argument("--request-id", help="reuse with identical parameters to retry safely")
        if action == "create":
            action_parser.add_argument("--title", required=True)
            action_parser.add_argument("--reviewer", help="reviewer name, defaults to the creator")
        else:
            action_parser.add_argument("--item", dest="item_id", required=True, type=positive_id, metavar="ID")
            action_parser.add_argument("--version", required=True, type=positive_id, help="expected item version")
        if action in {"create", "reassign"}:
            action_parser.add_argument("--assignee", required=True)
        if action == "answer":
            action_parser.add_argument("--decision", dest="decision_id", required=True, type=positive_id, metavar="ID")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    def board_command(name, help_text, *, with_run=True):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("database", type=Path, metavar="DB")
        if with_run:
            command.add_argument("--run", type=positive_id, metavar="ID")
        return command

    init_parser = commands.add_parser("init", help="create or find a private board")
    init_parser.add_argument("--host")
    init_parser.add_argument("--chat")
    init_parser.add_argument("--legacy-board", type=Path, metavar="DB")

    path_parser = commands.add_parser("path", help="print the chat board path without creating it")
    path_parser.add_argument("--host", required=True)
    path_parser.add_argument("--chat", required=True)

    start_parser = board_command("start", "start a run or return the run for a key", with_run=False)
    start_parser.add_argument("--key", required=True)
    start_parser.add_argument("--title", required=True)
    current_parser = board_command("current", "print the latest run or look up a run key", with_run=False)
    current_parser.add_argument("--key")
    finish_parser = board_command("finish", "finish a run and save its review")
    finish_parser.add_argument("--outcome", choices=OUTCOMES, default="completed")
    finish_parser.add_argument(
        "--require-ack", action="store_true", help="require handoff acknowledgements for a completed run"
    )
    review_parser = board_command("review", "print a run review as JSON")
    for command in (finish_parser, review_parser):
        command.add_argument(
            "--findings-only", action="store_true", help="print actionable findings from a finished run"
        )

    post_parser = board_command("post", "append an event and print its ID")
    post_parser.add_argument("--sender", required=True)
    post_parser.add_argument("--to", dest="recipient", required=True)
    post_parser.add_argument("--kind", required=True)
    post_parser.add_argument("--text", required=True)
    post_parser.add_argument("--summary", help="owner-only summary for a directed handoff or message")

    member_parser = board_command("member", "record a member snapshot and print its ID")
    member_parser.add_argument("--name", required=True)
    member_parser.add_argument("--display-name", help="label on the progress page; omit to keep the previous label")
    member_parser.add_argument("--role", required=True)
    member_parser.add_argument("--task", required=True)
    member_parser.add_argument(
        "--state", choices=("active", "waiting", "completed", "blocked", "unknown"), required=True
    )
    member_parser.add_argument("--dependency", default="")

    read_parser = board_command("read", "print events in ID order as JSONL", with_run=False)
    scope = read_parser.add_mutually_exclusive_group()
    scope.add_argument("--run", type=positive_id, metavar="ID")
    scope.add_argument("--legacy", action="store_true", help="read unscoped events and chat mode")
    read_parser.add_argument("--after", type=after_id, default=0, metavar="ID")

    pending_parser = board_command("pending", "print outstanding handoffs as JSONL")
    pending_parser.add_argument("--recipient")
    ack_parser = board_command("ack", "acknowledge a handoff and print its ID")
    ack_parser.add_argument("--event", required=True, type=positive_id, metavar="ID")
    ack_parser.add_argument("--recipient", required=True)
    ack_parser.add_argument("--json", action="store_true", help="report whether this call acknowledged it first")
    summaries_parser = board_command("message-summaries", "list owner-only directed-message summaries as JSON")
    summaries_parser.add_argument("--event", type=positive_id, metavar="ID")

    add_item_commands(commands)
    board_command("items", "list public items and their timelines as JSON")
    decisions_parser = board_command("decisions", "list a run's public decisions as JSON")
    decisions_parser.add_argument("--decision", type=positive_id, metavar="ID")
    delivery_parser = board_command("delivery", "reserve or acknowledge host delivery of an item notification")
    delivery_parser.add_argument("--event", required=True, type=positive_id, metavar="ID")
    delivery_parser.add_argument("--recipient", required=True)
    delivery_parser.add_argument("--status", required=True, choices=("begin", "sent", "failed"))
    delivery_parser.add_argument("--attempt", type=positive_id, metavar="N")

    args = parser.parse_args()
    try:
        if args.command == "init":
            print(init_board(args.host, args.chat, args.legacy_board))
        elif args.command == "path":
            print(board_path(args.host, args.chat))
        elif args.command == "start":
            print(json.dumps(start_run(args.database, args.key, args.title)))
        elif args.command == "current":
            print(json.dumps(current_run(args.database, args.key)))
        elif args.command == "finish":
            review = finish_run(args.database, args.run, args.outcome, require_ack=args.require_ack)
            if args.findings_only:
                print_findings(args.database, review["run_id"])
            else:
                print(json.dumps(review))
        elif args.command == "review":
            if args.findings_only:
                print_findings(args.database, args.run)
            else:
                print(json.dumps(review_run(args.database, args.run)))
        elif args.command == "post":
            print(post(args.database, args.sender, args.recipient, args.kind, args.text, args.run, summary=args.summary))
        elif args.command == "member":
            print(record_member(
                args.database, args.name, args.role, args.task, args.state, args.dependency, args.run,
                display_name=args.display_name,
            ))
        elif args.command == "read":
            read(args.database, args.after, args.run, legacy=args.legacy)
        elif args.command == "pending":
            with open_board(args.database, "ro") as connection:
                connection.execute("BEGIN")
                for event in iter_pending(connection, args.run, args.recipient):
                    print(json.dumps(event))
        elif args.command == "ack":
            result = acknowledge(args.database, args.event, args.recipient, args.run)
            print(json.dumps(result) if args.json else result["event_id"])
        elif args.command == "message-summaries":
            with open_board(args.database, "ro") as connection:
                connection.execute("BEGIN")
                print(json.dumps(owner_message_summaries(connection, args.run, args.event)))
        elif args.command == "item":
            options = vars(args).copy()
            for name in ("command", "database", "run", "action"):
                del options[name]
            print(json.dumps(mutate_item(args.database, args.run, args.action, **options)))
        elif args.command in {"items", "decisions"}:
            with open_board(args.database, "ro") as connection:
                connection.execute("BEGIN")
                selected = resolve_run(connection, args.run)
                if args.command == "items":
                    result = swarm_items.public_items(connection, selected)
                else:
                    result = swarm_items.public_decisions(connection, selected, args.decision)
                print(json.dumps(result))
        elif args.command == "delivery":
            print(json.dumps(record_delivery(
                args.database, args.run, args.event, args.recipient, args.status, args.attempt,
            )))
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
