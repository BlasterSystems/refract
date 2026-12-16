---
name: hotfix
description: Emergency production fix - minimal change on a hotfix branch from the default branch, full checks, expedited pull request and its pull request check, then deployment through deploy-dev and deploy-prd. Run only when the user explicitly asks.
disable-model-invocation: true
---

# Hotfix

Run only when the user explicitly asks for a hotfix. A hotfix shortens waiting, never checks.

1. **Start from the default branch**: check it out, `git pull --ff-only`, and create `hotfix/<ticket-or-date>-<short-description>`, using the ticket key when one exists or the UTC date otherwise.
2. **Record the incident** in `tasks/INCIDENT-<ticket-or-date>.md` from `tasks/task-template.md`: symptom, impact, start time, suspected cause.
3. **Implement the smallest fix** that resolves the defect. No refactoring, no adjacent changes, no features.
4. **Add a regression test** that fails without the fix.
5. **Run the checks**: the `process-check` skill, the configured test and build commands, the `docs-check` skill, the `self-review` skill scaled to the diff, and the `security-check` skill. When dependencies changed, run the read-only dependency audit that `docs/DEPENDENCY_POLICY.md` describes and record the result. Keep the fix minimal: `self-review` removes only leftovers or dead code the hotfix creates and never expands into refactoring. Fix every CRITICAL finding in the working tree. On a `FAIL` result (an unmet acceptance criterion, or an unfixed correctness, compatibility, or security finding), stop and ask the user before committing. On a `STOP` result from `self-review` or `STOP: yes` from `security-check`, do not commit, push, or deploy; confirm that the one STOP record exists (`tasks/STOP-<YYYYMMDD>-<slug>.md`, `Status: OPEN`; write it from the check's report only when the check ran read-only), report it to the user with evidence, containment, and an action plan, and wait for human direction (the STOP rule in `docs/DEVELOPMENT_PROCESS.md`). The risk this hotfix remediates, named in the incident file, is known: the checks report it with `STOP: no` and the hotfix continues. Any other considerable risk found on the way is a new STOP. Then get an independent adversarial review of the diff with the `quality-review` skill, run in a fresh read-only context. Keep it short for a small diff, but never skip it, and resolve every `BLOCK` finding: after any change to the diff, run the checks again and get a fresh `quality-review`, until the verdict is not `BLOCK` and it covers the diff you will commit (the "Review verdict record" section of `docs/DEVELOPMENT_PROCESS.md`). On `STOP: yes` from `quality-review`, stop in the same way. Record the latest verdict as `Independent review: <verdict>, STOP: <yes|no>, commit <reviewed SHA or "uncommitted">`.
6. **Commit** with the `commit` skill.
7. **Confirm with the user**, then push the branch and open an expedited pull request as a draft titled `fix: <description> (HOTFIX)` that references the ticket, links the incident file, and records the adversarial review verdict with the SHA of the commit that holds the reviewed diff in place of `uncommitted`. Then apply the `pr-check` skill to it: the pull request stays a draft until the result is `READY`, and a `NOT READY` result is reported to the user with its reasons, never as a finished hotfix.
8. **Deploy after merge**, and only after `pr-check` ended `READY`, only through `deploy-dev` and then `deploy-prd`. Both are started by the user, not by you: ask the user to run `deploy-dev`, then `deploy-prd`. Both run the readiness check in `docs/DEPLOYMENT.md` and ask for confirmation.
9. **Follow up** in the incident file: root cause, verification evidence, and preventive actions (tests, monitoring, an ADR if a durable decision changed).
