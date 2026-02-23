# DECISIONS.md

## Purpose
This is an ADR-style decision log to preserve why key implementation choices were made.

## D-001: Keep Existing Monorepo and Architecture
- Date: 2026-02-22
- Decision: Build upgrades inside existing FastAPI + Next.js + existing service patterns.
- Why: Faster delivery, lower break risk, avoids migration overhead.
- Tradeoff: Some incremental complexity in runtime and dashboard components.

## D-002: Deterministic Demo First
- Date: 2026-02-22
- Decision: Use curated RSS + static X/Reddit/YouTube demo JSON as primary content pipeline inputs.
- Why: Demo must be fast, reliable, and non-empty even without external credentials.
- Tradeoff: Trend fidelity lower than fully live integrations.

## D-003: Persist Demo Outputs as First-Class Data
- Date: 2026-02-22
- Decision: Add `scheduled_posts` and `demo_inbox_messages` tables.
- Why: Users need revisitable outputs to trust value and avoid empty dashboard states.
- Tradeoff: Additional schema/table maintenance.

## D-004: Brand Voice as Structured Profile, Not Freeform Only
- Date: 2026-02-22
- Decision: Add `brand_voice_profiles` table and API with preset + numeric sliders + phrases.
- Why: Consistent generation behavior and simple UI controls improve perceived quality.
- Tradeoff: Adds model fields that may require later migration to richer strategy schema.

## D-005: One-Click Demo Bootstrap Endpoint
- Date: 2026-02-22
- Decision: Add `POST /api/demo/try` to create/reuse demo agent and run a full weekly generation.
- Why: Removes setup friction during live demos and first-time onboarding.
- Tradeoff: Synchronous run path can become heavy if pipeline grows significantly.

## D-006: Keep Safety Defaults in Demo
- Date: 2026-02-22
- Decision: Preserve dry-run + approval mode + kill switch while enabling demo mode.
- Why: Trust and safety positioning is part of the product value proposition.
- Tradeoff: Slightly more UI controls in early flow.

## D-007: Simulated Delivery for v1
- Date: 2026-02-22
- Decision: Demo send actions write to activity feed + inbox instead of calling Slack/WhatsApp APIs.
- Why: Reliable demo without secrets, no third-party delivery failures during public recordings.
- Tradeoff: Not a full integration proof point yet.

## D-008: Lightweight In-Process Metrics
- Date: 2026-02-22
- Decision: Extend existing metrics store with `runs_day` and `failures_day` counters.
- Why: Adds trust indicators with minimal complexity and no new infra.
- Tradeoff: Volatile counters reset on restart; not long-term analytics.

## D-009: Chat Intent Handling via Deterministic Rules
- Date: 2026-02-22
- Decision: Support key demo prompts via simple runtime command parsing.
- Why: Guarantees useful responses for high-value demo interactions.
- Tradeoff: Limited breadth compared to full LLM orchestration.

## D-010: Conversion-Oriented Copy in README
- Date: 2026-02-22
- Decision: Rewrite README hero and add landing-style sections, walkthrough, and user stories.
- Why: Repo is customer/investor-facing and should sell outcomes immediately.
- Tradeoff: README contains both technical and marketing content.

## D-011: Single Product Flow IA for v1
- Date: 2026-02-22
- Decision: Consolidate navigation around a single sequence: onboarding -> home -> results -> schedule -> settings -> logs.
- Why: Reduces cognitive load and makes next actions obvious during first-time use and live demos.
- Tradeoff: Legacy pages remain available but are no longer primary in navigation.

## D-012: Tokenized Calm Visual System
- Date: 2026-02-22
- Decision: Move to semantic color tokens and updated shared primitives (button/card/badge/input/switch) for both light and dark themes.
- Why: Premium consistency and lower visual noise improve trust and perceived quality.
- Tradeoff: Requires broad UI style refactor and consistency checks when adding new components.

## D-013: Built-In Product Guidance
- Date: 2026-02-22
- Decision: Add in-app help panel, action toasts, section tips, and guided empty states.
- Why: Improves first-run completion and gives immediate feedback for every critical action.
- Tradeoff: Slightly more client-side UI state and rendering complexity.

## D-014: Optional OpenRouter LLM Enhancement
- Date: 2026-02-23
- Decision: Keep deterministic pipeline as baseline, but optionally enhance weekly drafts and chat revisions when `OPENROUTER_API_KEY` is configured.
- Why: Enables higher-quality outputs for founder testing without forcing LLM dependency for demos.
- Tradeoff: Adds external latency/cost variability and model availability risk.

## Open Revisit Items
- Move demo pipeline from synchronous endpoint path to worker execution when load increases.
- Introduce proper migrations (Alembic) once schema churn slows.
- Replace demo adapters with credentialed live connectors behind provider toggles.
- Add persistent metrics backend when moving beyond early demos.
