# Financial Close Orchestrator

An agentic platform that automates the month-end close process by coordinating systems, validating figures, performing reconciliations, and producing a close checklist with audit-ready evidence.

## Highlights
- **Multi-agent brain**: Planner, Validation, Reconciliation, and Narrative agents collaborate via an event-driven orchestrator.
- **Connect-anything fabric**: Connector layer abstracts ERPs, bank feeds, HRIS, and BI systems while providing synthetic demo data for juries.
- **Autonomous close runbook**: Dependency graph aware planner expands reusable playbooks into executable task graphs with guardrails.
- **AI-native insights**: Agents attach human-readable rationales, variance explanations, and recommended fixes for every exception.
- **Compliance-first**: Audit trail, policy guard, and evidence locker are produced alongside the checklist.

## Repository Map
```
├── app/                  # FastAPI service exposing orchestrations and live status
│   ├── main.py           # API entrypoint
│   ├── config.py         # Settings and feature flags
│   ├── schemas.py        # Pydantic models for API IO
│   └── services/
│       ├── agents.py     # Agent implementations
│       ├── connectors.py # ERP/bank/sub-ledger adapters and demo data
│       └── orchestrator.py # Service facade that drives scenarios
├── orchestrator/
│   ├── engine.py         # Event-driven execution engine
│   ├── state.py          # Core domain models: tasks, events, artifacts
│   ├── tasks.py          # Playbook primitives & generators
│   └── playbooks/
│       └── month_end_close.yaml # Sample close runbook
├── docs/
│   └── architecture.md   # Deep dive for judges
├── data/
│   ├── sample_ledgers.csv
│   └── sample_bank.csv
├── scripts/
│   └── run_orchestrator.py # CLI scenario runner
├── tests/
│   └── test_engine.py    # Safety rails for orchestration logic
├── pyproject.toml
└── README.md
```

## Quickstart
1. **Install**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # or source .venv/bin/activate on macOS/Linux
   pip install -r requirements.txt
   ```
   > Gemini support requires setting `GEMINI_API_KEY` in your environment.

2. **Seed sample data** (already included under `data/`).

3. **Run API**
   ```bash
   uvicorn app.main:app --reload
   ```
   - Landing dashboard: http://localhost:8000/ui  
   - Interactive API: http://localhost:8000/docs

4. **Run CLI demo**
   ```bash
   python scripts/run_orchestrator.py
   ```
   The CLI streams each agent action, risk flag, and final checklist summary.

## Demo Narrative
1. Planner ingests `month_end_close.yaml`, builds dependency graph, assigns SLAs.
2. Connectors fetch ledger/bank snapshots and attach evidence artifacts.
3. Validation agent runs rule packs (flux variances, intercompany, accrual drift) and escalates anomalies.
4. Reconciliation agent auto-prepares bank and intercompany reconciliations with tick-marks.
5. Narrative agent produces a controller-ready close pack and pushes to the API/UI layer.

## Next Ideas
- Plug LLM reasoning (OpenAI, Gemini) via `agents.AgentContext.run_llm_tool()`
- Extend Gemini narratives with scenario-specific prompts or risk scoring
- Add Temporal or Prefect for distributed execution
- Extend UI with timeline heatmaps and chat-based co-pilot
- Stream outputs to Slack/Teams with `/close-status` command

Ready to impress the jury: autonomous finance copilots in action.
