# mentor/memory.py

import sqlite3
import json
from datetime import datetime
from typing import List, Dict


class ChatMemory:
    """Persistent chat memory using SQLite."""

    def __init__(self, db_path: str = "codementor.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize database tables."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    user_id TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,          -- 'user' or 'assistant'
                    content TEXT NOT NULL,
                    message_type TEXT DEFAULT 'chat', -- 'chat', 'dsa', 'review'
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS problems_solved (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    problem_title TEXT,
                    difficulty TEXT,
                    topic TEXT,
                    solved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        message_type: str = "chat"
    ):
        """Save a message to the database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT INTO messages
                   (session_id, role, content, message_type)
                   VALUES (?, ?, ?, ?)""",
                (session_id, role, content, message_type)
            )
            conn.commit()

    def get_history(
        self,
        session_id: str,
        limit: int = 20
    ) -> List[Dict]:
        """Retrieve recent chat history for a session."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """SELECT role, content, timestamp
                   FROM messages
                   WHERE session_id = ?
                   ORDER BY timestamp DESC
                   LIMIT ?""",
                (session_id, limit)
            )
            rows = cursor.fetchall()

        # Return in chronological order
        return [
            {"role": row[0], "content": row[1], "timestamp": row[2]}
            for row in reversed(rows)
        ]

    def log_problem(
        self,
        session_id: str,
        problem_title: str,
        difficulty: str,
        topic: str
    ):
        """Log a solved/attempted problem."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT INTO problems_solved
                   (session_id, problem_title, difficulty, topic)
                   VALUES (?, ?, ?, ?)""",
                (session_id, problem_title, difficulty, topic)
            )
            conn.commit()

    def get_problem_stats(self, session_id: str) -> Dict:
        """Get statistics for a session."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """SELECT difficulty, COUNT(*) as count
                   FROM problems_solved
                   WHERE session_id = ?
                   GROUP BY difficulty""",
                (session_id,)
            )
            stats = {row[0]: row[1] for row in cursor.fetchall()}

        return {
            "easy": stats.get("Easy", 0),
            "medium": stats.get("Medium", 0),
            "hard": stats.get("Hard", 0),
            "total": sum(stats.values())
        }
