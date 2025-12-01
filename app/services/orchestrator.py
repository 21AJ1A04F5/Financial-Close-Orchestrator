from __future__ import annotations

import asyncio
from datetime import datetime
from pathlib import Path

from orchestrator.engine import run_playbook
from orchestrator.state import OrchestrationState
from orchestrator.tasks import load_meta, load_playbook
from .agents import default_agents

DEFAULT_PLAYBOOK = Path("orchestrator/playbooks/month_end_close.yaml")


async def run_close_orchestration(playbook_path: Path | None = None) -> OrchestrationState:
    playbook = playbook_path or DEFAULT_PLAYBOOK
    tasks = load_playbook(playbook)
    meta = load_meta(playbook)
    state = OrchestrationState(
        runbook_name=meta.get("name", "close"),
        tasks=tasks,
        context={"period": meta.get("period", datetime.utcnow().strftime("%Y-%m"))},
    )
    agents = default_agents()
    return await run_playbook(state, agents)


def run_sync(playbook_path: Path | None = None) -> OrchestrationState:
    return asyncio.run(run_close_orchestration(playbook_path))
