# Clawcraft Agents Guide

## What is an Agent?
An agent is a user-owned runtime instance of a Claw plugin with:
- identity + ownership,
- permission profile,
- safety controls,
- memory profile,
- schedule.

## Agent Lifecycle
1. Create from plugin (`POST /api/agents`).
2. Configure permissions and budget (`PATCH /api/agents/{id}/permissions`).
3. Trigger task run (`POST /api/agents/{id}/run`).
4. Review activity/audit logs.
5. Resolve approvals when required.
6. Enable kill switch if suspicious behavior detected.

## Agent States
- `idle`
- `running`
- `killed`

## Safety Defaults
- dry-run: `true`
- approval-mode: `true`
- budget cap: `$150` unless overridden
