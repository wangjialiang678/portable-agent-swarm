"""Summarize the evidence recorded on a swarm board for one round."""

import json
from statistics import median


MEMBER_STATES = {"active", "waiting", "blocked", "completed", "unknown"}
TIMED_STATES = ("waiting", "blocked")
TERMINAL_TASK_STATES = {"completed", "complete", "done", "cancelled", "canceled", "skipped"}
BROADCAST_RECIPIENTS = {"@all", "all"}
REVIEW_DELAY_MIN_MS = 60_000
REVIEW_DELAY_MIN_FRACTION = 0.20


def _milliseconds(value):
    return value if type(value) is int and value >= 0 else None


def _elapsed(start, end):
    if start is not None and end is not None and end >= start:
        return end - start
    return None


def _member_name(value):
    if not isinstance(value, str):
        return None
    value = value.strip().lstrip("@")
    if value and value.casefold() not in {"all", "*"}:
        return value
    return None


def _member_update(event):
    value = event.get("text")
    try:
        snapshot = json.loads(value) if isinstance(value, str) else None
    except (ValueError, RecursionError):
        snapshot = None
    if isinstance(snapshot, dict):
        return snapshot
    if "member" in event:
        return {"name": event["member"], "state": event.get("state")}
    return {}


def _member_state(value):
    if value in ("complete", "done"):
        return "completed"
    return value if isinstance(value, str) and value in MEMBER_STATES else "unknown"


def _member_activity(transitions, start, end):
    interval_counts = dict.fromkeys(TIMED_STATES, 0)
    intervals = {state: [] for state in TIMED_STATES}
    has_timed_state = any(timestamp is not None for _, timestamp in transitions)

    for (state, timestamp), (_, next_timestamp) in zip(transitions, transitions[1:] + [(None, end)]):
        if state not in TIMED_STATES:
            continue
        interval_counts[state] += 1
        if _elapsed(timestamp, next_timestamp) is None or (start is not None and timestamp < start):
            continue
        if end is not None and next_timestamp > end:
            continue
        intervals[state].append((timestamp, next_timestamp))

    activity = {
        f"{state}_ms": sum(end - start for start, end in intervals[state])
        if has_timed_state and interval_counts[state] == len(intervals[state])
        else None
        for state in TIMED_STATES
    }
    incomplete = sum(interval_counts[state] - len(intervals[state]) for state in TIMED_STATES)
    return activity, intervals, incomplete


def _longest_interval(intervals):
    longest = max(intervals, key=lambda entry: entry[2] - entry[1], default=None)
    if longest is None:
        return None
    member, start, end = longest
    return {"member": member, "started_at_ms": start, "ended_at_ms": end, "duration_ms": end - start}


def _covered_wall_clock(intervals):
    total = 0
    covered_until = 0
    for start, end in sorted((start, end) for _, start, end in intervals):
        total += max(0, end - max(start, covered_until))
        covered_until = max(covered_until, end)
    return total


def _handoff_metrics(events, end):
    details = []
    unacknowledged_ids = []
    non_direct_ids = []
    missing_time_ids = []
    latencies = []
    for event in events:
        if event["kind"] != "handoff":
            continue
        event_id = event["id"]
        recipient = _member_name(event.get("to"))
        acknowledged_by = _member_name(event.get("acknowledged_by"))
        sent_at = _milliseconds(event.get("created_at_ms"))
        acknowledged_at = _milliseconds(event.get("acknowledged_at_ms"))
        acknowledged = recipient is not None and recipient == acknowledged_by
        elapsed = None
        if acknowledged:
            if end is None or (acknowledged_at is not None and acknowledged_at <= end):
                elapsed = _elapsed(sent_at, acknowledged_at)
            if elapsed is None:
                missing_time_ids.append(event_id)
            else:
                latencies.append(elapsed)
        else:
            unacknowledged_ids.append(event_id)
        if recipient is None:
            non_direct_ids.append(event_id)
        details.append({
            "event_id": event_id,
            "sent_at_ms": sent_at,
            "acknowledged_at_ms": acknowledged_at if acknowledged else None,
            "acknowledged": acknowledged,
            "latency_ms": elapsed,
        })

    handoffs = {
        "sent": len(details),
        "acknowledged": len(details) - len(unacknowledged_ids),
        "unacknowledged": len(unacknowledged_ids),
        "unacknowledged_event_ids": unacknowledged_ids,
        "latencies_ms": latencies,
        "median_ack_ms": median(latencies) if latencies else None,
        "details": details,
    }
    return handoffs, non_direct_ids, missing_time_ids


def build_review(*, round_row, events, tasks=(), members=(), now=None):
    """Build a JSON-ready review from this round's events in board ID order.

    Times are integer epoch milliseconds. A caller may pass ``now`` as the
    observation cutoff for an open round. Only recorded member states and
    explicit handoff acknowledgements contribute to measured activity.
    """
    started_at = _milliseconds(round_row.get("started_at_ms"))
    finished_at = _milliseconds(round_row.get("finished_at_ms"))
    end = finished_at if finished_at is not None else _milliseconds(now)
    final_states = {}
    for member in members:
        if name := _member_name(member.get("name")):
            final_states[name] = _member_state(member.get("state"))

    transitions = {}
    active = set()
    peak_active = 0
    member_update_count = 0
    timed_event_count = 0
    invalid_member_event_ids = []
    missing_member_time_ids = []
    for event in events:
        timestamp = _milliseconds(event.get("created_at_ms"))
        timed_event_count += timestamp is not None
        if event["kind"] != "member":
            continue
        recipient = event.get("to")
        if not isinstance(recipient, str) or recipient.strip().casefold() not in BROADCAST_RECIPIENTS:
            continue
        update = _member_update(event)
        name = _member_name(update.get("name"))
        if name is None:
            invalid_member_event_ids.append(event["id"])
            continue
        member_update_count += 1
        if timestamp is None:
            missing_member_time_ids.append(event["id"])

        state = _member_state(update.get("state"))
        final_states[name] = state
        timeline = transitions.setdefault(name, [])
        if not timeline or timeline[-1][0] != state:
            timeline.append((state, timestamp))
        if state == "active":
            active.add(name)
            peak_active = max(peak_active, len(active))
        else:
            active.discard(name)

    member_details = []
    measured_intervals = {state: [] for state in TIMED_STATES}
    incomplete_intervals = 0
    for name, state in sorted(final_states.items()):
        activity, intervals, incomplete = _member_activity(transitions.get(name, []), started_at, end)
        incomplete_intervals += incomplete
        member_details.append({"name": name, "state": state, **activity})
        for timed_state, periods in intervals.items():
            measured_intervals[timed_state].extend((name, start, end) for start, end in periods)

    def total_duration(state):
        durations = [member[f"{state}_ms"] for member in member_details]
        return sum(durations) if durations and None not in durations else None

    handoffs, non_direct_ids, missing_handoff_time_ids = _handoff_metrics(events, end)
    wall_clock = _elapsed(started_at, end)
    waiting_ms = total_duration("waiting")
    blocked_ms = total_duration("blocked")
    longest_wait = _longest_interval(measured_intervals["waiting"])
    longest_block = _longest_interval(measured_intervals["blocked"])
    blocked_wall_clock = None
    blocked_fraction = None
    if blocked_ms is not None and wall_clock is not None:
        blocked_wall_clock = _covered_wall_clock(measured_intervals["blocked"])
        if wall_clock:
            blocked_fraction = blocked_wall_clock / wall_clock

    omissions = []
    recommendations = []

    def record_omission(code, count, **evidence):
        if count:
            omissions.append({"code": code, "count": count, **evidence})

    missing_round_time = started_at is None or (end is not None and wall_clock is None)
    if missing_round_time:
        record_omission("invalid_round_timing", 1)
        recommendations.append("用轮次开始和结束命令记录时间，并核对主机时钟。")
    if not member_update_count:
        record_omission("missing_member_updates", 1)
    record_omission(
        "invalid_member_events", len(invalid_member_event_ids), event_ids=invalid_member_event_ids
    )
    record_omission(
        "missing_member_timestamps", len(missing_member_time_ids), event_ids=missing_member_time_ids
    )
    record_omission("incomplete_member_intervals", incomplete_intervals)
    if not member_update_count or invalid_member_event_ids or missing_member_time_ids or incomplete_intervals:
        recommendations.append("在派单、开始等待、恢复和完成时登记成员状态，便于计算并行峰值和等待时长。")

    if finished_at is not None:
        unfinished_members = sorted(name for name, state in final_states.items() if state != "completed")
        open_tasks = [task.get("id") for task in tasks if task.get("state") not in TERMINAL_TASK_STATES]
        record_omission("unclosed_member_states", len(unfinished_members), members=unfinished_members)
        record_omission("unclosed_tasks", len(open_tasks), task_ids=open_tasks)
        if unfinished_members or open_tasks:
            recommendations.append("核对尚未收口的成员或任务，为后续处理明确负责人和依赖。")

    pending_ids = handoffs["unacknowledged_event_ids"]
    record_omission("unacknowledged_handoffs", len(pending_ids), event_ids=pending_ids)
    record_omission("handoffs_without_recipient", len(non_direct_ids), event_ids=non_direct_ids)
    record_omission(
        "incomplete_handoff_timing", len(missing_handoff_time_ids), event_ids=missing_handoff_time_ids
    )
    if pending_ids or non_direct_ids:
        recommendations.append("每次交接指定接手人，并让接手人在开始处理时确认对应的交接记录。")
    if missing_handoff_time_ids:
        recommendations.append("核对发出与确认交接的时间记录，补齐本轮无法计算的耗时依据。")

    if (
        longest_block and blocked_wall_clock is not None and blocked_wall_clock >= REVIEW_DELAY_MIN_MS
        and blocked_fraction is not None and blocked_fraction >= REVIEW_DELAY_MIN_FRACTION
    ):
        recommendations.append(
            f"下轮派单前先处理 {longest_block['member']} 最长一次阻塞对应的依赖，确认由谁解阻。"
        )
    if (
        wall_clock and longest_wait and longest_wait["duration_ms"] >= REVIEW_DELAY_MIN_MS
        and longest_wait["duration_ms"] / wall_clock >= REVIEW_DELAY_MIN_FRACTION
    ):
        recommendations.append(
            f"下轮派单前核对 {longest_wait['member']} 的等待依赖，明确预计交付时间。"
        )

    return {
        "schema_version": 1,
        "run_id": round_row["run_id"],
        "title": round_row.get("title"),
        "outcome": round_row.get("outcome"),
        "started_at_ms": started_at,
        "finished_at_ms": finished_at,
        "wall_clock_ms": wall_clock,
        "members": {
            "recorded": len(final_states),
            "peak_active": peak_active if member_update_count else None,
            "waiting_ms": waiting_ms,
            "blocked_ms": blocked_ms,
            "blocked_wall_clock_ms": blocked_wall_clock,
            "blocked_wall_clock_fraction": blocked_fraction,
            "longest_wait": longest_wait,
            "longest_block": longest_block,
            "final_states": final_states,
            "details": member_details,
        },
        "handoffs": handoffs,
        "omissions": omissions,
        "recommendations": recommendations,
        "evidence": {
            "event_count": len(events),
            "timed_event_count": timed_event_count,
            "member_update_count": member_update_count,
        },
    }


def _label(value):
    return " ".join(value.split()) if isinstance(value, str) else ""


def project_findings(review, events=()):
    """Project closed-round findings from saved evidence, including v1 reviews."""
    if not review or _milliseconds(review.get("finished_at_ms")) is None:
        return []

    findings = []
    omissions = {item["code"]: item for item in review.get("omissions", ())}
    final_states = review.get("members", {}).get("final_states", {})
    recipients, labels, updates, blockers = {}, {}, {}, {}

    for event in events:
        event_id = event["id"]
        recipient = _label(event.get("to"))
        if event["kind"] == "handoff":
            recipients[event_id] = _member_name(recipient)
        if event["kind"] != "member" or recipient.casefold() not in BROADCAST_RECIPIENTS:
            continue
        update = _member_update(event)
        name = _member_name(update.get("name"))
        if name is None:
            continue
        if label := _label(update.get("displayName")):
            labels[name] = label
        state = _member_state(update.get("state"))
        updates[name] = event_id
        dependency = _label(update.get("dependency"))
        if state == "blocked" and (dependency or final_states.get(name) == "blocked"):
            blockers[name] = (event_id, dependency)

    def add(code, title, evidence, impact, action):
        findings.append(dict(code=code, title=title, evidence=evidence, impact=impact, action=action))

    def member_ref(name):
        return labels.get(name, _label(name))

    pending = review.get("handoffs", {}).get(
        "unacknowledged_event_ids", omissions.get("unacknowledged_handoffs", {}).get("event_ids", ())
    )
    if pending:
        refs = []
        for event_id in pending:
            recipient = recipients.get(event_id)
            refs.append(f"#{event_id}（接手人 {recipient}）" if recipient else f"#{event_id}")
        add(
            "unacknowledged_handoffs", "交接尚未确认", f"截至收尾，交接 {'、'.join(refs)} 仍未获确认。",
            "交接记录无法确认接手是否成功。",
            "按事件编号核实接手人和处理状态。仍需交接的事项应指派接手人，并请对方确认。",
        )

    for name, state in final_states.items():
        if state == "blocked":
            blockers.setdefault(name, (None, ""))
    if blockers:
        refs = []
        for name, (event_id, dependency) in sorted(blockers.items()):
            status = "收尾时仍记录为阻塞" if final_states.get(name) == "blocked" else "曾登记阻塞"
            reference = f"{member_ref(name)}{status}"
            if event_id is not None:
                reference += f"（#{event_id}）"
            if dependency:
                reference += f"，依赖为「{dependency}」"
            refs.append(reference)
        add(
            "recorded_blockers", "成员记录过阻塞", "。".join(refs) + "。",
            "这些环节在阻塞记录所指的阶段无法继续。",
            "下次派单时明确依赖的负责人和解阻条件。收尾时仍阻塞的事项应登记后续负责人和下一步。",
        )

    if review.get("outcome") == "completed":
        unfinished = []
        unfinished_states = {"active": "执行中", "waiting": "等待中"}
        for name, state in sorted(final_states.items()):
            if state in unfinished_states:
                reference = f"{member_ref(name)}仍记录为{unfinished_states[state]}"
                if name in updates:
                    reference += f"（#{updates[name]}）"
                unfinished.append(reference)
        if unfinished:
            add(
                "unclosed_members", "成员状态尚未收口", "轮次已标记完成。" + "。".join(unfinished) + "。",
                "仅凭结项记录无法核对这些分工的交付或移交状态。",
                "结束轮次前逐项核对分工结果，补记已完成或已移交的事项和负责人。",
            )

        open_tasks = [
            _label(str(task_id))
            for task_id in omissions.get("unclosed_tasks", {}).get("task_ids", ())
            if task_id is not None and str(task_id).strip()
        ]
        if open_tasks:
            add(
                "unclosed_tasks", "任务状态尚未收口", f"轮次已标记完成，任务 {'、'.join(open_tasks)} 尚未结项。",
                "结项记录无法确认这些任务是否已交付或移交。",
                "结束轮次前核对任务的交付状态，明确仍待处理事项的负责人。",
            )

    return findings


def format_findings(findings):
    return "\n\n".join(
        f"- {item['title']}\n  事实 {item['evidence']}\n  影响 {item['impact']}\n  改法 {item['action']}"
        for item in findings
    )
