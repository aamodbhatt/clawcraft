# Security Model

## Principles
- Least privilege by default.
- Explicit consent and scoped integrations.
- Observe before act (dry-run + approval queue).
- Full auditability and replay.

## Controls Implemented
- Permission profile per agent: browser/filesystem/email/terminal/apis.
- Dry-run mode for destructive actions.
- Approval mode that creates pending approval records.
- Kill switch to immediately block task runs.
- Rate limiting per user/agent.
- Budget cap check before each run.
- Encrypted secret storage (Fernet) and reference-based secret usage.
- Structured audit logs for key actions.

## Remaining Hardening (Next)
- Replace header auth with Clerk/Auth.js JWT verification.
- Move ephemeral vault key fallback to mandatory KMS-managed key.
- Add sandbox runtime isolation via Firecracker/gVisor for tool calls.
- Add signed action replays and tamper-evident logging pipeline.
- Add DLP redaction and PII classifiers in memory pipeline.
