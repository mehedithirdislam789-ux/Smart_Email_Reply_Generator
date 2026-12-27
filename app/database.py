
"""Persistent SQLite storage for custom templates and reply history."""

from pathlib import Path
import sqlite3


# Store the application database on Drive D:
APP_DIR = Path(r"D:\SmartEmailReplyGeneratorData")

DB_PATH = APP_DIR / "email_history.db"


def connect():
    APP_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    connection = sqlite3.connect(
        DB_PATH,
        timeout=15,
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


def initialize_database():
    with connect() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS custom_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                tone TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        db.execute(
            """
            CREATE TABLE IF NOT EXISTS reply_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                incoming_email TEXT NOT NULL,
                category TEXT NOT NULL,
                tone TEXT NOT NULL,
                reply TEXT NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def get_templates(category=None, tone=None):
    query = (
        "SELECT * FROM custom_templates "
        "WHERE 1=1"
    )

    args = []

    if category is not None:
        query += " AND category = ?"
        args.append(category)

    if tone is not None:
        query += " AND tone = ?"
        args.append(tone)

    with connect() as db:
        rows = db.execute(
            query + " ORDER BY id DESC",
            args,
        )

        return [dict(row) for row in rows]


def save_template(
    name,
    category,
    tone,
    content,
    template_id=None,
):
    values = (name, category, tone, content)

    if not all(
        isinstance(value, str) and value.strip()
        for value in values
    ):
        raise ValueError(
            "All template fields are required."
        )

    with connect() as db:
        if template_id is None:
            db.execute(
                """
                INSERT INTO custom_templates
                (name, category, tone, content)
                VALUES (?, ?, ?, ?)
                """,
                (
                    name.strip(),
                    category,
                    tone,
                    content.strip(),
                ),
            )

        else:
            result = db.execute(
                """
                UPDATE custom_templates
                SET name=?, category=?, tone=?, content=?
                WHERE id=?
                """,
                (
                    name.strip(),
                    category,
                    tone,
                    content.strip(),
                    template_id,
                ),
            )

            if result.rowcount == 0:
                raise ValueError(
                    "Template no longer exists."
                )


def delete_template(template_id):
    with connect() as db:
        db.execute(
            "DELETE FROM custom_templates WHERE id=?",
            (template_id,),
        )


def save_history(email, category, tone, reply):
    if not email.strip() or not reply.strip():
        raise ValueError(
            "Email and reply cannot be empty."
        )

    with connect() as db:
        db.execute(
            """
            INSERT INTO reply_history
            (incoming_email, category, tone, reply)
            VALUES (?, ?, ?, ?)
            """,
            (email, category, tone, reply),
        )


def get_history():
    with connect() as db:
        rows = db.execute(
            """
            SELECT * FROM reply_history
            ORDER BY id DESC
            """
        )

        return [dict(row) for row in rows]


def delete_history(history_id):
    with connect() as db:
        db.execute(
            "DELETE FROM reply_history WHERE id=?",
            (history_id,),
        )
