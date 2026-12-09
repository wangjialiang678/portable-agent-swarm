#!/usr/bin/env python3
"""Expose the current WorkBuddy chat to the portable swarm project rules."""

import json
from pathlib import Path
import re
import subprocess
import sys


BOARD = Path(__file__).resolve().parents[1] / 'skills/portable-swarm/scripts/swarm_board.py'
IDENTIFIER = re.compile(r'[A-Za-z0-9_.:-]{1,256}')
ITEM_PROMPT = re.compile(
    r'^(?:蜂窝(?:答复|转派)\s+R[1-9]\d*/[DI][1-9]\d*\s+'
    r'|/swarm\s+(?:(?:answer|reassign)\s+R[1-9]\d*/[DI][1-9]\d*\s+|retry\s+R[1-9]\d*\b))',
)


def identifier(value):
    return value if isinstance(value, str) and IDENTIFIER.fullmatch(value) else None


def board_command(*arguments):
    return subprocess.run(
        [sys.executable, str(BOARD), *map(str, arguments)],
        check=True, capture_output=True, text=True, timeout=5,
    ).stdout


def board_mode(board):
    mode = 'off'
    for line in board_command('read', board).splitlines():
        event = json.loads(line)
        if event['sender'] == 'coordinator' and event['kind'] == 'mode':
            if event['text'] in ('swarm=on', 'swarm=off'):
                mode = event['text'].split('=')[1]
    return mode


def handle(payload):
    event = payload.get('hook_event_name')
    chat = identifier(payload.get('session_id'))
    if not chat or event not in ('SessionStart', 'UserPromptSubmit', 'Stop'):
        return 0
    generation = identifier(payload.get('generation_id'))
    task_key = f'workbuddy:{generation}' if generation else None
    if event == 'Stop' and (payload.get('stop_hook_active') or not task_key):
        return 0

    board = Path(board_command('path', '--host', 'workbuddy', '--chat', chat).strip())
    exists = board.is_file()
    mode = board_mode(board) if exists else 'off'
    if event == 'Stop':
        if mode != 'on':
            return 0
        current = json.loads(board_command('current', board, '--key', task_key))
        if not current or current['finished_at_ms'] is not None:
            return 0
        run_id = current['run_id']
        pending = board_command('pending', board, '--run', run_id).strip()
        handoff = ('有待领取交接。先读取 pending，用宿主工具补发或领取协调者的事件，'
                   '按事件编号去重。无法送达时保留待办并说明。' if pending else '')
        print(
            f'蜂窝板 {board} 的轮次 {run_id} 仍开放。{handoff}'
            '核对交付及实际结果。用 finish --findings-only 收尾，'
            '正常完成时加 --outcome completed --require-ack，'
            '失败或明确中止时用 failed 或 interrupted。'
            '仍待用户决定或宿主依赖时保留该轮并告知状态。',
            file=sys.stderr,
        )
        return 2

    context = f'WorkBuddy 根聊天 session_id={chat}；蜂窝板 {board}；swarm={mode}。'
    prompt = payload.get('prompt')
    is_item_prompt = event == 'UserPromptSubmit' and isinstance(prompt, str) and ITEM_PROMPT.match(prompt.strip())
    if is_item_prompt:
        context += (' 用户提交了事项操作。核对本根聊天的板、指定轮次和编号，'
                    '沿用现有事项，按项目规则调用原生 Agent 投递。')
    elif task_key:
        context += f' 真正的新任务可使用本轮键 {task_key}。'
    if exists and mode == 'on':
        current = json.loads(board_command('current', board))
        if current and current['finished_at_ms'] is None:
            run_id = current['run_id']
            context += f' 开放轮次 {run_id}。恢复该任务时沿用轮次并先核对待领取交接。'
            if event == 'UserPromptSubmit' and not is_item_prompt:
                notices = map(json.loads, board_command('pending', board, '--run', run_id).splitlines())
                if any(notice.get('notification') and notice.get('delivery_status') != 'sent' for notice in notices):
                    context += ' 当前轮有待核对的事项投递，请按事件号查看 pending 和宿主回执。'
    print(json.dumps({
        'hookSpecificOutput': {'hookEventName': event, 'additionalContext': context},
    }, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    try:
        payload = json.load(sys.stdin)
        sys.exit(handle(payload) if isinstance(payload, dict) else 0)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        print(json.dumps({'systemMessage': '蜂窝状态钩子暂时不可用，请按项目规则核对本聊天的板。'}, ensure_ascii=False))
