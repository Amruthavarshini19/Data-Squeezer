# edge/local_store.py
import sqlite3
import json
import time
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shared.config import EDGE_DB_PATH

class LocalStore:
    def __init__(self):
        os.makedirs(os.path.dirname(EDGE_DB_PATH), exist_ok=True)
        self.conn = sqlite3.connect(EDGE_DB_PATH, check_same_thread=False)
        self._create_table()

    def _create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS buffer (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                priority  INTEGER NOT NULL,
                payload   BLOB    NOT NULL,
                created   REAL    NOT NULL,
                sent      INTEGER DEFAULT 0
            )
        """)
        self.conn.commit()

    def push(self, payload: bytes, priority: int):
        self.conn.execute(
            "INSERT INTO buffer (priority, payload, created) VALUES (?, ?, ?)",
            (priority, payload, time.time())
        )
        self.conn.commit()

    def pop_next(self):
        """Return (id, payload) of highest-priority unsent packet."""
        row = self.conn.execute(
            "SELECT id, payload FROM buffer WHERE sent=0 ORDER BY priority ASC, id ASC LIMIT 1"
        ).fetchone()
        return row  # None if empty

    def mark_sent(self, row_id: int):
        self.conn.execute("UPDATE buffer SET sent=1 WHERE id=?", (row_id,))
        self.conn.commit()

    def pending_count(self):
        return self.conn.execute(
            "SELECT COUNT(*) FROM buffer WHERE sent=0"
        ).fetchone()[0]

    def cleanup_old(self, max_age_seconds=3600):
        """Delete sent packets older than max_age_seconds."""
        cutoff = time.time() - max_age_seconds
        self.conn.execute(
            "DELETE FROM buffer WHERE sent=1 AND created < ?", (cutoff,)
        )
        self.conn.commit()