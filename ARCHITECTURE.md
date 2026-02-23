# Clawcraft Architecture

## System Components
- **Web App (Next.js + Tailwind + Framer Motion)**: dashboard, setup wizard, chat control surface, logs/billing views.
- **API (FastAPI)**: agent orchestration, plugin runtime wrapper, integrations, billing, audit, and safety controls.
- **Data Plane**:
  - Postgres: persistent entities (agents, runs, approvals, schedules, integrations, billing usage, audit logs, secrets metadata)
  - Redis: queue state and rate limiting counters
- **Plugin Layer (`claws/*`)**: per-claw system prompt, permission profile, memory schema, schedules, UI config, workflows.
- **Execution Layer**: runtime wrapper for Clawbot/OpenClaw in sandboxed containers (full container execution can be swapped in behind `runtime_service`).

## Data Flow
1. User creates agent from setup wizard.
2. API loads claw package from plugin registry and persists agent with default schedules.
3. User or schedule triggers run.
4. Guardrails apply:
   - rate limit,
   - budget cap,
   - permission policy,
   - dry-run/approval checks,
   - kill switch gate.
5. Runtime executes task workflow and emits activity events.
6. Results, usage meter, and audit trail persist in Postgres.
7. Web dashboard receives activity stream via SSE and shows status/logs/replay.

## Guardrail Pipeline
1. Authenticate actor (`X-User-Id` in MVP).
2. Check agent ownership.
3. Check kill switch.
4. Enforce per-minute run limits.
5. Estimate usage cost and compare with budget cap.
6. Enforce permission profile for requested action.
7. If action is destructive:
   - in dry-run: simulate
   - in approval mode: enqueue approval request

## Scalability Strategy (v1 -> v2)
- Move run execution from in-process background tasks to dedicated worker pool.
- Replace in-memory activity fallback with Redis streams.
- Add pgvector for semantic memory retrieval.
- Add horizontal autoscaling based on queue depth and run latency.
- Partition audit and usage tables by month for long-term retention.
