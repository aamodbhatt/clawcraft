# Clawcraft

<p align="center">
  <img src="docs/assets/claw-mascot.svg" alt="Clawcraft mascot" width="92" />
</p>

<p align="center">
  <strong>Install AI workers that run real weekly operations for your team.</strong>
</p>

<p align="center">
  Content Ops is live today. SEO Ops and Founder Dev are staged next.
</p>

<p align="center">
  <img alt="API Health" src="https://img.shields.io/badge/API%20health-pass-brightgreen" />
  <img alt="Status" src="https://img.shields.io/badge/status-pre--launch-0ea5e9" />
  <img alt="API" src="https://img.shields.io/badge/backend-FastAPI-0ea5e9" />
  <img alt="Web" src="https://img.shields.io/badge/frontend-Next.js-111827" />
  <img alt="License" src="https://img.shields.io/badge/license-MIT-16a34a" />
</p>

---

## What Clawcraft Is
Clawcraft packages autonomous AI agents into installable digital employees called **Claws**.

Instead of wiring prompts, tools, queues, memory, and permissions manually, users pick a role and click run.

### Live now: Content Ops Claw
- Ingests trends from curated RSS + social source adapters
- Ranks trends and drafts weekly assets in your brand voice
- Queues scheduled posts and delivers summaries to connected channels
- Shows every step in a live activity timeline with audit-friendly logs

### Next in pipeline
- SEO Ops Claw (coming soon)
- Founder Dev Claw (coming soon)

---

## Who It’s For
- Creators and creator operators
- Boutique agencies running multiple content calendars
- Solo founders who need consistent top-of-funnel output

---

## Core Product Promise
**A calm, observable digital worker experience:**
- Outcome-first setup in under 60 seconds
- One primary action per screen
- Safety defaults: dry-run, approvals, kill switch
- Clear visibility: timeline, summaries, logs, metrics

---

## Product Flow (Current App)
1. **Onboarding** (`/onboarding`)
2. **Home** (`/`)
3. **Results** (`/results`)
4. **Schedule** (`/schedule`)
5. **Settings** (`/settings`)
6. **Logs** (`/logs`)

Each screen answers: **what should I do next?**

---

## Product Walkthrough
1. Install your first worker from **Onboarding**
2. Run weekly generation from **Home**
3. Edit and approve assets in **Results**
4. Validate schedule and delivery in **Schedule**
5. Review execution trace in **Logs**

---

## Feature Snapshot
### Content pipeline
- Curated RSS ingestion + social source adapters
- Signal normalization and trend scoring
- Weekly plan generation (post + newsletter + short script templates)

### Brand voice
- Presets + sliders + phrase anchors
- Persistent profile per agent
- Applied across generated assets

### Review and scheduling
- Inline editing + preview mode
- Batch actions: regenerate selected, approve selected/all
- Queue view with status labels (`scheduled`, `pending`, `sent`)

### Trust and safety
- Permission profile controls
- Dry-run and approval modes
- Kill switch
- Audit logs + metrics endpoint

---

## Architecture
```mermaid
flowchart LR
  U[User] --> W[Next.js Web App]
  U --> C[cc CLI]
  W --> A[FastAPI API]
  C --> A
  A --> P[(Postgres)]
  A --> R[(Redis)]
  A --> CL[Claw Plugins]
  A --> RT[Runtime + Guardrails]
```

---

## API Trust Endpoints
- Health: `GET /healthz`
- Readiness: `GET /readyz`
- Metrics: `GET /metrics`
- Activity stream: `GET /api/activity/{agent_id}/stream`
- Audit logs: `GET /api/audit/logs`

---

## Quickstart
### Prerequisites
- Docker + Docker Compose v2
- Node.js 20+
- Python 3.11+

### One-command install
```bash
bash scripts/install.sh
```

### Optional: enable OpenRouter (better draft quality)
Add this to your local `.env`:
```bash
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODEL=openai/gpt-oss-120b:free
OPENROUTER_FALLBACK_MODEL=qwen/qwen3-next-80b-a3b-instruct:free
```

What it improves:
- weekly draft enhancement for posts/newsletters/scripts
- stronger chat rewrites
- higher-quality hook generation

### Deployment URLs
- Web app: `to be deployed`
- API: `to be deployed`

---

## Screens and Assets
- Onboarding placeholder: `docs/assets/onboarding-placeholder.svg`
- Home placeholder: `docs/assets/home-placeholder.svg`
- Results placeholder: `docs/assets/results-placeholder.svg`
- Schedule placeholder: `docs/assets/schedule-placeholder.svg`
- Settings placeholder: `docs/assets/settings-placeholder.svg`
- Logs placeholder: `docs/assets/logs-placeholder.svg`
- Product walkthrough placeholder: `docs/assets/walkthrough-placeholder.svg`

---

## Repository Structure
```text
.
├── apps/
│   ├── api/
│   └── web/
├── cli/
├── claws/
├── docs/
├── infra/
└── scripts/
```

---

## Testing
```bash
cd apps/api && pytest
cd apps/web && npm run build
```

---

## Security Summary
- Least-privilege permissions per agent
- Dry-run + approvals + kill switch
- Budget caps and rate limiting
- Audit logging and action traceability
