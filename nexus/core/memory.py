"""Memory — SQLite conversation history (thread-safe)."""
import sqlite3
import threading
import time
from pathlib import Path


class Memory:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = str(Path.home() / ".nexus" / "memory.db")
        self._path = Path(db_path).expanduser()
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self):
        """Create a fresh connection (thread-safe)."""
        return sqlite3.connect(str(self._path))

    def _init_db(self):
        conn = self._connect()
        try:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    session_id TEXT
                );
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    value TEXT NOT NULL,
                    timestamp REAL NOT NULL
                );
            """)
            conn.commit()
        finally:
            conn.close()

    def add_message(self, role: str, content: str, session_id: str = "default"):
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO conversations (role, content, timestamp, session_id) VALUES (?, ?, ?, ?)",
                (role, content, time.time(), session_id)
            )
            conn.commit()
        finally:
            conn.close()

    def get_history(self, session_id: str = "default", limit: int = 50) -> list[dict]:
        conn = self._connect()
        try:
            cursor = conn.execute(
                "SELECT role, content, timestamp FROM conversations WHERE session_id=? ORDER BY timestamp DESC LIMIT ?",
                (session_id, limit)
            )
            rows = cursor.fetchall()
        finally:
            conn.close()
        return [{"role": r[0], "content": r[1], "timestamp": r[2]} for r in reversed(rows)]

    def save_note(self, key: str, value: str):
        conn = self._connect()
        try:
            conn.execute(
                "INSERT OR REPLACE INTO notes (key, value, timestamp) VALUES (?, ?, ?)",
                (key, value, time.time())
            )
            conn.commit()
        finally:
            conn.close()

    def get_note(self, key: str) -> str | None:
        conn = self._connect()
        try:
            cursor = conn.execute("SELECT value FROM notes WHERE key=?", (key,))
            row = cursor.fetchone()
        finally:
            conn.close()
        return row[0] if row else None

    def clear_session(self, session_id: str = "default"):
        conn = self._connect()
        try:
            conn.execute("DELETE FROM conversations WHERE session_id=?", (session_id,))
            conn.commit()
        finally:
            conn.close()

    def close(self):
        pass
