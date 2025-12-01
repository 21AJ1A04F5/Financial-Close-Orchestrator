from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Dict, Iterable, Protocol

from .state import EventType, OrchestrationState, Task, TaskEvent, TaskStatus


class Agent(Protocol):
    name: str
    roles: Iterable[str]

    async def handle_task(self, task: Task, state: OrchestrationState) -> None:
        ...


class OrchestratorEngine:
    def __init__(self, state: OrchestrationState, agents: Iterable[Agent]):
        self.state = state
        self.agent_registry: Dict[str, Agent] = {}
        for agent in agents:
            for role in agent.roles:
                self.agent_registry.setdefault(role.lower(), agent)

    def _ready_tasks(self) -> Iterable[Task]:
        for task in self.state.tasks.values():
            if task.status == TaskStatus.PENDING:
                blockers = [self.state.tasks[dep].status for dep in task.depends_on]
                if all(status == TaskStatus.COMPLETED for status in blockers):
                    task.status = TaskStatus.READY
                    event = TaskEvent(
                        type=EventType.TASK_READY,
                        task_id=task.id,
                        timestamp=datetime.utcnow(),
                        message=f"Task {task.id} is ready",
                    )
                    self.state.record_event(event)
                    yield task

    async def _dispatch(self, task: Task) -> None:
        agent = self.agent_registry.get(task.role.lower())
        if not agent:
            task.status = TaskStatus.BLOCKED
            self.state.record_event(
                TaskEvent(
                    type=EventType.TASK_FAILED,
                    task_id=task.id,
                    timestamp=datetime.utcnow(),
                    message=f"No agent registered for role {task.role}",
                )
            )
            return

        task.status = TaskStatus.IN_PROGRESS
        self.state.record_event(
            TaskEvent(
                type=EventType.TASK_STARTED,
                task_id=task.id,
                timestamp=datetime.utcnow(),
                message=f"{agent.name} started {task.id}",
            )
        )
        try:
            await agent.handle_task(task, self.state)
            task.status = TaskStatus.COMPLETED
            self.state.record_event(
                TaskEvent(
                    type=EventType.TASK_COMPLETED,
                    task_id=task.id,
                    timestamp=datetime.utcnow(),
                    message=f"{agent.name} completed {task.id}",
                )
            )
        except Exception as exc:  # noqa: BLE001
            task.status = TaskStatus.FAILED
            self.state.record_event(
                TaskEvent(
                    type=EventType.TASK_FAILED,
                    task_id=task.id,
                    timestamp=datetime.utcnow(),
                    message=f"{agent.name} failed {task.id}: {exc}",
                )
            )

    async def run(self) -> OrchestrationState:
        pending_tasks = True
        while pending_tasks:
            ready_batch = list(self._ready_tasks())
            if not ready_batch:
                pending = [task for task in self.state.tasks.values() if task.status in {TaskStatus.PENDING, TaskStatus.READY, TaskStatus.IN_PROGRESS}]
                if not pending:
                    break
                await asyncio.sleep(0.05)
                continue
            await asyncio.gather(*(self._dispatch(task) for task in ready_batch))
            pending_tasks = any(task.status in {TaskStatus.PENDING, TaskStatus.READY, TaskStatus.IN_PROGRESS} for task in self.state.tasks.values())
        self.state.completed_at = datetime.utcnow()
        return self.state


async def run_playbook(state: OrchestrationState, agents: Iterable[Agent]) -> OrchestrationState:
    engine = OrchestratorEngine(state, agents)
    return await engine.run()
