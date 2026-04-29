import sqlite3
from pathlib import Path
from typing import List, Tuple


class TaskStorage:
    def __init__(self, db_path: str = "zenstation.db") -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def list_tasks(self) -> List[Tuple[int, str, int]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, title, completed FROM tasks ORDER BY id DESC"
            ).fetchall()
        return rows

    def add_task(self, title: str) -> int:
        with self._connect() as conn:
            cursor = conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
            conn.commit()
            return int(cursor.lastrowid)

    def update_task_status(self, task_id: int, completed: bool) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (1 if completed else 0, task_id),
            )
            conn.commit()

    def delete_task(self, task_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
