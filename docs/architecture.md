# Architecture Deep Dive

## Agent Mesh
| Agent | Role | Responsibilities | Sample Evidence |
|-------|------|------------------|-----------------|
| ConnectorAgent | connector | Pull ledgers, bank feeds, populate cache | CSV snapshots in `.artifacts/` |
| ValidationAgent | validation | Variance rules, anomaly signals | `variance_report` |
| ReconciliationAgent | reconciliation | Bank + intercompany reconciliations | `bank_recon`, `intercompany` |
| NarrativeAgent | narrative | Executive summary, risk narration | `narrative` |
| PlannerAgent | planner | Checklist packaging, readiness heatmap | `checklist` |

Agents share an in-memory cache + artifact locker to keep run deterministic and auditable.

## Execution Engine
1. Parse YAML playbook into `Task` graph.
2. Evaluate dependencies and mark READY tasks.
3. Dispatch to role-based agents asynchronously.
4. Persist `TaskEvent` stream for UI/CLI and auditors.
5. Surface insights via `state.context` for downstream consumers.

![architecture](https://dummyimage.com/800x260/0f172a/ffffff&text=Planner+%E2%86%92+Agents+%E2%86%92+Artifacts)

## Extensibility
- Plug additional agents (e.g., accrual predictor) by registering `roles`.
- Replace CSV connectors with live adapters (NetSuite, Workday, SAP, Snowflake).
- Swap event loop with Temporal or Prefect for distributed runs.
- Gemini narratives: set `GEMINI_API_KEY` and let the `NarrativeAgent` call Google Generative AI for polished controller summaries.
