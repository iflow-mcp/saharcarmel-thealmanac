"""Task queue implementation using SQLite."""
import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
from uuid import UUID

from almanac.tasks.models import Task, TaskStatus

logger = logging.getLogger(__name__)


class TaskQueue:
    """SQLite-backed task queue."""

    def __init__(self, db_path: Optional[Path] = None):
        """Initialize the task queue.
        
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
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    type TEXT NOT NULL,
                    params TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    progress REAL DEFAULT 0.0,
                    message TEXT DEFAULT '',
                    result_id TEXT
                )
            """)
            conn.commit()

    async def create_task(self, task_type: str, params: Dict[str, Any]) -> UUID:
        """Create a new task.
        
        Args:
            task_type: Type of task to create
            params: Parameters for the task
            
        Returns:
            UUID of the created task
        """
        task = Task.create(task_type, params)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO tasks (
                    id, type, params, status, created_at, updated_at, 
                    progress, message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(task.id),
                    task.type,
                    json.dumps(task.params),
                    task.status.value,
                    task.created_at.isoformat(),
                    task.updated_at.isoformat(),
                    task.progress,
                    task.message
                )
            )
            conn.commit()
        
        logger.info(f"Created task {task.id} of type {task_type}")
        return task.id

    async def get_next_task(self) -> Optional[Task]:
        """Get the next pending task.
        
        Returns:
            The next task to process, or None if no tasks are pending
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT id, type, params, status, created_at, updated_at,
                       progress, message, result_id
                FROM tasks
                WHERE status = ?
                ORDER BY created_at ASC
                LIMIT 1
                """,
                (TaskStatus.PENDING.value,)
            )
            row = cursor.fetchone()
            
            if not row:
                return None
            
            return Task(
                id=UUID(row[0]),
                type=row[1],
                params=json.loads(row[2]),
                status=TaskStatus(row[3]),
                created_at=datetime.fromisoformat(row[4]),
                updated_at=datetime.fromisoformat(row[5]),
                progress=row[6],
                message=row[7],
                result_id=UUID(row[8]) if row[8] else None
            )

    async def update_task(
        self,
        task_id: UUID,
        status: Optional[TaskStatus] = None,
        progress: Optional[float] = None,
        message: Optional[str] = None,
        result_id: Optional[UUID] = None
    ):
        """Update a task's status and progress.
        
        Args:
            task_id: ID of task to update
            status: New task status
            progress: New progress value (0-100)
            message: New status message
            result_id: ID of task result if completed
        """
        updates = []
        params = []
        
        if status:
            updates.append("status = ?")
            params.append(status.value)
        
        if progress is not None:
            updates.append("progress = ?")
            params.append(progress)
        
        if message is not None:
            updates.append("message = ?")
            params.append(message)
        
        if result_id is not None:
            updates.append("result_id = ?")
            params.append(str(result_id))
        
        if not updates:
            return
        
        updates.append("updated_at = ?")
        params.append(datetime.utcnow().isoformat())
        params.append(str(task_id))
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                f"""
                UPDATE tasks
                SET {', '.join(updates)}
                WHERE id = ?
                """,
                params
            )
            conn.commit()
        
        logger.info(
            f"Updated task {task_id}: "
            f"status={status}, progress={progress}, message={message}"
        )

    async def get_task(self, task_id: UUID) -> Optional[Task]:
        """Get a task by ID.
        
        Args:
            task_id: ID of task to retrieve
            
        Returns:
            The task if found, None otherwise
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT id, type, params, status, created_at, updated_at,
                       progress, message, result_id
                FROM tasks
                WHERE id = ?
                """,
                (str(task_id),)
            )
            row = cursor.fetchone()
            
            if not row:
                return None
            
            return Task(
                id=UUID(row[0]),
                type=row[1],
                params=json.loads(row[2]),
                status=TaskStatus(row[3]),
                created_at=datetime.fromisoformat(row[4]),
                updated_at=datetime.fromisoformat(row[5]),
                progress=row[6],
                message=row[7],
                result_id=UUID(row[8]) if row[8] else None
            )
