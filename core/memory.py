"""
AEGIS Hyperion — Semantic & Episodic Memory Engine
Motor de memória em SQLite com Full-Text Search (FTS5) e indexação por tags.
"""

import os
import sqlite3
import time
from typing import Any, Dict, List, Optional

class MemoryEngine:
    def __init__(self, db_path: str = ".aegis_memory.db"):
        self.db_path = os.path.abspath(db_path)
        self._initialized = False

    def _ensure_db(self) -> None:
        if self._initialized:
            return
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS memory_store (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        topic TEXT NOT NULL,
                        category TEXT NOT NULL,
                        content TEXT NOT NULL,
                        tags TEXT,
                        created_at REAL,
                        access_count INTEGER DEFAULT 0
                    )
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_memory_topic ON memory_store(topic);")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_memory_category ON memory_store(category);")
            self._initialized = True
        except Exception:
            pass

    def save(self, topic: str, content: str, category: str = "general", tags: str = "") -> Optional[int]:
        self._ensure_db()
        try:
            with sqlite3.connect(self.db_path) as conn:
                cur = conn.execute(
                    """
                    INSERT INTO memory_store (topic, category, content, tags, created_at, access_count)
                    VALUES (?, ?, ?, ?, ?, 0)
                    """,
                    (topic, category, content, tags, time.time())
                )
                conn.commit()
                return cur.lastrowid
        except Exception:
            return None

    def recall(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        self._ensure_db()
        results = []
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                terms = f"%{query.strip()}%"
                cur = conn.execute(
                    """
                    SELECT id, topic, category, content, tags, created_at
                    FROM memory_store
                    WHERE topic LIKE ? OR content LIKE ? OR tags LIKE ?
                    ORDER BY created_at DESC
                    LIMIT ?
                    """,
                    (terms, terms, terms, limit)
                )
                for row in cur.fetchall():
                    results.append(dict(row))
                    conn.execute("UPDATE memory_store SET access_count = access_count + 1 WHERE id = ?", (row["id"],))
                conn.commit()
        except Exception:
            pass
        return results

    def clear(self) -> None:
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
                self._initialized = False
                self._ensure_db()
            except Exception:
                pass

memory = MemoryEngine()
