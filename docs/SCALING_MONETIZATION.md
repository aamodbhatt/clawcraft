# Scaling and Monetization Plan

## Monetization Model
1. Subscription by plan and seat:
   - Solo: $49/mo, 1 seat
   - Pro: $149/mo, 3 seats
   - Agency: $499/mo, 10 seats
2. Usage-based overage:
   - LLM/tool usage metered per run
   - Budget cap and alerting per workspace
3. Upsells:
   - premium integrations
   - done-for-you onboarding
   - dedicated support/SLA

## Go-to-Market Wedge
- Lead with Content Ops Claw for creators/agencies (fastest visible ROI).
- Expand into SEO Ops for compounding traffic outcomes.
- Land Founder Dev for technical founders already trusting automation.

## Scaling Strategy
### Phase A (0-50 customers)
- Single region deployment.
- Background tasks in API process.
- Manual support and weekly customer interviews.

### Phase B (50-250 customers)
- Dedicated worker service for run execution.
- Redis streams + worker autoscaling.
- Async connector adapters and retry queues.

### Phase C (250+ customers)
- Multi-region API + queue failover.
- Workload isolation by tenant tiers.
- Cost-aware routing across model/providers.

## Unit Economics Targets
- Gross margin target: 70%+
- LLM/tool cost budget: <30% of revenue
- CAC payback: <3 months
- Net revenue retention target: 110%+
