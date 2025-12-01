from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional


class TaskStatus(str, Enum):
    PENDING = "pending"
    READY = "ready"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    FAILED = "failed"


class EventType(str, Enum):
    TASK_READY = "task_ready"
    TASK_STARTED = "task_started"
    TASK_COMPLETED = "task_completed"
    TASK_FAILED = "task_failed"
    ANOMALY_RAISED = "anomaly_raised"
    CHECKPOINT = "checkpoint"


@dataclass
class Evidence:
    id: str
    title: str
    uri: str
    mime_type: str = "text/plain"
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass
class TaskEvent:
    type: EventType
    task_id: str
    timestamp: datetime
    message: str
    payload: Dict[str, str] = field(default_factory=dict)


@dataclass
class Task:
    id: str
    name: str
    description: str
    owner: str
    role: str
    tags: List[str]
    depends_on: List[str]
    sla_hours: int
    status: TaskStatus = TaskStatus.PENDING
    artifacts: List[Evidence] = field(default_factory=list)
    history: List[TaskEvent] = field(default_factory=list)
    eta_hour: Optional[int] = None

    def add_event(self, event: TaskEvent) -> None:
        self.history.append(event)


@dataclass
class OrchestrationState:
    runbook_name: str
    tasks: Dict[str, Task]
    events: List[TaskEvent] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    context: Dict[str, str] = field(default_factory=dict)

    def record_event(self, event: TaskEvent) -> None:
        self.events.append(event)
        task = self.tasks.get(event.task_id)
        if task:
            task.add_event(event)

    def tasks_by_status(self, status: TaskStatus) -> List[Task]:
        return [task for task in self.tasks.values() if task.status == status]


@dataclass
class AgentInsight:
    agent: str
    task_id: str
    level: str
    summary: str
    detail: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
