"""Supplement a swarm board with metadata from direct Codex child threads."""

from contextlib import closing
from datetime import datetime, timezone
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
from uuid import UUID

from swarm_board import open_board


TAIL_BYTES = 256 * 1024
TASK_STATES = {"task_started": "active", "task_complete": "complete", "turn_aborted": "unknown"}
TASK_MARKERS = tuple(f'"{kind}"'.encode() for kind in TASK_STATES)


def codex_thread_id(thread_id):
    candidates = (thread_id,) if thread_id is not None else (
        os.environ.get("CODEX_THREAD_ID"), os.environ.get("CODEX_SESSION_ID")
    )
    for candidate in candidates:
        if candidate:
            try:
                return str(UUID(candidate))
            except (TypeError, ValueError, AttributeError):
                continue
    return None


def board_start_ms(database):
    database = Path(database)
    try:
        with open_board(database, "ro") as board:
            table = board.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'board_metadata'"
            ).fetchone()
            if table:
                row = board.execute("SELECT created_at_ms FROM board_metadata").fetchone()
                if row and isinstance(row[0], int) and row[0] > 0:
                    return row[0]
    except (OSError, ValueError, sqlite3.Error):
        return None

    try:
        birth = getattr(database.stat(), "st_birthtime", None)
    except OSError:
        return None
    return int(birth * 1000) if birth else None


def read_children(home, thread_id):
    databases = []
    for path in home.glob("state_*.sqlite"):
        if (version := re.fullmatch(r"state_(\d+)\.sqlite", path.name)) and path.is_file():
            databases.append((int(version[1]), path))
    for _, path in sorted(databases, reverse=True):
        try:
            with closing(sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True, timeout=0.25)) as state:
                state.row_factory = sqlite3.Row
                columns = {row[1] for row in state.execute("PRAGMA table_info(threads)")}
                edges = {row[1] for row in state.execute("PRAGMA table_info(thread_spawn_edges)")}
                if "id" not in columns or not {"parent_thread_id", "child_thread_id"} <= edges:
                    continue

                # Column names come from this fixed allowlist, never from the state DB.
                optional = ("agent_path", "agent_nickname", "agent_role", "model", "reasoning_effort",
                            "rollout_path", "created_at_ms", "created_at", "updated_at_ms", "updated_at")
                fields = [f"child.{name}" if name in columns else f"NULL AS {name}" for name in optional]
                fields.append("edge.status AS edge_status" if "status" in edges else "NULL AS edge_status")
                children = state.execute(
                    f"""SELECT child.id, {', '.join(fields)}
                        FROM thread_spawn_edges AS edge
                        JOIN threads AS parent ON parent.id = edge.parent_thread_id
                        JOIN threads AS child ON child.id = edge.child_thread_id
                        WHERE parent.id = ? AND child.id <> parent.id""",
                    (thread_id,),
                ).fetchall()
            if children:
                return children
        except (OSError, sqlite3.Error):
            continue
    return []


def epoch_ms(row, field):
    milliseconds = row[f"{field}_ms"]
    if isinstance(milliseconds, int) and milliseconds > 0:
        return milliseconds
    seconds = row[field]
    return seconds * 1000 if isinstance(seconds, int) and seconds > 0 else None


def iso_time(milliseconds):
    if milliseconds is not None:
        try:
            return datetime.fromtimestamp(milliseconds / 1000, timezone.utc).isoformat()
        except (OverflowError, OSError, ValueError):
            pass
    return None


@lru_cache(maxsize=128)
def task_state_from_tail(path, size, mtime_ns, inode, since_ms, until_ms=None):
    """Cache bounded tail reads by file identity and modification time."""
    start = max(size - TAIL_BYTES, 0)
    with path.open("rb") as log:
        log.seek(start)
        lines = log.read(size - start).split(b"\n")

    # Only complete records can establish state. A partial final record may be in flight.
    first_complete = 1 if start else 0
    for line in reversed(lines[first_complete:-1]):
        if b'"event_msg"' not in line or not any(marker in line for marker in TASK_MARKERS):
            continue
        try:
            record = json.loads(line)
            if not isinstance(record, dict) or record.get("type") != "event_msg":
                continue
            payload = record.get("payload")
            kind = payload.get("type") if isinstance(payload, dict) else None
            if not isinstance(kind, str) or kind not in TASK_STATES:
                continue
            raw_time = record.get("timestamp")
            if not isinstance(raw_time, str):
                continue
            event_time = datetime.fromisoformat(raw_time.replace("Z", "+00:00"))
            if event_time.tzinfo is None:
                continue
            milliseconds = int(event_time.timestamp() * 1000)
            if milliseconds >= since_ms and (until_ms is None or milliseconds < until_ms):
                return TASK_STATES[kind]
        except (ValueError, OverflowError, OSError, RecursionError):
            continue
    return "unknown"


def child_state(home, child, child_id, since_ms, until_ms=None):
    if since_ms is None or not isinstance(child["rollout_path"], str):
        return "unknown"
    try:
        path = (home / child["rollout_path"]).resolve(strict=True)
        if not path.name.endswith(f"-{child_id}.jsonl"):
            return "unknown"
        if home / "sessions" not in path.parents and home / "archived_sessions" not in path.parents:
            return "unknown"
        info = path.stat()
        if not stat.S_ISREG(info.st_mode):
            return "unknown"
        state = task_state_from_tail(path, info.st_size, info.st_mtime_ns, info.st_ino, since_ms, until_ms)
        if until_ms is None and state == "active" and child["edge_status"] == "closed":
            return "unknown"
        return state
    except (OSError, ValueError, RuntimeError):
        return "unknown"


def member_key(name):
    return name.strip().lstrip("@").casefold() if isinstance(name, str) else ""


def merge_codex_members(database, members, *, thread_id=None, window=None):
    """Return the board's members plus eligible, read-only Codex metadata."""
    root = codex_thread_id(thread_id)
    if root is None:
        return members
    try:
        home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()
        children = read_children(home, root)
    except (OSError, RuntimeError, ValueError):
        return members
    if not children:
        return members

    started, finished = (board_start_ms(database), None) if window is None else window
    merged = list(members)
    registered = {member_key(member.get("name")): index for index, member in enumerate(members)}
    seen = set()
    for child in sorted(children, key=lambda row: epoch_ms(row, "created_at") or 0, reverse=True):
        child_id = codex_thread_id(child["id"])
        if not child_id:
            continue
        nickname = child["agent_nickname"] if isinstance(child["agent_nickname"], str) else ""
        path = child["agent_path"] if isinstance(child["agent_path"], str) else ""
        label = path.rsplit("/", 1)[-1] or nickname or child_id
        aliases = tuple(member_key(name) for name in (label, path, nickname, child_id))
        key = next((alias for alias in aliases if alias and alias in registered), member_key(label))
        if key in seen:
            continue
        index = registered.get(key)
        existing = merged[index] if index is not None else {}
        created = epoch_ms(child, "created_at")
        created_in_scope = started and created and created >= started and (finished is None or created < finished)
        if not created_in_scope and (window is not None or not existing.get("updateId")):
            continue
        seen.add(key)

        updated = epoch_ms(child, "updated_at")
        # These fields reflect the latest Codex state row, not a historical snapshot.
        native = {}
        if finished is None or (updated is not None and started <= updated < finished):
            native = {
                "role": child["agent_role"],
                "model": child["model"],
                "reasoningEffort": child["reasoning_effort"],
                "updated": iso_time(updated),
            }
        supplement = {
            name: value for name, value in native.items()
            if isinstance(value, str) and value and not existing.get(name)
        }
        if not existing.get("updateId"):
            # Markers from an older board or a forked parent history cannot establish current state.
            since = max(started, created) if started and created else None
            supplement["state"] = child_state(home, child, child_id, since, finished)
        if index is None:
            merged.append({"name": label, "source": "codex", **supplement})
        elif supplement:
            merged[index] = {**existing, **supplement, "source": "codex"}
    return merged
