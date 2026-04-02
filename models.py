import sqlite3
import hashlib
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "transcripts.db"


def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_db()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS transcripts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                file_hash TEXT NOT NULL UNIQUE,
                processed_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS action_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transcript_id INTEGER NOT NULL,
                description TEXT NOT NULL,
                assignee TEXT,
                due_date TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                completed_at TEXT,
                FOREIGN KEY (transcript_id) REFERENCES transcripts(id)
            );
        """)
        conn.commit()
    finally:
        conn.close()


def file_hash(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def is_processed(fhash):
    conn = get_db()
    try:
        row = conn.execute("SELECT 1 FROM transcripts WHERE file_hash = ?", (fhash,)).fetchone()
        return row is not None
    finally:
        conn.close()


def insert_transcript(filename, fhash):
    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO transcripts (filename, file_hash, processed_at) VALUES (?, ?, ?)",
            (filename, fhash, datetime.now().isoformat()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def insert_action_items(transcript_id, items):
    conn = get_db()
    try:
        now = datetime.now().isoformat()
        for item in items:
            conn.execute(
                "INSERT INTO action_items (transcript_id, description, assignee, due_date, status, created_at) VALUES (?, ?, ?, ?, 'pending', ?)",
                (transcript_id, item["description"], item.get("assignee"), item.get("due_date"), now),
            )
        conn.commit()
    finally:
        conn.close()


def get_action_items(status=None, assignee=None, transcript_id=None):
    conn = get_db()
    try:
        query = """
            SELECT ai.*, t.filename as source_file
            FROM action_items ai
            JOIN transcripts t ON ai.transcript_id = t.id
            WHERE 1=1
        """
        params = []
        if status:
            query += " AND ai.status = ?"
            params.append(status)
        if assignee:
            query += " AND ai.assignee = ?"
            params.append(assignee)
        if transcript_id:
            query += " AND ai.transcript_id = ?"
            params.append(transcript_id)
        query += " ORDER BY ai.created_at DESC"
        return conn.execute(query, params).fetchall()
    finally:
        conn.close()


def toggle_item_status(item_id):
    conn = get_db()
    try:
        row = conn.execute("SELECT status FROM action_items WHERE id = ?", (item_id,)).fetchone()
        if not row:
            return
        if row["status"] == "pending":
            conn.execute(
                "UPDATE action_items SET status = 'completed', completed_at = ? WHERE id = ?",
                (datetime.now().isoformat(), item_id),
            )
        else:
            conn.execute(
                "UPDATE action_items SET status = 'pending', completed_at = NULL WHERE id = ?",
                (item_id,),
            )
        conn.commit()
    finally:
        conn.close()


def get_transcripts():
    conn = get_db()
    try:
        return conn.execute("SELECT * FROM transcripts ORDER BY processed_at DESC").fetchall()
    finally:
        conn.close()


def get_pending_items(limit=None):
    conn = get_db()
    try:
        query = "SELECT * FROM action_items WHERE status = 'pending' ORDER BY created_at DESC"
        if limit:
            query += f" LIMIT {int(limit)}"
        return conn.execute(query).fetchall()
    finally:
        conn.close()


def get_pending_count():
    conn = get_db()
    try:
        row = conn.execute("SELECT COUNT(*) as cnt FROM action_items WHERE status = 'pending'").fetchone()
        return row["cnt"]
    finally:
        conn.close()


def get_unique_assignees():
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT DISTINCT assignee FROM action_items WHERE assignee IS NOT NULL ORDER BY assignee"
        ).fetchall()
        return [r["assignee"] for r in rows]
    finally:
        conn.close()
