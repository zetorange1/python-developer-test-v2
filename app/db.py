import sqlite3
from pathlib import Path
from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    display_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL CHECK(status IN ('open','in_progress','resolved','closed')),
    priority TEXT NOT NULL CHECK(priority IN ('low','medium','high','urgent')),
    assignee_id INTEGER NULL REFERENCES users(id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def get_db():
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db(app):
    db_path = app.config["DATABASE"]
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    row = connection.execute("SELECT COUNT(*) AS amount FROM tickets").fetchone()
    if row["amount"] == 0:
        seed_data(connection)
    connection.commit()
    connection.close()
    app.teardown_appcontext(close_db)


def seed_data(connection):
    users = ["Alex Morgan", "Jamie Chen", "Taylor Reed", "Sam Patel"]
    connection.executemany("INSERT INTO users(display_name) VALUES (?)", [(name,) for name in users])
    records = [
        ("Cannot reset password", "Reset link expires immediately", "open", "high", 1),
        ("Invoice has wrong total", "Customer reports a billing mismatch", "in_progress", "urgent", 2),
        ("Export times out", "CSV export fails for large workspaces", "open", "medium", 3),
        ("Two-factor code not received", "SMS code is delayed", "resolved", "high", 1),
        ("Update company address", "Address change is not saving", "open", "low", 4),
        ("Dashboard loads slowly", "Dashboard takes over 10 seconds", "in_progress", "high", 2),
        ("Duplicate notification emails", "Same digest delivered twice", "closed", "low", None),
        ("Mobile layout issue", "Buttons overlap on smaller screens", "open", "medium", 3),
        ("Payment declined incorrectly", "Valid card receives a decline", "in_progress", "urgent", 1),
        ("Unable to invite teammate", "Invite returns an unknown error", "resolved", "medium", 4),
        ("Search misses recent tickets", "New records do not appear in search", "open", "high", 2),
        ("Webhook signature mismatch", "Partner cannot verify webhook", "in_progress", "urgent", 3),
        ("Change notification preferences", "Preferences should save per user", "closed", "low", 1),
        ("Attachment preview is blank", "PDF preview shows empty content", "open", "medium", None),
        ("Account locked after login", "User is unexpectedly locked out", "resolved", "urgent", 4),
        ("Timezone in reports", "Report timestamps use wrong timezone", "open", "low", 2),
        ("Subscription cancellation", "Cancel action shows no confirmation", "in_progress", "high", None),
        ("API key rotation", "Old key is still accepted", "open", "urgent", 3),
    ]
    for index, record in enumerate(records):
        title, description, status, priority, assignee_id = record
        stamp = f"2026-10-{(index % 27) + 1:02d}T{8 + index % 10:02d}:{(index * 7) % 60:02d}:00Z"
        connection.execute(
            """INSERT INTO tickets(title, description, status, priority, assignee_id, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (title, description, status, priority, assignee_id, stamp, stamp),
        )
