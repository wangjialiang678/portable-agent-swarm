"""Regression coverage for versioned item handoffs, user decisions, and DSH routing."""

import concurrent.futures
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
BOARD_CLI = SCRIPTS / "swarm_board.py"
DSH_ADAPTER = ROOT / "adapters" / "dsh" / "index.mjs"
WORKER_ID = "worker-session-0001"
PRIVATE_SENTINELS = ("PRIVATE_ITEM_CREATE", "PRIVATE_REVIEW", "PRIVATE_REVISION")
ROOT_THREAD = "00000000-0000-4000-8000-000000000001"
sys.path.insert(0, str(SCRIPTS))

import swarm_view  # noqa: E402


class WorkItemWorkflowHelpers:
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-items-")
        self.addCleanup(self.temporary.cleanup)
        self.state_home = Path(self.temporary.name) / "state"
        self.state_home.mkdir(mode=0o700)
        self.environment = dict(os.environ, SWARM_STATE_HOME=str(self.state_home))

    def run_cli(self, *args, check=True, timeout=45):
        result = subprocess.run(
            [sys.executable, str(BOARD_CLI), *map(str, args)],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if check and result.returncode:
            self.fail(f"board CLI exited {result.returncode}: {result.stderr.strip()}")
        return result

    def new_board(self, host="codex", chat="item-flow"):
        result = self.run_cli("init", "--host", host, "--chat", chat)
        return Path(result.stdout.strip())

    def start(self, database, key):
        return json.loads(self.run_cli(
            "start", database, "--key", key, "--title", key,
        ).stdout)

    def mutate(self, database, run_id, action, *, actor=None, item_id=None, version=None,
               title=None, assignee=None, reviewer=None, summary=None, message=None,
               decision_id=None, request_id=None, check=True):
        args = ["item", action, database, "--run", run_id]
        values = (
            ("--actor", actor), ("--item", item_id), ("--version", version),
            ("--title", title), ("--assignee", assignee), ("--reviewer", reviewer),
            ("--summary", summary), ("--message", message),
            ("--decision", decision_id), ("--request-id", request_id),
        )
        for flag, value in values:
            if value is not None:
                args.extend((flag, value))
        result = self.run_cli(*args, check=check)
        return json.loads(result.stdout) if result.returncode == 0 else result

    def create_item(self, database, run_id, *, title="Draft API", assignee="alice",
                    reviewer="reviewer", actor="coordinator", summary="Public item summary",
                    message=None, request_id=None, check=True):
        return self.mutate(
            database, run_id, "create", actor=actor, title=title, assignee=assignee,
            reviewer=reviewer, summary=summary, message=message, request_id=request_id,
            check=check,
        )

    def items(self, database, run_id):
        return json.loads(self.run_cli("items", database, "--run", run_id).stdout)

    def decisions(self, database, run_id, decision_id=None):
        args = ["decisions", database, "--run", run_id]
        if decision_id is not None:
            args.extend(("--decision", decision_id))
        return json.loads(self.run_cli(*args).stdout)

    def pending(self, database, run_id, recipient=None):
        args = ["pending", database, "--run", run_id]
        if recipient:
            args.extend(("--recipient", recipient))
        rows = self.run_cli(*args).stdout.splitlines()
        return [json.loads(row) for row in rows]

    def ack(self, database, run_id, event_id, recipient, *, check=True):
        return self.run_cli(
            "ack", database, "--run", run_id, "--event", event_id,
            "--recipient", recipient, "--json", check=check,
        )

    def finish(self, database, run_id, *, outcome="completed", require_ack=False, check=True):
        args = ["finish", database, "--run", run_id, "--outcome", outcome]
        if require_ack:
            args.append("--require-ack")
        result = self.run_cli(*args, check=check)
        return json.loads(result.stdout) if result.returncode == 0 else result

    def delivery(self, database, run_id, event_id, recipient, status, attempt=None, *, check=True):
        args = ["delivery", database, "--run", run_id, "--event", event_id,
                "--recipient", recipient, "--status", status]
        if attempt is not None:
            args.extend(("--attempt", attempt))
        result = self.run_cli(*args, check=check)
        return json.loads(result.stdout) if result.returncode == 0 else result

class WorkItemWorkflowTest(WorkItemWorkflowHelpers, unittest.TestCase):

    def test_item_can_return_be_reassigned_and_accepted_by_a_separate_reviewer(self):
        database = self.new_board()
        run = self.start(database, "review-and-resubmit")
        run_id = run["run_id"]
        created = self.create_item(
            database, run_id, message=PRIVATE_SENTINELS[0],
        )
        item_id = created["item"]["id"]
        self.assertEqual(created["item"]["state"], "assigned")
        self.assertEqual(created["item"]["reviewer"], "reviewer")
        self.assertEqual(created["item"]["decision"], None)
        self.assertEqual(self.pending(database, run_id)[0]["notification"], "assignment")

        claimed = self.mutate(
            database, run_id, "claim", actor="alice", item_id=item_id,
            version=created["item"]["version"],
        )
        first_delivery = self.mutate(
            database, run_id, "deliver", actor="alice", item_id=item_id,
            version=claimed["item"]["version"], summary="第一版已交付",
            message=PRIVATE_SENTINELS[1],
        )
        self.assertEqual(self.pending(database, run_id)[0]["notification"], "review")
        first_return = self.mutate(
            database, run_id, "return", actor="reviewer", item_id=item_id,
            version=first_delivery["item"]["version"], summary="请补充边界说明",
            message=PRIVATE_SENTINELS[2],
        )
        self.assertEqual(self.pending(database, run_id)[0]["notification"], "revision")

        second_delivery = self.mutate(
            database, run_id, "deliver", actor="alice", item_id=item_id,
            version=first_return["item"]["version"], summary="已补充边界说明",
        )
        second_return = self.mutate(
            database, run_id, "return", actor="reviewer", item_id=item_id,
            version=second_delivery["item"]["version"], summary="再核对一处命名",
        )
        reassigned = self.mutate(
            database, run_id, "reassign", actor="coordinator", item_id=item_id,
            version=second_return["item"]["version"], assignee="bob", summary="转给第二位执行者",
        )
        pending_after_transfer = self.pending(database, run_id)
        self.assertEqual(len(pending_after_transfer), 1)
        self.assertEqual(pending_after_transfer[0]["notification"], "assignment")
        self.assertEqual(pending_after_transfer[0]["to"], "@bob")
        self.assertEqual(reassigned["item"]["assignee"], "bob")

        bob_claim = self.mutate(
            database, run_id, "claim", actor="bob", item_id=item_id,
            version=reassigned["item"]["version"],
        )
        bob_delivery = self.mutate(
            database, run_id, "deliver", actor="bob", item_id=item_id,
            version=bob_claim["item"]["version"], summary="第二位执行者完成",
        )
        accepted = self.mutate(
            database, run_id, "accept", actor="reviewer", item_id=item_id,
            version=bob_delivery["item"]["version"], summary="独立验收通过",
        )
        self.assertEqual(accepted["item"]["state"], "accepted")
        self.assertEqual(accepted["item"]["accepted_by"], "reviewer")
        self.assertEqual(self.pending(database, run_id), [])

        history = accepted["item"]["timeline"]
        self.assertEqual(
            [entry["action"] for entry in history],
            ["create", "claim", "deliver", "return", "deliver", "return",
             "reassign", "claim", "deliver", "accept"],
        )
        self.assertEqual([entry["version"] for entry in history], list(range(1, 11)))
        self.assertEqual(history[6]["assignee"], "bob")

        snapshot = swarm_view.read_snapshot(database, run_id=run_id)
        serialized = json.dumps(snapshot, ensure_ascii=False)
        self.assertIn("Public item summary", serialized)
        for sentinel in PRIVATE_SENTINELS:
            self.assertNotIn(sentinel, serialized)
        canceled_notice = next(
            event for event in snapshot["events"] if event["id"] == second_return["notification_id"]
        )
        self.assertTrue(canceled_notice["itemNotice"]["canceled"])

        closed = self.finish(database, run_id, require_ack=True)
        self.assertEqual(closed["outcome"], "completed")
        next_run = self.start(database, "next-item-round")
        self.assertEqual(self.items(database, run_id), [accepted["item"]])
        self.assertEqual(self.items(database, next_run["run_id"]), [])

    def test_request_retries_are_concurrent_and_scoped_to_each_round(self):
        database = self.new_board("codex", "request-replay")
        run = self.start(database, "same-request-key")
        run_id = run["run_id"]
        workers = 8
        barrier = threading.Barrier(workers)

        def create_same_request(_index):
            barrier.wait(timeout=15)
            return self.create_item(
                database, run_id, title="Stable request", assignee="alice",
                reviewer="reviewer", summary="Same payload", message="private retry body",
                request_id="create-request-1", check=False,
            )

        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(create_same_request, range(workers)))
        failures = [
            f"exit {result.returncode}: {result.stderr.strip()}"
            for result in results
            if not isinstance(result, dict)
        ]
        self.assertEqual(failures, [])
        payloads = [result for result in results if isinstance(result, dict)]
        self.assertEqual(len({result["item"]["id"] for result in payloads}), 1)
        self.assertEqual(len({result["event_id"] for result in payloads}), 1)
        self.assertEqual(len({result["notification_id"] for result in payloads}), 1)
        self.assertEqual(sum(not result["replayed"] for result in payloads), 1)
        self.assertEqual(sum(result["replayed"] for result in payloads), workers - 1)
        self.assertEqual(len(self.items(database, run_id)), 1)
        self.assertEqual(len(self.pending(database, run_id)), 1)

        changed_payload = self.create_item(
            database, run_id, title="Different title", assignee="alice",
            reviewer="reviewer", summary="Same payload", request_id="create-request-1",
            check=False,
        )
        self.assertEqual(changed_payload.returncode, 1)
        self.assertIn("request-id", changed_payload.stderr)

        other_run = self.start(database, "different-round")
        self.assertEqual(self.items(database, other_run["run_id"]), [])
        second_item = self.create_item(
            database, other_run["run_id"], title="Other round item", assignee="bob",
            reviewer="reviewer", request_id="create-request-1",
        )
        self.assertNotEqual(second_item["item"]["id"], payloads[0]["item"]["id"])
        self.assertEqual(len(self.items(database, other_run["run_id"])), 1)
        self.assertEqual(len(self.items(database, run_id)), 1)

        cross_round = self.mutate(
            database, other_run["run_id"], "claim", actor="alice",
            item_id=payloads[0]["item"]["id"], version=1, check=False,
        )
        self.assertEqual(cross_round.returncode, 1)
        self.assertIn("unknown item in this run", cross_round.stderr)
        stale = self.mutate(
            database, run_id, "reassign", actor="coordinator",
            item_id=payloads[0]["item"]["id"], version=99, assignee="bob", check=False,
        )
        self.assertEqual(stale.returncode, 1)
        self.assertIn("stale item version", stale.stderr)
        self.assertEqual(len(self.items(database, run_id)[0]["timeline"]), 1)

    def test_delivery_failure_is_retryable_and_completed_gate_waits_for_acceptance(self):
        database = self.new_board("completion-gate")
        run = self.start(database, "delivery-gate")
        run_id = run["run_id"]
        created = self.create_item(database, run_id, message="assignment payload")
        item_id = created["item"]["id"]
        notice_id = created["notification_id"]

        rejected = self.finish(database, run_id, require_ack=True, check=False)
        self.assertEqual(rejected.returncode, 1)
        self.assertIn("unaccepted items", rejected.stderr)
        self.assertIn("unacknowledged item notifications", rejected.stderr)
        current = json.loads(self.run_cli("current", database).stdout)
        self.assertIsNone(current["finished_at_ms"])

        first = self.delivery(database, run_id, notice_id, "alice", "begin")
        self.assertTrue(first["claimed"])
        self.assertEqual(first["delivery_attempt"], 1)
        failed = self.delivery(database, run_id, notice_id, "alice", "failed", 1)
        self.assertEqual(failed["delivery_status"], "failed")
        self.assertEqual(self.pending(database, run_id)[0]["delivery_status"], "failed")

        retry = self.delivery(database, run_id, notice_id, "alice", "begin")
        self.assertEqual(retry["delivery_attempt"], 2)
        stale_receipt = self.delivery(
            database, run_id, notice_id, "alice", "sent", 1, check=False,
        )
        self.assertEqual(stale_receipt.returncode, 1)
        self.assertIn("stale delivery attempt", stale_receipt.stderr)
        sent = self.delivery(database, run_id, notice_id, "alice", "sent", 2)
        self.assertEqual(sent["delivery_status"], "sent")
        self.assertEqual(self.pending(database, run_id)[0]["delivery_status"], "sent")

        claim = self.ack(database, run_id, notice_id, "alice")
        self.assertTrue(json.loads(claim.stdout)["claimed"])
        item = self.items(database, run_id)[0]
        self.assertEqual(item["state"], "in_progress")
        asked = self.mutate(
            database, run_id, "ask", actor="alice", item_id=item_id,
            version=item["version"], summary="是否采用选项 A？",
        )
        decision_id = asked["item"]["decision"]["id"]
        self.assertEqual(asked["item"]["decision"]["state"], "pending")
        pending_rejection = self.finish(database, run_id, check=False)
        self.assertEqual(pending_rejection.returncode, 1)
        self.assertIn("pending decisions", pending_rejection.stderr)
        self.assertIn("unaccepted items", pending_rejection.stderr)

        answered = self.mutate(
            database, run_id, "answer", item_id=item_id, version=asked["item"]["version"],
            decision_id=decision_id, summary="采用选项 A",
        )
        answer_notice = answered["notification_id"]
        answer_rejection = self.finish(database, run_id, check=False)
        self.assertEqual(answer_rejection.returncode, 1)
        self.assertNotIn("pending decisions", answer_rejection.stderr)
        self.assertIn("unacknowledged item notifications", answer_rejection.stderr)
        self.assertTrue(self.ack(database, run_id, answer_notice, "alice").stdout)

        delivered = self.mutate(
            database, run_id, "deliver", actor="alice", item_id=item_id,
            version=answered["item"]["version"], summary="已按决定交付",
        )
        accepted = self.mutate(
            database, run_id, "accept", actor="reviewer", item_id=item_id,
            version=delivered["item"]["version"], summary="验收完成",
        )
        closed = self.finish(database, run_id, require_ack=True)
        self.assertEqual(closed["outcome"], "completed")
        self.assertEqual(accepted["item"]["state"], "accepted")
        after_close = self.mutate(
            database, run_id, "reassign", actor="coordinator", item_id=item_id,
            version=accepted["item"]["version"], assignee="bob", check=False,
        )
        self.assertEqual(after_close.returncode, 1)
        self.assertIn("already finished", after_close.stderr)

    def test_decisions_are_explicit_public_state_and_host_urls_are_trusted(self):
        database = self.new_board("decision-projection")
        run = self.start(database, "decision-round")
        run_id = run["run_id"]
        no_question = self.create_item(database, run_id, title="Routine report")
        self.assertIsNone(no_question["item"]["decision"])
        self.assertEqual(self.decisions(database, run_id), [])

        asked = self.mutate(
            database, run_id, "ask", actor="alice", item_id=no_question["item"]["id"],
            version=no_question["item"]["version"], summary="是否把报告改为表格？",
        )
        decision_id = asked["item"]["decision"]["id"]
        self.assertEqual(asked["item"]["decision"]["state"], "pending")
        self.assertEqual([row["id"] for row in self.decisions(database, run_id)], [decision_id])
        with patch.object(
            swarm_view, "merge_codex_members", side_effect=lambda _db, rows, **_kw: rows,
        ):
            snapshot = swarm_view.read_snapshot(database, codex_thread=ROOT_THREAD, run_id=run_id)
        self.assertEqual(snapshot["items"][0]["decision"]["state"], "pending")
        self.assertEqual(snapshot["chat"], {
            "host": "codex", "url": f"codex://threads/{ROOT_THREAD}",
        })
        other_host = swarm_view.read_snapshot(database, chat_host="dsh", run_id=run_id)
        self.assertEqual(other_host["chat"], {"host": "dsh", "url": None})


@unittest.skipUnless(shutil.which("node"), "DSH handler regressions require Node.js")
class DshItemWorkflowTest(WorkItemWorkflowHelpers, unittest.TestCase):
    def setUp(self):
        super().setUp()
        root = Path(self.temporary.name)
        self.dsh_home = root / "dsh-home"
        self.dsh_home.mkdir(mode=0o700)
        self.environment.update({
            "DSH_HOME": str(self.dsh_home),
        })
        self.chat_id = "dsh-item-root"
        self.database = self.new_board("dsh", self.chat_id)

    def run_dsh(self, run_id, operations, *, fail_send_count=0):
        operation_literal = json.dumps(operations, ensure_ascii=False)
        script = f"""
import {{ apply }} from {json.dumps(DSH_ADAPTER.as_uri())}
const operations = {operation_literal}
const commands = {{}}
const hooks = {{}}
const sends = []
let failuresLeft = {int(fail_send_count)}
const children = [{{ id: {json.dumps(WORKER_ID)}, mode: 'continuable', label: 'alice' }}]
const ctx = {{
  inject(_features, install) {{
    install({{ commands: {{ register(command) {{ commands[command.name] = command }} }} }})
  }},
  on(name, handler) {{ hooks[name] = handler }},
  agents: {{ get() {{ return undefined }} }},
  subagents: {{
    async listChildren() {{ return children }},
    async sendMessage(_agent, childId, blocks, options) {{
      sends.push({{ childId, text: blocks.map(block => block.text).join(' '), options }})
      if (failuresLeft > 0) {{ failuresLeft--; throw new Error('simulated host delivery failure') }}
      return `native-message-${{sends.length}}`
    }},
  }},
}}
const steered = []
const agent = {{
  id: {json.dumps(self.chat_id)},
  session: {{ header: {{ parentSession: null }} }},
  steer(value) {{ steered.push(value) }},
}}
const signal = {{ aborted: false, throwIfAborted() {{}} }}
apply(ctx)
const results = []
for (const operation of operations) {{
  if (operation.type === 'command') {{
    results.push(await commands.swarm.handler({{ agent, rawInput: operation.input, signal }}))
  }} else {{
    const message = {{
      id: operation.id,
      role: 'user',
      source: {{ kind: operation.sourceKind }},
      content: [{{ type: 'text', text: operation.input }}],
    }}
    results.push(await hooks['agent/pre-step'](
      {{ agent, messages: [message], turn: operation.id, signal }},
      async () => ({{ kind: 'continue', messages: [] }}),
    ))
  }}
}}
console.log(JSON.stringify({{ results, sends, steered }}))
"""
        result = subprocess.run(
            [shutil.which("node"), "--input-type=module", "-e", script],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=90,
        )
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        return json.loads(result.stdout)

    def test_actual_dsh_handler_retries_delivery_and_routes_user_answer(self):
        run = self.start(self.database, "dsh-item-round")
        run_id = run["run_id"]
        reassigned_item = self.create_item(
            self.database, run_id, title="Deliver to Alice", assignee="old-owner",
        )["item"]
        question_item = self.create_item(
            self.database, run_id, title="Needs user choice", assignee=WORKER_ID,
        )["item"]
        self.mutate(
            self.database, run_id, "claim", actor=WORKER_ID,
            item_id=question_item["id"], version=question_item["version"],
        )
        asked = self.mutate(
            self.database, run_id, "ask", actor=WORKER_ID,
            item_id=question_item["id"], version=question_item["version"] + 1,
            summary="是否采用新方案？",
        )
        decision_id = asked["item"]["decision"]["id"]

        before = self.items(self.database, run_id)
        self.assertIsNone(next(item for item in before if item["id"] == reassigned_item["id"])["decision"])
        self.assertEqual(next(item for item in before if item["id"] == question_item["id"])["decision"]["state"], "pending")
        self.assertEqual([item["id"] for item in self.decisions(self.database, run_id)], [decision_id])

        reassignment = f"reassign R{run_id}/I{reassigned_item['id']} alice"
        retry = f"retry R{run_id}"
        answer = f"蜂窝答复 R{run_id}/D{decision_id} 采用新方案"
        results = self.run_dsh(run_id, [
            {"type": "command", "input": reassignment},
            {"type": "command", "input": retry},
            {"type": "command", "input": retry},
        ], fail_send_count=1)
        failed_text = results["results"][0]["text"]
        self.assertIn("待重试", failed_text)
        self.assertIn("宿主已接收", results["results"][1]["text"])
        self.assertIn("没有可重试", results["results"][2]["text"])
        self.assertEqual([call["childId"] for call in results["sends"]], [WORKER_ID, WORKER_ID])
        pending_assignment = [
            item for item in self.pending(self.database, run_id)
            if item["item_id"] == reassigned_item["id"]
        ]
        self.assertEqual(len(pending_assignment), 1)
        self.assertEqual(pending_assignment[0]["to"], f"@{WORKER_ID}")
        self.assertEqual(pending_assignment[0]["delivery_status"], "sent")
        self.assertEqual(pending_assignment[0]["delivery_attempt"], 2)

        ignored = self.run_dsh(run_id, [{
            "type": "pre-step", "id": "not-a-human-message", "sourceKind": "assistant",
            "input": answer,
        }])
        self.assertEqual(self.decisions(self.database, run_id, decision_id)[0]["state"], "pending")
        self.assertEqual(ignored["sends"], [])

        routed = self.run_dsh(run_id, [{
            "type": "pre-step", "id": "human-answer-1", "sourceKind": "user", "input": answer,
        }])
        self.assertEqual(len(routed["sends"]), 1)
        self.assertEqual(routed["sends"][0]["childId"], WORKER_ID)
        self.assertIn("用户决定已答复", routed["sends"][0]["text"])
        self.assertEqual(routed["results"][0]["kind"], "continue")
        self.assertTrue(any(
            "用户的事项操作已处理" in block.get("text", "")
            for message in routed["results"][0]["messages"]
            for block in message.get("content", [])
        ))
        answered = self.decisions(self.database, run_id, decision_id)[0]
        self.assertEqual(answered["state"], "answered")
        self.assertEqual(answered["answered_by"], "user")
        self.assertEqual(answered["answer"], "采用新方案")
        answer_notice = next(
            item for item in self.pending(self.database, run_id)
            if item["notification"] == "decision_answer"
        )
        self.assertEqual(answer_notice["to"], f"@{WORKER_ID}")
        claim = self.ack(self.database, run_id, answer_notice["id"], WORKER_ID)
        self.assertTrue(json.loads(claim.stdout)["claimed"])


if __name__ == "__main__":
    unittest.main()
