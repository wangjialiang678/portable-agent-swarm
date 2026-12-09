#!/usr/bin/env python3
"""Warn once when a bound Codex turn stops with a swarm run still open."""

import argparse
from contextlib import closing, contextmanager
import json
from pathlib import Path
import re
import shlex
import sqlite3
import stat
import sys


SCRIPT = Path(__file__).resolve()
sys.path.insert(0, str(SCRIPT.parents[2] / "skills" / "portable-swarm" / "scripts"))

from swarm_board import APPLICATION_ID, board_path, positive_id, require_private
from swarm_codex import codex_thread_id


ENABLED = """(SELECT text FROM events
              WHERE run_id IS NULL AND kind = 'mode' ORDER BY id DESC LIMIT 1) = 'swarm=on'"""
INPUT_LIMIT = 1024 * 1024
ITEM_PROMPT = re.compile(r"^蜂窝(?:答复|转派)\s+R[1-9]\d*/[DI][1-9]\d*\s+")


@contextmanager
def private_board(session_id):
    database = board_path("codex", session_id)
    for directory in (database.parent.parent, database.parent):
        require_private(directory, stat.S_ISDIR)
    require_private(database, stat.S_ISREG)
    with closing(sqlite3.connect(f"{database.as_uri()}?mode=rw", uri=True, timeout=0.15)) as connection:
        if connection.execute("PRAGMA application_id").fetchone() != (APPLICATION_ID,):
            raise ValueError("not a swarm board")
        yield connection


def valid_turn(turn_id):
    return isinstance(turn_id, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", turn_id) is not None


def arm(session_id, turn_id, run_id):
    with private_board(session_id) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        opened = connection.execute(
            f"SELECT 1 FROM runs WHERE run_id = ? AND finished_at_ms IS NULL AND {ENABLED}",
            (run_id,),
        ).fetchone()
        if not opened:
            raise ValueError("swarm mode is off, or this run is missing or closed")
        connection.execute(
            """CREATE TABLE IF NOT EXISTS codex_stop_review (
                turn_id TEXT PRIMARY KEY,
                run_id INTEGER NOT NULL REFERENCES runs(run_id),
                reminded INTEGER NOT NULL DEFAULT 0
            )"""
        )
        connection.execute(
            "INSERT INTO codex_stop_review (turn_id, run_id) VALUES (?, ?) ON CONFLICT DO NOTHING",
            (turn_id, run_id),
        )
        binding = connection.execute(
            "SELECT run_id FROM codex_stop_review WHERE turn_id = ?", (turn_id,)
        ).fetchone()
        if binding != (run_id,):
            raise ValueError("this Codex turn is already bound to a different swarm run")


def hook_output(payload):
    if not isinstance(payload, dict):
        return None
    event = payload.get("hook_event_name")
    turn_id = payload.get("turn_id")
    raw_session_id = payload.get("session_id")
    if not isinstance(raw_session_id, str) or not valid_turn(turn_id) or event not in ("UserPromptSubmit", "Stop"):
        return None
    session_id = codex_thread_id(raw_session_id)
    if session_id is None:
        return None

    with private_board(session_id) as connection:
        if event == "UserPromptSubmit":
            if connection.execute(f"SELECT {ENABLED}").fetchone() != (1,):
                return None
            command = (
                f"{shlex.quote(sys.executable)} {shlex.quote(str(SCRIPT))}"
                f" arm --run <run-id> --turn {turn_id}"
            )
            context = (
                "如果这个 Codex 回合开始或恢复了便携蜂群任务，取得对应 run ID 后，执行以下命令绑定收尾提醒。"
                "将 <run-id> 替换为实际 ID："
                f"{command}。正常收尾仍由协调者调用 finish。"
            )
            prompt = payload.get("prompt")
            if isinstance(prompt, str) and ITEM_PROMPT.match(prompt.strip()):
                context += (
                    "用户提交了事项操作。核对本根聊天的板、指定轮次和编号，"
                    "沿用现有事项。从 portable-swarm 读取操作契约，并用本聊天的原生成员工具投递。"
                )
            return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}

        unreminded = f"""turn_id = ? AND reminded = 0 AND {ENABLED}
                         AND run_id IN (SELECT run_id FROM runs WHERE finished_at_ms IS NULL)"""
        binding = connection.execute(
            f"SELECT run_id FROM codex_stop_review WHERE {unreminded}", (turn_id,)
        ).fetchone()
        if binding is None:
            return None
        with connection:
            claimed = connection.execute(
                f"UPDATE codex_stop_review SET reminded = 1 WHERE {unreminded}",
                (turn_id,),
            )
            if not claimed.rowcount:
                return None
        (run_id,) = binding
        return {"systemMessage": f"蜂群轮次 {run_id} 尚未收尾。请恢复任务，或核对交付后按实际结果结束本轮。"}


def main():
    if len(sys.argv) == 1:
        try:
            raw = sys.stdin.buffer.read(INPUT_LIMIT + 1)
            if len(raw) <= INPUT_LIMIT and (output := hook_output(json.loads(raw))):
                print(json.dumps(output, ensure_ascii=False))
        except (OSError, sqlite3.Error, ValueError, RecursionError):
            pass
        return

    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True).add_parser("arm")
    command.add_argument("--run", type=positive_id, required=True)
    command.add_argument("--turn", required=True)
    args = parser.parse_args()
    session_id = codex_thread_id(None)
    if not session_id or not valid_turn(args.turn):
        parser.error("arm requires a Codex thread ID and the current turn ID from UserPromptSubmit")
    try:
        arm(session_id, args.turn, args.run)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
