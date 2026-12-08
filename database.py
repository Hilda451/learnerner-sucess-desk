""SQLite storage layer for Learner Success Desk."""
import sqlite3
from datetime import date
from pathlib import Path

DB_PATH = Path(__file__).with_name("learner.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS learners (
                learner_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                programme TEXT NOT NULL,
                quiz_mark INTEGER NOT NULL CHECK(quiz_mark BETWEEN 0 AND 100),
                learner_type TEXT NOT NULL CHECK(learner_type IN ('Standard', 'Funded')),
                registered_on TEXT NOT NULL,
                outcome TEXT NOT NULL,
                fee REAL NOT NULL,
                follow_up TEXT NOT NULL
            )
        """)


def save_learner(record):
    sql = """INSERT INTO learners
        (learner_id,name,programme,quiz_mark,learner_type,registered_on,outcome,fee,follow_up)
        VALUES (?,?,?,?,?,?,?,?,?)"""
    with get_connection() as conn:
        conn.execute(sql, (record["learner_id"], record["name"], record["programme"],
            record["quiz_mark"], record["learner_type"], record["registered_on"].isoformat(),
            record["outcome"], record["fee"], record["follow_up"].isoformat()))


def import_if_empty(records):
    create_table()
    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM learners").fetchone()[0]
    if count == 0:
        for record in records:
            try:
                save_learner(record)
            except sqlite3.IntegrityError:
                continue


def get_all():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM learners ORDER BY learner_id").fetchall()
    return [dict(row) for row in rows]


def find_by_id(learner_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM learners WHERE learner_id = ?",
                           (learner_id.strip().upper(),)).fetchone()
    return dict(row) if row else None


def update_mark(learner_id, mark, outcome):
    with get_connection() as conn:
        cursor = conn.execute("UPDATE learners SET quiz_mark=?, outcome=? WHERE learner_id=?",
                              (mark, outcome, learner_id.strip().upper()))
        return cursor.rowcount


def delete_learner(learner_id):
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM learners WHERE learner_id=?",
                              (learner_id.strip().upper(),))
        return cursor.rowcount


def demonstrate_rollback():
    """Intentionally fail a transaction and roll it back as a safe demonstration."""
    conn = get_connection()
    try:
        conn.execute("BEGIN")
        conn.execute("INSERT INTO learners VALUES (?,?,?,?,?,?,?,?,?)",
                     ("ROLLBACK_TEST", "Test", "Test", 101, "Standard",
                      "2026-01-01", "PASS", 500.0, "2026-01-15"))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        return "Intentional invalid insert rejected; transaction rolled back."
    finally:
        conn.close()
    return "Rollback test completed."
