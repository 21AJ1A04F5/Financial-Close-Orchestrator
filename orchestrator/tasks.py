from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import yaml

from .state import Task, TaskStatus


@dataclass
class TaskTemplate:
    id: str
    name: str
    description: str
    owner: str
    role: str
    tags: List[str]
    depends_on: List[str]
    sla_hours: int

    @classmethod
    def from_dict(cls, payload: Dict) -> "TaskTemplate":
        return cls(
            id=payload["id"],
            name=payload["name"],
            description=payload.get("description", ""),
            owner=payload.get("owner", payload.get("role", "Unknown")),
            role=payload.get("role", "Controller"),
            tags=payload.get("tags", []),
            depends_on=payload.get("depends_on", []),
            sla_hours=int(payload.get("sla_hours", 4)),
        )

    def instantiate(self) -> Task:
        return Task(
            id=self.id,
            name=self.name,
            description=self.description,
            owner=self.owner,
            role=self.role,
            tags=self.tags,
            depends_on=self.depends_on,
            sla_hours=self.sla_hours,
            status=TaskStatus.PENDING,
        )


def load_playbook(playbook_path: Path) -> Dict[str, Task]:
    data = yaml.safe_load(playbook_path.read_text(encoding="utf-8"))
    tasks = data.get("tasks", [])
    instances: Dict[str, Task] = {}
    for task_payload in tasks:
        template = TaskTemplate.from_dict(task_payload)
        instances[template.id] = template.instantiate()
    return instances


def load_meta(playbook_path: Path) -> Dict:
    data = yaml.safe_load(playbook_path.read_text(encoding="utf-8"))
    return data.get("meta", {})
