from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Body, HTTPException

from app.schemas import (
    EvidenceModel,
    OrchestrationRequest,
    OrchestrationResponse,
    TaskEventModel,
    TaskModel,
)
from app.services.orchestrator import run_sync

router = APIRouter(prefix="/orchestrations", tags=["orchestrations"])


def _serialize(response) -> OrchestrationResponse:
    return OrchestrationResponse(
        runbook_name=response.runbook_name,
        started_at=response.started_at,
        completed_at=response.completed_at,
        context=response.context,
        tasks=[
            TaskModel(
                id=task.id,
                name=task.name,
                description=task.description,
                owner=task.owner,
                role=task.role,
                tags=task.tags,
                depends_on=task.depends_on,
                sla_hours=task.sla_hours,
                status=task.status.value,
                artifacts=[
                    EvidenceModel(
                        id=evidence.id,
                        title=evidence.title,
                        uri=evidence.uri,
                        mime_type=evidence.mime_type,
                        metadata=evidence.metadata,
                    )
                    for evidence in task.artifacts
                ],
            )
            for task in response.tasks.values()
        ],
        events=[
            TaskEventModel(
                type=event.type.value,
                task_id=event.task_id,
                timestamp=event.timestamp,
                message=event.message,
                payload=event.payload,
            )
            for event in response.events
        ],
    )


@router.post("/run", response_model=OrchestrationResponse)
def run_orchestration(
    request: OrchestrationRequest | None = Body(default=None),
) -> OrchestrationResponse:
    playbook_path = request.playbook_path if request else None
    # Swagger auto-populates "string" as default; treat it as unset
    if playbook_path in {None, "", "string"}:
        playbook = None
    else:
        playbook = Path(playbook_path)
        if not playbook.exists():
            raise HTTPException(status_code=404, detail="Playbook not found")
    state = run_sync(playbook)
    return _serialize(state)
