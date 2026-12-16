# Development Process

## Purpose

Use this workflow for changes to **{{PROJECT_NAME}}**. Scale the ceremony to the risk and size of the task, but do not skip validation or explicit architectural decisions.

Prefer the simplest complete change that meets the goal. Reuse existing code when it lowers total complexity, minimize and justify dependencies, keep the defined architecture, and stop for considerable security or supply-chain risk.

## Skill workflow

The portable project skills implement this process. Invoke them by name on any supported coding agent.

| Stage | Skill | Output |
|---|---|---|
| Idea or epic, no code yet | `research` | `tasks/research-<slug>.md`; tracker tickets only after approval |
| Readiness | `confidence-check` | Readiness result in the task file |
| One ticket | `implement` | Task file, branch, tested change, pull request |
| Author self-review | `self-review` | Fixed findings, cleanup, and dependency/security notes in the task file; never replaces independent review |
| Security | `security-check` | CRITICAL / WARNING / INFO report and STOP when considerable |
| Adversarial review | `quality-review` | Independent review that tries to break the change: verdict, verified findings, claims that survived |
| Commit | `commit` | Conventional commit and updated branch document |
| Pull request check | `pr-check` | `READY` or `NOT READY` for the pull request's head: mergeable, build and every available test passed, every quality gate run, the host's checks green, no open STOP record |
| Deploy | `deploy-dev`, `deploy-prd` | Tag, pipeline result, verification evidence |
| Emergency | `hotfix` | Minimal fix through the full checks |
| Decisions | `architecture-decision` | Indexed ADR |
| Release version | `semantic-versioning` | Release commit and annotated tag |

Deploy skills act only on explicit request and only after the readiness check in `docs/DEPLOYMENT.md` passes.

## 1. Understand

- Read the request and acceptance criteria.
- State the goal, user value, success metric, and non-goals in outcome terms.
- Inspect relevant code and current documentation.
- Identify unknowns, risks, affected components, and existing code to reuse or retire.
- Confirm assumptions that could materially change the solution.

## 2. Plan

- Create or update a task file from `tasks/task-template.md`.
- Break work into independently verifiable steps.
- For multi-step or ambiguous work, use the planning-and-task-breakdown skill if it is installed; the task list target and tracker mapping are defined in `docs/TASK_BREAKDOWN.md`. If it is not installed, break the work down in the task file. Don't stop to install it without asking.
- Record expected tests and documentation changes.
- State non-goals and choose the simplest design that meets the goal.
- Identify code to reuse and code to remove: dead code and leftovers from earlier attempts.
- Record dependency, version, and supply-chain decisions in the task file following `docs/DEPENDENCY_POLICY.md`.
- Decide whether the task has architectural impact.
- To re-run or upgrade the agent setup itself, use the `refract` skill.

## 3. Architecture Decision Check

An ADR is normally required for cross-cutting, durable, security-sensitive, data-model, deployment, foundational dependency, version-policy, or external integration decisions. Apply `docs/DEPENDENCY_POLICY.md` when deciding a dependency.

If required:

1. Read `docs/adr/README.md`.
2. Load only relevant ADRs.
3. Copy `docs/adr/template.md` to the next available four-digit ID.
4. Complete options, consequences, validation, and revisit triggers.
5. Add the proposed ADR to the index.
6. Obtain the required decision approval before treating it as Accepted.

Routine refactors and local implementation details do not require ADRs.

## 4. Implement

- Keep the change focused and consistent with established patterns.
- Reuse existing code when it lowers total complexity; avoid speculative abstraction and over-engineering.
- Remove dead code, leftovers from earlier attempts, and scratch files that this change creates or orphans. Leave unrelated cleanup for a separate follow-up.
- Follow the project's architecture and ADRs. Do not add a pattern or dependency without a concrete need; for dependencies, follow `docs/DEPENDENCY_POLICY.md`.
- Keep one writer for overlapping files when agents are used.
- Never hide failures by weakening tests, checks, or security controls, and never leave a shortcut, placeholder, stub, or silent fallback as finished work.

## 5. Validate

Run applicable commands:

1. The `process-check` skill.
2. `{{TEST_COMMAND}}`
3. `{{BUILD_COMMAND}}`
4. The `docs-check` skill.

Skip commands marked “Not configured”; record the missing configuration instead of executing that text. A skipped or failed command is recorded, and the pull request check below decides what it means for readiness: a test command that exists and did not run is `NOT READY`.

When dependencies changed, run the read-only dependency audit that `docs/DEPENDENCY_POLICY.md` describes and record the result.

## 6. Review

**Author self-review.** After validation, apply the `self-review` skill to the complete diff: goal and acceptance-criteria fit, correctness, compatibility, architecture conformance, simplicity, reuse, dead code, leftovers, shortcuts, dependency and version hygiene, and security and supply-chain checks. Apply the fixes, rerun affected validation, update the task file's Review section, and record residual risks.

**Independent adversarial review.** Open a pull request for reviewable changes. **Every pull request gets an independent adversarial review before merge**, using the `quality-review` skill:
- It runs in a fresh, read-only context that does not share the author's reasoning.
- It assumes the change is wrong, and tries to disprove its correctness, security, compatibility, goal, architecture, simplicity, reuse, and dependency claims.
- It reports only findings it has verified, except that a strongly suspected considerable security or supply-chain risk is reported as a `BLOCK` with `STOP: yes` (see the STOP rule below).
- Its verdict is `BLOCK` for a verified defect in correctness, security, or compatibility, an unmet acceptance criterion, a violated accepted ADR, or a new dependency without the justification `docs/DEPENDENCY_POLICY.md` requires.

Scale the depth to the size and risk of the change, but never skip it. An author self-review is not independent: if no fresh context is available, a human reviews before merge. Every `BLOCK` finding is resolved before merge, and a fresh `quality-review` confirms it (see the review verdict record below).

### Security and supply-chain stop rule

If any stage confirms or strongly suspects a considerable security or supply-chain risk that fixing the working tree does not fully remedy, stop the current task. Examples: a secret that was committed, pushed, logged, or otherwise exposed; an authentication bypass or data exposure in code that is already merged, released, or deployed; a malicious or compromised dependency or build step, including a suspicious package that was already installed or run; a known exploited vulnerability; over-privileged CI. On STOP:
- do not commit, push, deploy, or run untrusted code;
- preserve evidence without printing or transmitting secrets;
- write the STOP record (below), then report to the user or owner immediately with what and where, actor -> boundary -> result, evidence and confidence, immediate containment, and a concrete remediation action plan with verification steps and the decision needed;
- wait for human direction before continuing. In a non-interactive run, report a clear blocked or STOP status instead of success.

A defect that exists only in the uncommitted change is not a STOP: fix it in the working tree, add a regression test, rerun the checks, and continue. If you cannot tell whether the exposure has already left the working tree, treat it as a STOP.

**Remediation tasks.** When the user directed the current task to remediate a risk that is already reported - a `hotfix` for the incident, or a ticket for an open STOP record - that risk is known, not new. Name it in the task or incident file, do not raise STOP for it again, and continue the remediation through review, commit, and deploy; the checks report it as known with `STOP: no`, and `quality-review` does not return `BLOCK` for it alone. Any other considerable risk found on the way is a new STOP.

This section is the one definition of when STOP applies; the skills refer to it.

### STOP record

Every STOP has one record, so that later sessions and the deploy skills can see it.

- **Where:** `tasks/STOP-<YYYYMMDD>-<slug>.md`, linked from the task file's "Security escalation (STOP)" line. When a tracker is configured, also open or link a ticket, after telling the user what will be posted.
- **Format:**

  ```
  # STOP: <short title>
  Status: OPEN
  Raised: <UTC date>, <skill>, <branch>, <commit SHA or "uncommitted">
  Risk: <what and where; actor -> boundary -> result; evidence and confidence>
  Containment: <what was done and what is still needed>
  Action plan: <remediation steps, verification, and the decision needed>
  Resolution:
  ```

  Never put a secret's value in the record: name its kind and location.
- **Who writes it:** whoever raises the STOP, a check or a workflow, and only once for each risk. Before writing, read `tasks/STOP-*.md`: when a `Status: OPEN` record already covers the same risk, use that record and do not write another. A check that runs read-only (`quality-review`, or `security-check` on a read-only agent) cannot write the file, so it puts the record's text in its report. The calling workflow then writes the file; when no workflow called the check, its report says that the record is not written yet and asks the user to have it written, because the deploy gate sees only the file. A calling workflow never writes a second record for the same STOP: it confirms that the record exists and links it.
- **Making it visible:** the record is the only thing that may be committed during a STOP, in a commit that contains nothing else, and it is pushed only when the user says so. The `commit` skill makes this record-only commit as its own case, without its review gates and without the branch document. When the risk is in code already on the default branch or deployed, ask the user to get the record onto the default branch (a record-only pull request) or into the tracker: the deploy skills read it there.
- **Closing it:** only the user or owner decides. On their instruction in the conversation, set `Status: RESOLVED` and fill `Resolution:` with who decided, what was done, how it was verified, and the date. Never resolve a record on your own judgment, and never delete one. A resolved record makes its risk known: a later `quality-review` reports it with `STOP: no` and does not return `BLOCK` for it alone.
- **Deploy gate:** `deploy-dev` and `deploy-prd` read `tasks/STOP-*.md` from the working tree and from the default branch. A `Status: OPEN` record stops the deploy, unless the user confirms that this deployment is that record's remediation. A latest verdict of `BLOCK` stops the deploy too, unless its only `BLOCK` finding is a risk that a `Status: RESOLVED` record covers and the user confirms that.

### Review verdict record

Record the latest `quality-review` verdict in the task file's Review section and in the pull request, as `Independent review: <verdict>, STOP: <yes|no>, commit <reviewed SHA or "uncommitted">`. A `BLOCK` is resolved only by a later `quality-review`, in a fresh context, of the change that contains the fix: the fixed diff, reviewed before it is committed, or a commit that contains the fix. Record `uncommitted` when the reviewed diff was not committed yet. The author's own "fixed" note does not resolve it. Whoever gets a fresh verdict updates both places with it, so that the recorded verdict is always the latest one. The deploy skills read the latest recorded verdict of every pull request they ship.

A verdict covers the diff that was reviewed and nothing later.

- **Changes after the review.** Only these files may change after the latest `quality-review` without a fresh one: the task file, the branch document under `docs/branches/`, and a STOP record. Any other change needs a fresh `quality-review` before it is committed, or before merge when it is already committed: a fix for a finding of any severity, a `self-review` fix, or a conflict resolution. The fresh review may be limited to what changed since the reviewed diff, unless the earlier verdict was `BLOCK`.
- **The commit that holds the reviewed diff.** A task file cannot hold the SHA of the commit that contains it, so its line may say `uncommitted`. The pull request's line must not: when the reviewed diff is committed, put that commit's SHA in the pull request's line.
- **Check before merge and before deploy.** Compare the recorded SHA with the pull request's head: `git diff --name-only <recorded SHA> <head>`. If the branch was updated from the default branch in between, look only at files the pull request itself changes. The verdict covers what ships when no file outside the three kinds above differs. It does not when such a file differs, when the pull request's line says `uncommitted`, or when the SHA is not in the pull request's history. Then get a fresh `quality-review` before merge; at deploy, the deploy skills name the pull request and the files and continue only on the user's explicit yes.

Pull request descriptions use a goal-oriented summary: the goal and acceptance-criteria status, change summary, validation evidence, dependency and security notes, the independent review verdict, the `self-review` and `security-check` results with their commit, the pull request check result, and remaining risks or rollback.

For security-sensitive changes or open vulnerability questions:
- If the security-audit skill is installed, use it in guidance mode; see `docs/SECURITY_AUDIT.md`.
- If it is not installed, rely on the `security-check` skill and the adversarial review, and record "no full security audit" in the task file's Review section. Don't stop to install it without asking.

### Pull request check

A pull request is opened as a draft (where the host refuses drafts, with `NOT READY` on the first line of its body) and stays so until the `pr-check` skill ends `READY` for its head. The skill opens the pull request when the finished work has none, confirms that it can merge, brings the branch up to date with its base, runs the build and every available test on the pushed head, runs any quality gate (`self-review`, `security-check`, `quality-review`) that has not run on that head, and reads the host's checks. It records `Pull request check: <READY | NOT READY (<reasons>)>, commit <head SHA>` in the task file's Review section and in the pull request.

- **One head.** The result is about the commit it names. Run the skill again when the head or the base changes; a commit that changes only the task file or the branch document does not count, and a new or reopened STOP record always does. The `commit` skill applies it after a push to a branch with an open pull request, and `deploy-prd` reads the recorded line before it merges. The recorded commit covers the head by the check in "Review verdict record" above, with one addition: no STOP record was added or reopened since.
- **A gap is not a result.** A check that could not run is `NOT READY`, with the command and what was missing. A gap that is only written down, as a limitation or a residual risk, is still a gap: it never makes a pull request ready. There is no waiver in the skill; the user may mark a pull request ready themselves.
- **Not a replacement.** The gates still run before the commit. This check catches a gate that was missed.
- **Its limit.** It runs the tests that exist. A changed part that no test exercises, or that only mocked tests cover, passes unless the author knows it and says so.

## 7. Deploy

Deployments follow `docs/DEPLOYMENT.md`. Deploy-affecting changes name an artifact invariant and a functional probe before merge, and every deployment records both results as evidence. A configuration change made outside the pipeline is a deploy.

## 8. Complete

- Ensure acceptance criteria are met.
- Ensure new or superseding ADRs are indexed and linked.
- If agent configuration, skills, or ADRs changed, run the `process-check` skill again.
- Report in a goal-oriented voice: outcome and acceptance-criteria status first, then evidence, remaining risks, follow-ups, and any decision needed.
- Before tagging a release that touches security-relevant surfaces, run the scoped release-gate audit described in `docs/SECURITY_AUDIT.md`.
- For a version bump or release, follow `docs/RELEASING.md` with the `semantic-versioning` skill; obtain explicit confirmation before creating the release commit or tag.

{{TICKET_LIFECYCLE}}
