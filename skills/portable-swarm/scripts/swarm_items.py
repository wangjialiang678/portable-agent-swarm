"""Versioned work items, public history, and durable targeted notifications."""

from hashlib import sha256
import json


ACTIONS = ("create", "reassign", "claim", "deliver", "return", "accept", "ask", "answer")
DELIVERY_LEASE_MS = 60_000
NOTICE_TABLE_SQL = """CREATE TABLE item_notices (
    event_id INTEGER PRIMARY KEY REFERENCES events(id),
    item_id INTEGER NOT NULL REFERENCES items(id),
    item_version INTEGER NOT NULL,
    notification TEXT NOT NULL CHECK (notification IN ('assignment', 'review', 'revision', 'decision_answer')),
    canceled_at_ms INTEGER,
    delivery_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (delivery_status IN ('pending', 'sending', 'sent', 'failed')),
    delivery_attempt INTEGER NOT NULL DEFAULT 0,
    delivery_lease_until_ms INTEGER
)"""
NOTICE_INDEX_SQL = "CREATE INDEX notices_by_item ON item_notices (item_id, event_id)"
TABLES = {
    "items": (
        "id", "run_id", "title", "creator", "reviewer", "assignee", "state", "version",
        "accepted_by", "updated_at_ms",
    ),
    "item_changes": (
        "item_id", "version", "event_id", "action", "actor", "at_ms", "summary", "assignee",
        "state", "decision_id",
    ),
    "item_decisions": (
        "id", "item_id", "asked_version", "requested_by", "question", "requested_at_ms",
        "answered_version", "answered_by", "answer", "answered_at_ms",
    ),
    "item_notices": (
        "event_id", "item_id", "item_version", "notification", "canceled_at_ms",
        "delivery_status", "delivery_attempt", "delivery_lease_until_ms",
    ),
    "item_requests": ("run_id", "request_id", "signature", "item_id", "version", "event_id", "notification_id"),
}


def has_items(connection):
    return connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'items'"
    ).fetchone() is not None


def upgrade(connection):
    if has_items(connection):
        (notice_schema,) = connection.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'item_notices'"
        ).fetchone()
        if "'revision'" not in notice_schema:
            connection.execute("ALTER TABLE item_notices RENAME TO previous_item_notices")
            connection.execute(NOTICE_TABLE_SQL)
            columns = ", ".join(TABLES["item_notices"])
            connection.execute(f"INSERT INTO item_notices ({columns}) SELECT {columns} FROM previous_item_notices")
            connection.execute("DROP TABLE previous_item_notices")
            connection.execute(NOTICE_INDEX_SQL)
        return
    statements = (
        """CREATE TABLE items (
            id INTEGER PRIMARY KEY REFERENCES events(id),
            run_id INTEGER NOT NULL REFERENCES runs(run_id),
            title TEXT NOT NULL,
            creator TEXT NOT NULL,
            reviewer TEXT NOT NULL,
            assignee TEXT NOT NULL,
            state TEXT NOT NULL CHECK (state IN ('assigned', 'in_progress', 'delivered', 'returned', 'accepted')),
            version INTEGER NOT NULL,
            accepted_by TEXT,
            updated_at_ms INTEGER NOT NULL
        )""",
        "CREATE INDEX items_by_run ON items (run_id, id)",
        """CREATE TABLE item_changes (
            item_id INTEGER NOT NULL REFERENCES items(id),
            version INTEGER NOT NULL,
            event_id INTEGER NOT NULL UNIQUE REFERENCES events(id),
            action TEXT NOT NULL,
            actor TEXT NOT NULL,
            at_ms INTEGER NOT NULL,
            summary TEXT,
            assignee TEXT NOT NULL,
            state TEXT NOT NULL,
            decision_id INTEGER REFERENCES events(id),
            PRIMARY KEY (item_id, version)
        )""",
        """CREATE TABLE item_decisions (
            id INTEGER PRIMARY KEY REFERENCES events(id),
            item_id INTEGER NOT NULL REFERENCES items(id),
            asked_version INTEGER NOT NULL,
            requested_by TEXT NOT NULL,
            question TEXT NOT NULL,
            requested_at_ms INTEGER NOT NULL,
            answered_version INTEGER,
            answered_by TEXT,
            answer TEXT,
            answered_at_ms INTEGER
        )""",
        "CREATE INDEX decisions_by_item ON item_decisions (item_id, asked_version)",
        """CREATE UNIQUE INDEX one_pending_decision ON item_decisions (item_id)
            WHERE answered_version IS NULL""",
        NOTICE_TABLE_SQL,
        NOTICE_INDEX_SQL,
        """CREATE TABLE item_requests (
            run_id INTEGER NOT NULL REFERENCES runs(run_id),
            request_id TEXT NOT NULL,
            signature TEXT NOT NULL,
            item_id INTEGER NOT NULL REFERENCES items(id),
            version INTEGER NOT NULL,
            event_id INTEGER NOT NULL REFERENCES events(id),
            notification_id INTEGER REFERENCES events(id),
            PRIMARY KEY (run_id, request_id)
        )""",
    )
    for statement in statements:
        connection.execute(statement)


def get_item(connection, run_id, item_id):
    columns = ", ".join(TABLES["items"])
    row = connection.execute(
        f"SELECT {columns} FROM items WHERE run_id = ? AND id = ?", (run_id, item_id)
    ).fetchone()
    if row is None:
        raise ValueError(f"unknown item in this run: {item_id}")
    return dict(zip(TABLES["items"], row))


def decision_record(row, version=None):
    (decision_id, item_id, asked_version, requested_by, question, requested_at,
     answered_version, answered_by, answer, answered_at) = row
    answered = answered_version is not None and (version is None or answered_version <= version)
    return {
        "id": decision_id, "item_id": item_id, "asked_version": asked_version,
        "state": "answered" if answered else "pending", "requested_by": requested_by,
        "question": question, "requested_at_ms": requested_at,
        "answered_version": answered_version if answered else None,
        "answered_by": answered_by if answered else None,
        "answer": answer if answered else None, "answered_at_ms": answered_at if answered else None,
    }


def public_decisions(connection, run_id, decision_id=None):
    if run_id is None or not has_items(connection):
        return []
    columns = ", ".join(f"d.{column}" for column in TABLES["item_decisions"])
    rows = connection.execute(
        f"""SELECT {columns} FROM item_decisions d JOIN items i ON i.id = d.item_id
            WHERE i.run_id = ? AND (? IS NULL OR d.id = ?) ORDER BY d.id""",
        (run_id, decision_id, decision_id),
    )
    return [decision_record(row) for row in rows]


def project_item(connection, item, version=None):
    version = item["version"] if version is None else version
    columns = TABLES["item_changes"][1:]
    timeline = [dict(zip(columns, row)) for row in connection.execute(
        f"""SELECT {', '.join(columns)} FROM item_changes
            WHERE item_id = ? AND version <= ? ORDER BY version""", (item["id"], version)
    )]
    latest = timeline[-1]
    decision = connection.execute(
        f"""SELECT {', '.join(TABLES['item_decisions'])} FROM item_decisions
            WHERE item_id = ? AND asked_version <= ? ORDER BY asked_version DESC LIMIT 1""",
        (item["id"], version),
    ).fetchone()
    return {
        **item,
        "version": version, "assignee": latest["assignee"], "state": latest["state"],
        "updated_at_ms": latest["at_ms"],
        "accepted_by": latest["actor"] if latest["state"] == "accepted" else None,
        "decision": decision_record(decision, version) if decision else None,
        "timeline": timeline,
    }


def public_items(connection, run_id):
    if run_id is None or not has_items(connection):
        return []
    columns = TABLES["items"]
    rows = connection.execute(
        f"SELECT {', '.join(columns)} FROM items WHERE run_id = ? ORDER BY id", (run_id,)
    )
    return [project_item(connection, dict(zip(columns, row))) for row in rows]


def open_decision(connection, item_id):
    return connection.execute(
        "SELECT id, requested_by FROM item_decisions WHERE item_id = ? AND answered_version IS NULL",
        (item_id,),
    ).fetchone()


def text_argument(value, label, *, required=False):
    if value is None and not required:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"--{label} must be nonempty")
    return value


def insert_event(connection, run_id, sender, recipient, kind, text, timestamp):
    return connection.execute(
        """INSERT INTO events (sender, recipient, kind, text, run_id, created_at_ms)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (sender, recipient, kind, text, run_id, timestamp),
    ).lastrowid


def record_change(connection, item, version, event_id, action, actor, timestamp, summary,
                  assignee, state, decision_id=None):
    accepted_by = actor if state == "accepted" else None
    connection.execute(
        """UPDATE items SET version = ?, updated_at_ms = ?, assignee = ?, state = ?, accepted_by = ?
           WHERE id = ?""",
        (version, timestamp, assignee, state, accepted_by, item["id"]),
    )
    connection.execute(
        "INSERT INTO item_changes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (item["id"], version, event_id, action, actor, timestamp, summary, assignee, state, decision_id),
    )


def create_notice(connection, item, version, actor, recipient, kind, message, timestamp):
    event_id = insert_event(connection, item["run_id"], actor, f"@{recipient}", "handoff", message, timestamp)
    connection.execute(
        "INSERT INTO item_notices (event_id, item_id, item_version, notification) VALUES (?, ?, ?, ?)",
        (event_id, item["id"], version, kind),
    )
    return event_id


def acknowledge_event(connection, event_id, recipient, timestamp):
    connection.execute(
        "INSERT INTO handoff_acknowledgements (event_id, recipient, acknowledged_at_ms) VALUES (?, ?, ?)",
        (event_id, recipient, timestamp),
    )


def active_notice(connection, item_id, kind):
    return connection.execute(
        """SELECT n.event_id FROM item_notices n
           LEFT JOIN handoff_acknowledgements a ON a.event_id = n.event_id
           WHERE n.item_id = ? AND n.notification = ?
             AND n.canceled_at_ms IS NULL AND a.event_id IS NULL LIMIT 1""", (item_id, kind),
    ).fetchone()


def choose_transition(action, item, actor, assignee, decision, decision_id):
    state = item["state"]
    owner = item["assignee"]
    permitted = {item["creator"], item["reviewer"], owner, "coordinator"}
    if state == "accepted":
        raise ValueError(f"item is already accepted: {item['id']}")
    if action == "reassign":
        if actor not in permitted:
            raise ValueError("only item participants or the coordinator can reassign it")
        if assignee == owner:
            raise ValueError("new assignee must be different from the current assignee")
        return "assigned", assignee
    if action in {"claim", "deliver"}:
        if actor != owner:
            raise ValueError("only the current assignee can claim or deliver the item")
        if action == "claim" and state == "assigned":
            return "in_progress", owner
        if action == "deliver" and state in {"in_progress", "returned"}:
            return "delivered", owner
        raise ValueError(f"cannot {action} an item in state {state}")
    if action in {"return", "accept"}:
        if actor != item["reviewer"]:
            raise ValueError("only the designated reviewer can return or accept the item")
        if state != "delivered":
            raise ValueError(f"cannot {action} an item in state {state}")
        if action == "accept" and decision:
            raise ValueError("item has a pending user decision")
        return ("returned" if action == "return" else "accepted"), owner
    if action == "ask":
        if actor not in permitted:
            raise ValueError("only item participants or the coordinator can ask for a decision")
        if decision:
            raise ValueError("item already has a pending user decision")
    elif not decision or decision_id != decision[0]:
        raise ValueError(f"unknown or resolved decision for this item: {decision_id}")
    return state, owner


def update_item(connection, item, action, actor, assignee, decision_id, summary, message, timestamp):
    version = item["version"] + 1
    decision = open_decision(connection, item["id"])
    state, owner = choose_transition(action, item, actor, assignee, decision, decision_id)
    if action == "accept" and active_notice(connection, item["id"], "decision_answer"):
        raise ValueError("item has an unacknowledged decision answer")
    event_id = insert_event(
        connection, item["run_id"], actor, "@all", "item", summary if summary is not None else item["title"],
        timestamp,
    )
    notification_id = None
    if action == "reassign":
        connection.execute(
            """UPDATE item_notices SET canceled_at_ms = ?
               WHERE item_id = ? AND notification <> 'decision_answer' AND canceled_at_ms IS NULL
                 AND NOT EXISTS (SELECT 1 FROM handoff_acknowledgements a WHERE a.event_id = item_notices.event_id)""",
            (timestamp, item["id"]),
        )
        notification_id = create_notice(
            connection, item, version, actor, owner, "assignment", message or item["title"], timestamp,
        )
    elif action == "claim":
        notice = active_notice(connection, item["id"], "assignment")
        if notice is None:
            raise ValueError(f"item has no active assignment: {item['id']}")
        acknowledge_event(connection, notice[0], actor, timestamp)
    elif action in {"deliver", "return", "accept"}:
        previous_kind = "revision" if action == "deliver" else "review"
        previous = active_notice(connection, item["id"], previous_kind)
        if previous is not None:
            acknowledge_event(connection, previous[0], actor, timestamp)
        if action != "accept":
            kind, recipient = ("review", item["reviewer"]) if action == "deliver" else ("revision", owner)
            notification_id = create_notice(
                connection, item, version, actor, recipient, kind, message or summary or item["title"], timestamp,
            )
    elif action == "ask":
        decision_id = event_id
        connection.execute(
            """INSERT INTO item_decisions (id, item_id, asked_version, requested_by, question, requested_at_ms)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (decision_id, item["id"], version, actor, summary, timestamp),
        )
    elif action == "answer":
        connection.execute(
            """UPDATE item_decisions SET answered_version = ?, answered_by = ?, answer = ?, answered_at_ms = ?
               WHERE id = ?""", (version, actor, summary, timestamp, decision_id),
        )
        notification_id = create_notice(
            connection, item, version, actor, decision[1], "decision_answer", message or summary, timestamp,
        )
    if message and action in {"claim", "accept", "ask"}:
        recipients = {"claim": item["creator"], "accept": owner, "ask": "user"}
        insert_event(connection, item["run_id"], actor, f"@{recipients[action]}", "message", message, timestamp)
    record_change(connection, item, version, event_id, action, actor, timestamp, summary, owner, state, decision_id)
    return version, event_id, notification_id


def create_item(connection, run_id, creator, title, assignee, reviewer, summary, message, timestamp):
    event_id = insert_event(connection, run_id, creator, "@all", "item", summary or title, timestamp)
    connection.execute(
        """INSERT INTO items (id, run_id, title, creator, reviewer, assignee, state, version, updated_at_ms)
           VALUES (?, ?, ?, ?, ?, ?, 'assigned', 1, ?)""",
        (event_id, run_id, title, creator, reviewer, assignee, timestamp),
    )
    item = get_item(connection, run_id, event_id)
    record_change(connection, item, 1, event_id, "create", creator, timestamp, summary, assignee, "assigned")
    notification_id = create_notice(
        connection, item, 1, creator, assignee, "assignment", message or title, timestamp,
    )
    return event_id, 1, event_id, notification_id


def mutate(connection, run_id, action, actor, timestamp, *, item_id=None, version=None, title=None,
           assignee=None, reviewer=None, summary=None, message=None, decision_id=None, request_id=None):
    title = text_argument(title, "title", required=action == "create")
    summary = text_argument(summary, "summary", required=action in {"ask", "answer"})
    message = text_argument(message, "message")
    request_id = text_argument(request_id, "request-id")
    if action == "answer" and actor != "user":
        raise ValueError("a decision answer must be recorded as the user")
    signature = None
    result = None
    if request_id is not None:
        arguments = (action, actor, item_id, version, title, assignee, reviewer, summary, message, decision_id)
        signature = sha256(json.dumps(arguments, ensure_ascii=False).encode()).hexdigest()
        previous = connection.execute(
            """SELECT signature, item_id, version, event_id, notification_id FROM item_requests
               WHERE run_id = ? AND request_id = ?""", (run_id, request_id),
        ).fetchone()
        if previous:
            if previous[0] != signature:
                raise ValueError(f"request-id has already been used for a different action: {request_id}")
            result = previous[1:]
    replayed = result is not None
    if result is None:
        if action == "create":
            result = create_item(connection, run_id, actor, title, assignee, reviewer, summary, message, timestamp)
        else:
            item = get_item(connection, run_id, item_id)
            if item["version"] != version:
                raise ValueError(f"stale item version for #{item_id}: expected {version}, current {item['version']}")
            result = (item_id, *update_item(
                connection, item, action, actor, assignee, decision_id, summary, message, timestamp,
            ))
        if request_id is not None:
            connection.execute("INSERT INTO item_requests VALUES (?, ?, ?, ?, ?, ?, ?)",
                               (run_id, request_id, signature, *result))
    item_id, result_version, event_id, notification_id = result
    return {
        "item": project_item(connection, get_item(connection, run_id, item_id), result_version),
        "event_id": event_id, "notification_id": notification_id, "replayed": replayed,
    }


def notice_record(row):
    event_id, item_id, version, kind, canceled, status, attempt, lease = row
    return {
        "event_id": event_id, "item_id": item_id, "item_version": version, "notification": kind,
        "canceled": canceled is not None, "delivery_status": status, "delivery_attempt": attempt,
        "delivery_lease_until_ms": lease,
    }


def notice_metadata(connection, run_id):
    if run_id is None or not has_items(connection):
        return {}
    columns = ", ".join(f"n.{column}" for column in TABLES["item_notices"])
    return {row[0]: notice_record(row) for row in connection.execute(
        f"SELECT {columns} FROM item_notices n JOIN items i ON i.id = n.item_id WHERE i.run_id = ?", (run_id,)
    )}


def get_notice(connection, event_id):
    row = connection.execute(
        f"SELECT {', '.join(TABLES['item_notices'])} FROM item_notices WHERE event_id = ?", (event_id,),
    ).fetchone()
    return notice_record(row) if row else None


def acknowledge_notice(connection, run_id, notice, recipient, timestamp):
    if notice["canceled"]:
        raise ValueError(f"item notification is no longer current: {notice['event_id']}")
    if notice["notification"] == "assignment":
        item = get_item(connection, run_id, notice["item_id"])
        update_item(connection, item, "claim", recipient, None, None, None, None, timestamp)
    else:
        acknowledge_event(connection, notice["event_id"], recipient, timestamp)


def delivery(connection, run_id, event_id, recipient, status, attempt, timestamp):
    notice = get_notice(connection, event_id)
    row = connection.execute(
        """SELECT e.recipient, a.event_id IS NOT NULL FROM events e
           LEFT JOIN handoff_acknowledgements a ON a.event_id = e.id
           WHERE e.id = ? AND e.run_id = ?""", (event_id, run_id),
    ).fetchone()
    if notice is None or row is None or row[0] != f"@{recipient}":
        raise ValueError(f"unknown item notification for this run and recipient: {event_id}")
    if notice["canceled"]:
        raise ValueError(f"item notification is no longer current: {event_id}")
    current_status = notice["delivery_status"]
    current_attempt = notice["delivery_attempt"]
    lease = notice["delivery_lease_until_ms"]
    changed = False
    if status == "begin":
        if not row[1] and current_status != "sent" and (lease is None or lease <= timestamp):
            current_status, current_attempt, lease = "sending", current_attempt + 1, timestamp + DELIVERY_LEASE_MS
            changed = True
    elif attempt != current_attempt or current_attempt == 0:
        raise ValueError(f"stale delivery attempt for notification: {event_id}")
    elif current_status == "sending":
        if lease <= timestamp:
            raise ValueError(f"expired delivery attempt for notification: {event_id}")
        current_status, lease, changed = status, None, True
    elif current_status != status:
        raise ValueError(f"delivery attempt already recorded as {current_status}: {event_id}")
    if changed:
        connection.execute(
            """UPDATE item_notices SET delivery_status = ?, delivery_attempt = ?, delivery_lease_until_ms = ?
               WHERE event_id = ?""", (current_status, current_attempt, lease, event_id),
        )
    return {
        "event_id": event_id, "delivery_status": current_status, "delivery_attempt": current_attempt,
        "delivery_lease_until_ms": lease, "claimed": changed,
    }


def completion_blockers(connection, run_id):
    checks = (
        ("unaccepted items", "SELECT id FROM items WHERE run_id = ? AND state <> 'accepted' ORDER BY id"),
        ("pending decisions", """SELECT d.id FROM item_decisions d JOIN items i ON i.id = d.item_id
                                  WHERE i.run_id = ? AND d.answered_version IS NULL ORDER BY d.id"""),
        ("unacknowledged item notifications", """SELECT n.event_id FROM item_notices n
               JOIN items i ON i.id = n.item_id LEFT JOIN handoff_acknowledgements a ON a.event_id = n.event_id
               WHERE i.run_id = ? AND a.event_id IS NULL AND n.canceled_at_ms IS NULL ORDER BY n.event_id"""),
    )
    result = []
    for label, query in checks:
        ids = ", ".join(f"#{row[0]}" for row in connection.execute(query, (run_id,)))
        if ids:
            result.append(f"{label}: {ids}")
    return result
