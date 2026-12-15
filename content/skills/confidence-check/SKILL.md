---
name: confidence-check
description: Readiness gate before implementation - confirm requirements, blast radius, test strategy, security and data-isolation impact, and rollback before writing code.
---

# Confidence Check

Run before implementation starts, and whenever scope changes mid-task. Report the result; the calling workflow (for example `implement`) records it in the task file.

## Checklist

1. **Goal and requirements**: acceptance criteria, success metric, and non-goals are clear; edge cases and constraints are noted; the change is small enough for one reviewable unit.
2. **Architecture and impact**: files to change and blast radius are listed; upstream/downstream dependencies are understood; the change follows `docs/ARCHITECTURE.md` and matching ADRs; a needed ADR is identified; no speculative abstraction or over-engineering.
3. **Reuse and simplicity**: existing code and helpers to reuse or remove are identified; the simplest design is chosen; dead code and leftovers from this change are planned for removal.
4. **Dependencies and versions**: new, upgraded, or removed dependencies are justified under `docs/DEPENDENCY_POLICY.md`; standard library or existing code was considered first; version, lockfile, compatibility, update, and rollback implications are understood.
5. **Tests**: unit and integration coverage is planned, including edge cases; tests would fail if the change were wrong.
6. **Security and supply chain**: input validation, authentication and authorization, injection vectors, secrets, sensitive-data handling, trust boundaries, and supply-chain exposure are considered; a considerable risk stops the work under the STOP rule.
7. **Data isolation**: every read and write that must be scoped (tenant, account, user, organization) is scoped, and the scope comes from trusted context rather than client input.
8. **Rollback**: the change can be reverted safely; migrations are reversible or have a documented forward fix; a feature flag is considered for risky rollouts.
9. **Deployment**: deploy-affecting changes name an artifact invariant and a functional probe (see `docs/DEPLOYMENT.md`).

## Red flags: pause and ask

- Unclear acceptance criteria or success metric.
- A change that spans several independent concerns: propose splitting it into smaller pull requests.
- No obvious test strategy, or a test that cannot fail when the change is wrong.
- A dependency added or upgraded without a concrete reason, version/update plan, or policy check.
- A shortcut, stub, placeholder, or silent fallback presented as complete.
- A scoped query or write without its isolation filter: stop and flag it immediately.
- A durable or cross-cutting decision without an ADR.
- A considerable security or supply-chain risk: apply the STOP protocol in `docs/DEVELOPMENT_PROCESS.md` and do not continue.
