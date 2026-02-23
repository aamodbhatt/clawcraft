# IMPLEMENTATION.md

## Purpose
This document preserves the current implementation state of Clawcraft so future contributors can quickly understand what is live, what is stubbed, and what to build next without re-discovering context.

## Current Product State
- Status: Content Ops Claw polished demo is end-to-end functional.
- Objective served: public demo + early paid onboarding readiness.
- Scope level: production-leaning MVP with deterministic demo behavior.

## Monorepo Layout
- Backend API: `/Users/aamodbhatt/Desktop/ClawCraft/apps/api`
- Frontend web: `/Users/aamodbhatt/Desktop/ClawCraft/apps/web`
- CLI: `/Users/aamodbhatt/Desktop/ClawCraft/cli`
- Claw packages: `/Users/aamodbhatt/Desktop/ClawCraft/claws`
- Scripts: `/Users/aamodbhatt/Desktop/ClawCraft/scripts`
- Infra configs: `/Users/aamodbhatt/Desktop/ClawCraft/infra`

## Content Ops Demo Flow (Live)
1. User clicks `Try the Demo`.
2. API creates or reuses demo-mode Content Ops agent.
3. API runs `generate-week` task synchronously for deterministic first-run UX.
4. Runtime pipeline stages emit activity events:
   - scraping sources
   - detecting/scoring trends
   - drafting weekly assets
   - scheduling posts
   - sending weekly summary (demo inbox)
5. UI displays outputs:
   - run history + human summary
   - scheduled posts preview
   - demo inbox messages
   - "What the agent just did"

## Data Pipeline (Content Ops)
- Curated RSS feeds are fetched live when available.
- Demo social signals come from static JSON file.
- Signals are normalized to a shared schema.
- Trend scores use source weighting + engagement transformation.
- Weekly plan is generated deterministically from ranked trends and brand voice profile.

Primary file:
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/api/app/services/content_ops_pipeline.py`

Demo source file:
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/api/app/data/content_ops_demo_sources.json`

## Persistence Added for Demo Realism
New tables in SQLAlchemy model:
- `brand_voice_profiles`
- `scheduled_posts`
- `demo_inbox_messages`

File:
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/api/app/models/entities.py`

## Key API Endpoints
- Health: `GET /healthz`
- Ready: `GET /readyz`
- Metrics: `GET /metrics`
- Demo bootstrap: `POST /api/demo/try`
- Brand voice:
  - `GET /api/brand-voice/{agent_id}`
  - `PUT /api/brand-voice/{agent_id}`
- Scheduled posts: `GET /api/scheduled-posts/{agent_id}`
- Demo inbox:
  - `GET /api/inbox/{agent_id}`
  - `POST /api/inbox/{agent_id}/send-demo`
- Agent runs: `POST /api/agents/{agent_id}/run`

## Frontend UX Added
- IA flow now centers around:
  - `/onboarding`
  - `/` (Home)
  - `/results`
  - `/schedule`
  - `/settings`
  - `/logs`
- One-click CTA: `Try demo`
- One-click CTA: `Generate my week`
- Vertical live activity timeline with subtle motion
- Results review with inline editing, preview mode, batch approvals
- Schedule queue with demo delivery controls and status badges
- Settings page focused on brand voice + safety defaults
- Logs page with human summary + terminal + audit timeline
- Global toasts for action feedback and in-app help panel
- Calm theme tokens and shared component variants

Primary files:
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/dashboard-page.tsx`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/onboarding-page.tsx`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/results-page.tsx`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/schedule-page.tsx`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/settings-page.tsx`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/logs-page.tsx`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/brand-voice-editor.tsx`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/app-shell.tsx`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/components/ui/toast-provider.tsx`

## Design System (Current)
- Tokenized colors and semantic values in:
  - `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/app/globals.css`
  - `/Users/aamodbhatt/Desktop/ClawCraft/apps/web/tailwind.config.ts`
- Updated shared primitives:
  - `button`: primary/secondary/outline/ghost/danger
  - `badge`: neutral/accent/success/warning/danger
  - `card`, `input`, `switch` aligned with calm visual style
- Added SVG illustration components for onboarding/empty/success states.

## Design Documentation
- UX rationale and token/model decisions:
  - `/Users/aamodbhatt/Desktop/ClawCraft/docs/DESIGN.md`

## Runtime Behavior Notes
- `content-cycle`, `generate-week`, and `content-cycle-demo` all use the upgraded content pipeline.
- `chat-command` includes deterministic handlers for:
  - post regeneration in harsher tone
  - newsletter hook generation
- Structured run logs are emitted with run metadata.
- Optional OpenRouter integration:
  - weekly drafts can be enhanced by LLM when `OPENROUTER_API_KEY` is set
  - chat rewrite/hooks can use LLM output with deterministic fallback

File:
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/api/app/services/runtime.py`

## Observability
- Counters: `task_runs_total`
- Daily metrics: `runs_day`, `failures_day`

Files:
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/api/app/core/metrics.py`
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/api/app/api/routes_health.py`

## Demo Seeding and Startup
- Installer: `/Users/aamodbhatt/Desktop/ClawCraft/scripts/install.sh`
- Demo seed script: `/Users/aamodbhatt/Desktop/ClawCraft/scripts/seed_demo.py`

Commands:
```bash
cd /Users/aamodbhatt/Desktop/ClawCraft
bash scripts/install.sh
python3 scripts/seed_demo.py
```

## Test and Build Status
- API tests: passing (`pytest -q`)
- Web build: passing (`npm run build`)

Relevant test file:
- `/Users/aamodbhatt/Desktop/ClawCraft/apps/api/app/tests/test_api.py`

## Known Gaps (Intentional)
- Slack/WhatsApp delivery is demo-simulated, not live API integration.
- X/Reddit/YouTube live adapters are demo-biased to deterministic data.
- Timestamp handling still uses `datetime.utcnow()` in several locations and emits deprecation warnings on Python 3.12.
- Results approvals are UI-level state in v1 and not persisted as a first-class backend review entity.

## Next Recommended Work
- Replace `datetime.utcnow()` with timezone-aware UTC.
- Add pagination/filtering to scheduled posts and inbox endpoints.
- Add simple retention policy for demo inbox/scheduled rows.
- Add Playwright smoke test for full dashboard demo loop.
