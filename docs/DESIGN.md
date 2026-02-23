# Clawcraft Design System and UX Rationale

## Product Intent
Clawcraft should feel like a calm operations product, not an experimental AI console. Every screen must make the next action obvious so first-time users reach value in under a minute.

## UX Flow
1. Onboarding (`/onboarding`): install worker with a guided 4-step setup.
2. Home (`/`): run primary workflow and monitor progress.
3. Results (`/results`): review, edit, regenerate, approve.
4. Schedule (`/schedule`): inspect queue and demo delivery.
5. Settings (`/settings`): tune voice and safety controls.
6. Logs (`/logs`): inspect trust and audit history.

## Design Principles Applied
- Calm visual language: muted neutrals, restrained accent, low-noise cards.
- Strong hierarchy: single hero action per screen, secondary actions grouped.
- Trust-forward: status badges, timeline, summaries, logs, and audit surfacing.
- Subtle motion only where state changes (timeline and toasts).
- Guided empty states with direct CTA.

## Token Model
Defined in `apps/web/app/globals.css` and `apps/web/tailwind.config.ts`.
- Surfaces: `--bg`, `--panel`, `--panel-subtle`
- Text: `--text`, `--muted`
- Structure: `--border`, `--ring`
- Semantic: `--accent`, `--accent-soft`, `--success`, `--danger`

## Component Standards
- Button variants: `primary`, `secondary`, `outline`, `ghost`, `danger`
- Card: rounded, soft border, low shadow
- Badge: semantic variants (`neutral`, `accent`, `success`, `warning`, `danger`)
- Inputs and toggles: low-contrast backgrounds, clear focus ring

## Trust and Onboarding Enhancements
- In-app help panel with concise answers.
- Toast feedback for all key actions.
- Demo badges for simulated integrations and seeded flows.
- Empty-state illustrations and clear first action guidance.

## Scope Notes
This pass intentionally avoids architecture changes. It refactors IA and front-end UX using existing API routes and data contracts.
