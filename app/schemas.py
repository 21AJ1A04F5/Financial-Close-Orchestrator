from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel


class EvidenceModel(BaseModel):
    id: str
    title: str
    uri: str
    mime_type: str
    metadata: Dict[str, str] | None = None


class TaskEventModel(BaseModel):
    type: str
    task_id: str
    timestamp: datetime
    message: str
    payload: Dict[str, str] | None = None


class TaskModel(BaseModel):
    id: str
    name: str
    description: str
    owner: str
    role: str
    tags: List[str]
    depends_on: List[str]
    sla_hours: int
    status: str
    artifacts: List[EvidenceModel]


class OrchestrationResponse(BaseModel):
    runbook_name: str
    started_at: datetime
    completed_at: Optional[datetime]
    context: Dict[str, str]
    tasks: List[TaskModel]
    events: List[TaskEventModel]


class OrchestrationRequest(BaseModel):
    playbook_path: Optional[str] = None
