#!/usr/bin/env python3
"""Append and read messages on a private, local SQLite board."""

import argparse
from contextlib import closing, contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile
import time


APPLICATION_ID = 0x53574244  # SWBD
LOCK_TIMEOUT_SECONDS = 30


def connect(path, mode):
    return sqlite3.connect(
        f"{path.as_uri()}?mode={mode}", uri=True, timeout=LOCK_TIMEOUT_SECONDS
    )


def init_board():
    created_at_ms = time.time_ns() // 1_000_000
    directory = Path(tempfile.mkdtemp(prefix="swarm-board-")).resolve()
    database = directory / "board.sqlite3"
    try:
        os.close(os.open(database, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        with closing(connect(database, "rw")) as connection:
            with connection:
                connection.execute(
                    """CREATE TABLE events (
                        id INTEGER PRIMARY KEY,
                        sender TEXT NOT NULL,
                        recipient TEXT NOT NULL,
                        kind TEXT NOT NULL,
                        text TEXT NOT NULL
                    )"""
                )
                connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
                connection.execute("CREATE TABLE board_metadata (created_at_ms INTEGER NOT NULL)")
                connection.execute("INSERT INTO board_metadata VALUES (?)", (created_at_ms,))
    except BaseException:
        shutil.rmtree(directory, ignore_errors=True)
        raise
    return database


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


def post(database, sender, recipient, kind, message):
    with open_board(database, "rw") as connection:
        with connection:
            cursor = connection.execute(
                "INSERT INTO events (sender, recipient, kind, text) VALUES (?, ?, ?, ?)",
                (sender, recipient, kind, message),
            )
            event_id = cursor.lastrowid
    return event_id


def read(database, after):
    with open_board(database, "ro") as connection:
        events = connection.execute(
            "SELECT id, sender, recipient, kind, text FROM events WHERE id > ? ORDER BY id",
            (after,),
        )
        for event_id, sender, recipient, kind, message in events:
            print(json.dumps({
                "id": event_id,
                "sender": sender,
                "to": recipient,
                "kind": kind,
                "text": message,
            }))


def after_id(value):
    try:
        event_id = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a nonnegative SQLite integer ID") from None
    if not 0 <= event_id < 2**63:
        raise argparse.ArgumentTypeError("expected a nonnegative SQLite integer ID")
    return event_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="create a board and print its absolute path")

    post_parser = commands.add_parser("post", help="append an event and print its ID")
    post_parser.add_argument("database", type=Path, metavar="DB")
    post_parser.add_argument("--sender", required=True)
    post_parser.add_argument("--to", dest="recipient", required=True)
    post_parser.add_argument("--kind", required=True)
    post_parser.add_argument("--text", required=True)

    member_parser = commands.add_parser("member", help="record a member snapshot and print its ID")
    member_parser.add_argument("database", type=Path, metavar="DB")
    member_parser.add_argument("--name", required=True)
    member_parser.add_argument("--role", required=True)
    member_parser.add_argument("--task", required=True)
    member_parser.add_argument(
        "--state", choices=("active", "waiting", "completed", "blocked", "unknown"), required=True
    )
    member_parser.add_argument("--dependency", default="")

    read_parser = commands.add_parser("read", help="print events in ID order as JSONL")
    read_parser.add_argument("database", type=Path, metavar="DB")
    read_parser.add_argument("--after", type=after_id, default=0, metavar="ID")

    args = parser.parse_args()
    try:
        if args.command == "init":
            print(init_board())
        elif args.command == "post":
            print(post(args.database, args.sender, args.recipient, args.kind, args.text))
        elif args.command == "member":
            snapshot = {
                "name": args.name,
                "role": args.role,
                "task": args.task,
                "state": args.state,
                "updated": datetime.now(timezone.utc).isoformat(),
                "dependency": args.dependency,
            }
            print(post(args.database, args.name, "@all", "member", json.dumps(snapshot)))
        else:
            read(args.database, args.after)
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
