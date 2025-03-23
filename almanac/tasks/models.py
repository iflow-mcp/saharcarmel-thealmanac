"""Data models for task management."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional
from uuid import UUID, uuid4


class TaskStatus(Enum):
    """Possible states for a task."""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass
class Task:
    """Represents a background task."""
    id: UUID
    type: str
    params: Dict[str, Any]
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
    progress: float = 0.0
    message: str = ""
    result_id: Optional[UUID] = None

    @classmethod
    def create(cls, task_type: str, params: Dict[str, Any]) -> "Task":
        """Create a new task."""
        now = datetime.utcnow()
        return cls(
            id=uuid4(),
            type=task_type,
            params=params,
            status=TaskStatus.PENDING,
            created_at=now,
            updated_at=now
        )


@dataclass
class TaskResult:
    """Represents the result of a completed task."""
    id: UUID
    task_id: UUID
    content: str
    error: Optional[str] = None
    created_at: datetime = datetime.utcnow()

    @classmethod
    def create(
        cls, task_id: UUID, content: str, error: Optional[str] = None
    ) -> "TaskResult":
        """Create a new task result."""
        return cls(
            id=uuid4(),
            task_id=task_id,
            content=content,
            error=error
        )
