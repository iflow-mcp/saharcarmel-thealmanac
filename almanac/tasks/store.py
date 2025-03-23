"""Task result storage implementation."""
import logging
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from uuid import UUID

from almanac.tasks.models import TaskResult

logger = logging.getLogger(__name__)


class TaskStore:
    """SQLite-backed task result store."""

    def __init__(self, db_path: Optional[Path] = None):
        """Initialize the task store.
        
        Args:
            db_path: Path to SQLite database file. If None, uses 'tasks.db'
                in the current directory.
        """
        self.db_path = db_path or Path("tasks.db")
        self._init_db()

    def _init_db(self):
        """Initialize the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS task_results (
                    id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    content TEXT NOT NULL,
                    error TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (task_id) REFERENCES tasks(id)
                )
            """)
            conn.commit()

    async def store_result(
        self, task_id: UUID, content: str, error: Optional[str] = None
    ) -> UUID:
        """Store a task result.
        
        Args:
            task_id: ID of the task this result is for
            content: Result content
            error: Optional error message if task failed
            
        Returns:
            UUID of the stored result
        """
        result = TaskResult.create(task_id, content, error)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO task_results (
                    id, task_id, content, error, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(result.id),
                    str(result.task_id),
                    result.content,
                    result.error,
                    result.created_at.isoformat()
                )
            )
            conn.commit()
        
        logger.info(f"Stored result {result.id} for task {task_id}")
        return result.id

    async def get_result(self, task_id: UUID) -> Optional[TaskResult]:
        """Get the result for a task.
        
        Args:
            task_id: ID of the task to get result for
            
        Returns:
            The task result if found, None otherwise
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT id, task_id, content, error, created_at
                FROM task_results
                WHERE task_id = ?
                """,
                (str(task_id),)
            )
            row = cursor.fetchone()
            
            if not row:
                return None
            
            return TaskResult(
                id=UUID(row[0]),
                task_id=UUID(row[1]),
                content=row[2],
                error=row[3],
                created_at=datetime.fromisoformat(row[4])
            )

    async def cleanup_old_results(self, days: int = 7):
        """Remove results older than the specified number of days.
        
        Args:
            days: Number of days to keep results for
        """
        cutoff = (
            datetime.utcnow() - timedelta(days=days)
        ).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                DELETE FROM task_results
                WHERE created_at < ?
                """,
                (cutoff,)
            )
            conn.commit()
            
            logger.info(
                f"Cleaned up {cursor.rowcount} results older than {days} days"
            )
