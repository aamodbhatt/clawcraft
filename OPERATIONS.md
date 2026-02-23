# Operations Runbook

## Core Commands
- `make up`: build + start stack
- `make down`: stop stack
- `make logs`: stream logs
- `make test`: run API tests
- `cc status`: platform health check

## Health Endpoints
- `/healthz` liveness
- `/readyz` readiness
- `/metrics` app counters

## Incident Handling
1. Enable kill switch on affected agent.
2. Inspect `/api/audit/logs` and `/api/audit/replay/{run_id}`.
3. Rotate impacted secrets.
4. Patch and redeploy.
5. Record incident notes and preventive controls.

## Backup and Recovery
- Postgres: daily logical backups + PITR if managed DB supports it.
- Redis: snapshot persistence for queue/rate state.
- Secrets: store encryption key in cloud secret manager.

## Testing Strategy
- Unit tests for plugin loading, permissions, and run control.
- Integration tests for create-agent -> run-task -> activity flow.
- Security tests for permission bypass and rate-limit behavior.
- Load tests for queue depth and API latency under concurrency.
