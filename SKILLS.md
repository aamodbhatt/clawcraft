# Clawcraft Skills

Skills are modular capability packs used by Claws.

## Skill Contract (v0.1)
Each skill module must define:
- `id`
- `description`
- `required_permissions`
- `inputs_schema`
- `outputs_schema`
- `run()` handler

## Planned Skill Families
- Content Ops: trend mining, script generation, distribution planner.
- SEO Ops: SERP parser, cluster builder, internal link optimizer.
- Founder Dev: scaffold generator, test repair, incident triage.

## Plugin Integration
Claws reference skill modules in their workflow steps. Runtime resolves skill handlers and enforces permissions before execution.
