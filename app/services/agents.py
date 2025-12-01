from __future__ import annotations

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Iterable, List

import pandas as pd

from app.config import get_settings
from app.services.llm import build_llm_client
from orchestrator.state import Evidence, EventType, OrchestrationState, Task, TaskEvent
from .connectors import (
    BankConnector,
    LedgerConnector,
    detect_variances,
    reconcile_bank,
    tie_out_intercompany,
)

settings = get_settings()


class AgentContext:
    def __init__(self) -> None:
        self.ledger_connector = LedgerConnector()
        self.bank_connector = BankConnector()
        self.cache: dict[str, pd.DataFrame] = {}
        Path(settings.evidence_root).mkdir(parents=True, exist_ok=True)
        self.llm = build_llm_client()

    def attach_dataframe(self, task: Task, name: str, frame: pd.DataFrame) -> None:
        file_path = Path(settings.evidence_root) / f"{task.id}_{name}.csv"
        frame.to_csv(file_path, index=False)
        task.artifacts.append(
            Evidence(
                id=f"{task.id}-{name}",
                title=f"{task.name} - {name}",
                uri=str(file_path),
                mime_type="text/csv",
            )
        )

    def attach_text(self, task: Task, name: str, content: str) -> None:
        file_path = Path(settings.evidence_root) / f"{task.id}_{name}.txt"
        file_path.write_text(content, encoding="utf-8")
        task.artifacts.append(
            Evidence(
                id=f"{task.id}-{name}",
                title=f"{task.name} - {name}",
                uri=str(file_path),
            )
        )

    def generate_narrative(self, context: dict[str, str]) -> str:
        base_summary = (
            f"Close insights: {context.get('variance_count', '0')} variances, "
            f"unresolved bank items {context.get('unresolved_bank', '0')}, "
            f"intercompany status {context.get('interco_status', 'balanced')}"
        )
        if not self.llm:
            return base_summary
        prompt = (
            "You are a world-class controller assistant. Produce a concise narrative (<120 words) "
            "highlighting close status, risks, and recommended actions. "
            f"Context: {context}. Use professional finance tone."
        )
        try:
            return self.llm.summarize(prompt)
        except Exception as exc:  # noqa: BLE001
            return f"{base_summary} (LLM fallback: {exc})"


class BaseAgent:
    name: str
    roles: Iterable[str]

    def __init__(self, context: AgentContext):
        self.context = context

    async def handle_task(self, task: Task, state: OrchestrationState) -> None:  # noqa: D401
        raise NotImplementedError


class ConnectorAgent(BaseAgent):
    name = "ConnectorAgent"
    roles = ["connector"]

    async def handle_task(self, task: Task, state: OrchestrationState) -> None:
        await asyncio.sleep(0)
        if task.id == "import_gl":
            trial_balance = self.context.ledger_connector.fetch_trial_balance()
            self.context.cache["trial_balance"] = trial_balance
            self.context.attach_dataframe(task, "trial_balance", trial_balance)
            state.context["trial_balance_rows"] = str(len(trial_balance))
        elif task.id == "ingest_bank":
            statements = self.context.bank_connector.fetch_statements()
            self.context.cache["bank_statements"] = statements
            self.context.attach_dataframe(task, "bank_statements", statements)
            state.context["bank_accounts"] = ",".join(statements["account"].tolist())
        else:
            self.context.attach_text(task, "log", "Connector executed with no-op")


class ValidationAgent(BaseAgent):
    name = "ValidationAgent"
    roles = ["validation"]

    async def handle_task(self, task: Task, state: OrchestrationState) -> None:
        await asyncio.sleep(0)
        trial_balance = self.context.cache.get("trial_balance") or self.context.ledger_connector.fetch_trial_balance()
        variances = detect_variances(trial_balance)
        summary_lines = [
            f"Account {item['account']} delta {item['delta_pct']}% (current {item['current']}, prior {item['prior']})"
            for item in variances
        ]
        content = "\n".join(summary_lines) or "No material variances detected"
        self.context.attach_text(task, "variance_report", content)
        if variances:
            state.record_event(
                TaskEvent(
                    type=EventType.ANOMALY_RAISED,
                    task_id=task.id,
                    timestamp=datetime.utcnow(),
                    message=f"{len(variances)} variances exceed threshold",
                )
            )
            state.context["variance_count"] = str(len(variances))


class ReconciliationAgent(BaseAgent):
    name = "ReconciliationAgent"
    roles = ["reconciliation"]

    async def handle_task(self, task: Task, state: OrchestrationState) -> None:
        await asyncio.sleep(0)
        if task.id == "bank_reconciliation":
            statements = self.context.cache.get("bank_statements") or self.context.bank_connector.fetch_statements()
            output = reconcile_bank(statements)
            self.context.attach_text(task, "bank_recon", str(output))
            state.context["unresolved_bank"] = str(output["unresolved_count"])
        elif task.id == "intercompany_tieout":
            trial_balance = self.context.cache.get("trial_balance") or self.context.ledger_connector.fetch_trial_balance()
            report = tie_out_intercompany(trial_balance)
            self.context.attach_text(task, "intercompany", str(report))
            state.context["interco_status"] = report["status"]
        else:
            self.context.attach_text(task, "recon", "Performed reconciliation")


class NarrativeAgent(BaseAgent):
    name = "NarrativeAgent"
    roles = ["narrative"]

    async def handle_task(self, task: Task, state: OrchestrationState) -> None:
        await asyncio.sleep(0)
        summary = self.context.generate_narrative(state.context)
        self.context.attach_text(task, "narrative", summary)
        state.context["narrative"] = summary


class PlannerAgent(BaseAgent):
    name = "PlannerAgent"
    roles = ["planner"]

    async def handle_task(self, task: Task, state: OrchestrationState) -> None:
        await asyncio.sleep(0)
        checklist_lines: List[str] = []
        for task_id, t in state.tasks.items():
            checklist_lines.append(f"[{t.status.value.upper():<11}] {task_id} - {t.name}")
        body = "\n".join(checklist_lines)
        self.context.attach_text(task, "checklist", body)
        state.context["checklist"] = body


def default_agents() -> List[BaseAgent]:
    ctx = AgentContext()
    return [
        ConnectorAgent(ctx),
        ValidationAgent(ctx),
        ReconciliationAgent(ctx),
        NarrativeAgent(ctx),
        PlannerAgent(ctx),
    ]
