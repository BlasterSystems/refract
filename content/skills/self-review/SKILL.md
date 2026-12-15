---
name: self-review
description: Author-side review of the complete change before independent review and a pull request - goal and architecture fit, simplicity, reuse, dead code, leftovers, shortcuts, dependency and supply-chain hygiene, and security escalation.
---

# Self Review

Run this after implementation and validation, before the independent `quality-review` and before opening or updating a pull request. This is the author's review: fix what you find in the working tree. It never replaces the independent adversarial review.

## Scope

- Review the complete change for the current task against its goal and acceptance criteria: the diff from the default branch plus staged, unstaged, and untracked changes. On a branch that already holds commits for other tickets (an epic branch), the change is the diff since the previous ticket's commit; earlier tickets' code is out of scope and is not judged against this ticket's criteria or removed.
- Scale the depth to the risk and size of the change.
- Remove dead code, leftovers, and scratch files that this change creates or orphans. Leave unrelated cleanup for a follow-up task, and never delete an untracked file this change did not create without asking the user.
- Do not weaken tests, checks, or security controls to make the change pass.

## Checklist

1. **Goal and scope (product manager lens):** the change delivers the acceptance criteria and success metric; non-goals are respected; no scope creep, gold-plating, or unrequested behavior; deferred items are recorded as follow-ups.
2. **Correctness:** edge cases, empty and boundary inputs, error paths, partial failure, and concurrency behave as the acceptance criteria require; no silent behavior change outside the task.
3. **Compatibility:** public interfaces, data formats, configuration, and migrations stay compatible, or the break is intended, documented, and has a rollback or migration path.
4. **Architecture:** the implementation follows the architecture documents and relevant ADRs; no unrecorded durable or cross-cutting decision; boundaries remain intact; no speculative abstraction or unnecessary pattern.
5. **Simplicity:** remove unnecessary indirection, configuration, flags, or duplicated paths; choose the simplest solution that meets the goal.
6. **Reuse:** search for existing helpers, modules, and patterns; reuse or share code when it lowers total complexity; remove copy-paste duplication and premature abstraction.
7. **Dead code, leftovers, and shortcuts:** delete unused code, imports, flags, tests, assets, commented blocks, scratch files, debug output, and remnants of earlier attempts. Replace stubs, placeholders, silent fallbacks, suppressed errors, skipped tests, and weakened assertions with proper fixes. A deliberate shortcut must be recorded as an explicit follow-up with its risk, not hidden.
8. **Dependencies and versions:** list every added, removed, or upgraded dependency; justify each against `docs/DEPENDENCY_POLICY.md`; verify manifest and lockfile consistency, version choice, update path, and security posture.
9. **Security and supply chain:** check the diff and dependency changes for secrets, authorization and data-isolation gaps, unsafe defaults, trust-boundary assumptions, and supply-chain red flags. Apply the stop rule below for considerable findings.
10. **Tests and documentation:** behavior changes have tests that fail when the behavior is wrong; documentation, configuration, and ADRs are updated where needed.

## Method

1. Read the task file, research document, acceptance criteria, and the complete diff. Build a file-by-file account of what changed and why.
2. Walk the checklist and apply the fix for each finding. Only work outside the acceptance criteria may be recorded as a follow-up, with its reason. An unmet acceptance criterion, or a correctness, compatibility, or security finding you cannot fix or that needs a decision, makes the result `FAIL`: stop and ask the user.
3. If any file changed, run the validation again (the `process-check` skill, the configured test and build commands, and the `docs-check` skill) and rerun `security-check` before the independent review.
4. Record the result in the task file's Review section and use the same facts in the pull request.

## Security and supply-chain stop rule

The STOP rule in `docs/DEVELOPMENT_PROCESS.md` defines when to stop: you confirm or strongly suspect a considerable security or supply-chain risk that fixing the working tree does not fully remedy - for example a secret that was already committed or exposed, an authentication bypass or data exposure in code that is already merged or deployed, a malicious or compromised dependency, a known exploited vulnerability, or over-privileged CI. A defect that exists only in the uncommitted change is not a STOP: fix it and continue. A risk that the user directed this task to remediate and that the task or incident file names is known, not new: it does not raise STOP again.

On STOP, the result is `STOP`. Write the STOP record that `docs/DEVELOPMENT_PROCESS.md` defines (`tasks/STOP-<YYYYMMDD>-<slug>.md`, `Status: OPEN`), unless a `Status: OPEN` record already covers this risk: then use that record. Do not commit, push, deploy, or run untrusted code. Preserve evidence without printing or transmitting secrets. Report to the user/owner with what and where, actor -> boundary -> result, evidence and confidence, immediate containment, and a concrete remediation action plan with verification steps and the decision needed. Wait for human direction before continuing; in a non-interactive run, report a clear blocked/STOP status.

## Report

- **Result:** `PASS`, `PASS WITH FIXES`, `FAIL` (an unmet acceptance criterion, or an unfixed correctness, compatibility, or security finding), or `STOP`
- **Goal and acceptance criteria:**
- **Correctness and compatibility:**
- **Fixed:**
- **Dependencies and versions:**
- **Security and supply chain:**
- **Residual risks and follow-ups:**

Keep the report outcome-first and concise. This skill is not independent review; `quality-review` must still run in a fresh read-only context.
