import sqlite3
from contextlib import closing
from datetime import datetime, timezone

DB_PATH = "agent_state.db"


def _connect():
    return sqlite3.connect(DB_PATH, timeout=10)


def init_db():
    with closing(_connect()) as conn, conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS reviews (
                thread_id TEXT PRIMARY KEY,
                repo TEXT,
                pr_number INTEGER,
                status TEXT,
                created_at TEXT
            )"""
        )


def save_review(thread_id: str, repo: str, pr_number: int, status: str):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(_connect()) as conn, conn:
        conn.execute(
            "INSERT OR REPLACE INTO reviews VALUES (?, ?, ?, ?, ?)",
            (thread_id, repo, pr_number, status, now),
        )


def set_status(thread_id: str, status: str):
    with closing(_connect()) as conn, conn:
        conn.execute("UPDATE reviews SET status = ? WHERE thread_id = ?", (status, thread_id))


def list_reviews(status: str = "pending"):
    with closing(_connect()) as conn:
        return conn.execute(
            "SELECT thread_id, repo, pr_number, status, created_at "
            "FROM reviews WHERE status = ? ORDER BY created_at DESC",
            (status,),
        ).fetchall()