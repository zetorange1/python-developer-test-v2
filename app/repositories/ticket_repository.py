from datetime import datetime, timezone

from app.db import get_db


TICKET_SELECT = """
SELECT t.id, t.title, t.description, t.status, t.priority,
       t.assignee_id, u.display_name AS assignee, t.created_at, t.updated_at
FROM tickets t
LEFT JOIN users u ON u.id = t.assignee_id
"""


def list_tickets(*, status=None, priority=None, assignee=None, limit=10, offset=0):
    conditions = []
    parameters = []
    if status:
        conditions.append("t.status = ?")
        parameters.append(status)
    if priority:
        conditions.append("t.priority = ?")
        parameters.append(priority)
    if assignee:
        conditions.append("lower(u.display_name) LIKE lower(?)")
        parameters.append(f"%{assignee}%")

    where_sql = f" WHERE {' AND '.join(conditions)}" if conditions else ""
    db = get_db()
    total = db.execute(
        f"SELECT COUNT(*) FROM tickets t LEFT JOIN users u ON u.id = t.assignee_id{where_sql}",
        parameters,
    ).fetchone()[0]
    rows = db.execute(
        TICKET_SELECT + where_sql + " ORDER BY t.updated_at DESC, t.id DESC LIMIT ? OFFSET ?",
        [*parameters, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows], total


def get_ticket(ticket_id):
    row = get_db().execute(TICKET_SELECT + " WHERE t.id = ?", (ticket_id,)).fetchone()
    return dict(row) if row else None


def create_ticket(*, title, description, priority, assignee_id):
    db = get_db()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cursor = db.execute(
        """INSERT INTO tickets(title, description, status, priority, assignee_id, created_at, updated_at)
           VALUES (?, ?, 'open', ?, ?, ?, ?)""",
        (title, description, priority, assignee_id, now, now),
    )
    db.commit()
    return get_ticket(cursor.lastrowid)


def update_status(ticket_id, status):
    db = get_db()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cursor = db.execute(
        "UPDATE tickets SET status = ?, updated_at = ? WHERE id = ?",
        (status, now, ticket_id),
    )
    db.commit()
    return get_ticket(ticket_id) if cursor.rowcount else None


def ticket_status_counts():
    rows = get_db().execute(
        "SELECT status, COUNT(*) AS amount FROM tickets GROUP BY status"
    ).fetchall()
    counts = {"open": 0, "in_progress": 0, "resolved": 0, "closed": 0}
    counts.update({row["status"]: row["amount"] for row in rows})
    return counts
