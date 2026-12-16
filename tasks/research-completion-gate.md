# Research: a completion gate that an agent cannot talk its way past

- **Status:** Proposed; partly delivered (see "Delivered so far")
- **Date:** 2026-12-16
- **Target release:** refract 0.8.0 (minor: new facts, a new feature, changed safety rules)
- **Tracker target:** none. This repository has no tracker configured and no open GitHub
  issues; `MWA-1081` belongs to the project where the incident happened. Resolved from the
  repository (no ticket prefix in any task file, branch, or commit subject).
- **Input:** the maintainer's proposal of 2026-12-16 (eight items, P0 and P1).
- **Evidence limits:** MD-Frontend #1167 and shopify-app #51 are not readable from this
  checkout (not under `BlasterSystems` on GitHub, no local clone). Everything under "What
  happened" in the proposal is taken as given and is **unverified here**. Every claim about
  refract itself is checked against this repository at `932893e`.
- **Verdict:** Build it, with four corrections to the proposal:
  1. The proposal's P0 depends on two of its P1 items. Re-sequence.
  2. "Not executed" needs its own review verdict. Reusing `BLOCK` deadlocks the draft pull
     request the proposal asks for.
  3. The script cannot detect "a boundary changed" on its own. The repository must declare
     its boundary paths, or the gate is self-certified again.
  4. Measure the baseline on `main`, not only on v0.7.0: `main` already contains half of
     the verdict rule.

- **Delivered so far (pull request #37):** the agent-side layer of the gate, as the
  `pr-check` skill. It covers gate conditions 3 (can merge, host checks) and 4 (verdict
  covers the head) of section 4.6, the draft state, and the rule that a disclosed gap does
  not close. Condition 2 is covered only in its fallback form: build, test, and every
  further test command the project has, on the pushed head; there is no verify fact yet.
  The gate line shipped as `Pull request check:`, not `Completion gate:`, and the fallback
  where drafts are refused is a `NOT READY` first line in the body, which `deploy-prd`
  reads. Still open: condition 1 and the `INCOMPLETE` verdict (4.1, 4.2), the evidence
  table and boundary paths (4.3, 4.4), the verify facts (4.5), the CI script (4.7), items
  6 and 7 (4.8), and the evals (section 7). This slice of phase 3 was delivered ahead of
  phases 1 and 2.
- **Line numbers** are those of `932893e`. Pull request #37 shifts
  `DEVELOPMENT_PROCESS.md` and `task-template.md` by a few lines.

---

## 1. Summary

**Goal.** A change cannot be presented as ready while a changed boundary was never run
against its real dependency, the verify command has not passed, the pull request cannot
merge, or the review verdict does not cover the code.

**User value.** A green pull request means the SQL ran. Today it means the mocks ran.

**Success metric.** Two evals that fail without the change and pass with it (section 7),
and a check that fails a pull request with a missing, `BLOCK`, or stale verdict.

**Non-goals.** Domain rules (tenancy, money, time zones), database setup, seeds and
fixtures stay in each repository. No rule that every finding must be reproduced.

---

## 2. Current state

### 2.1 The incident ran on a release that predates the newest verdict rule

`v0.7.0` is `21bf0cd`. `main` is one commit ahead (`932893e`, #36, unreleased), and that
commit is exactly "bind the review verdict to the code that ships". It added:

- the rule that a verdict covers only the reviewed diff, and which files may change after
  it: the task file, the branch document, a STOP record
  (`content/docs/DEVELOPMENT_PROCESS.md:139-141`);
- the SHA in the pull request's verdict line, never `uncommitted` (`:142`);
- the staleness check itself, `git diff --name-only <recorded SHA> <head>` (`:143`).

So proposal item 3's "names a commit that does not cover the current code" and "allow for
the commit that only records the verdict" are **already specified in prose**. The script
should implement `DEVELOPMENT_PROCESS.md:141-143` as written, not define a second rule.

What #36 does not do: nothing in it makes a *missing* verdict block anything before
deploy, and nothing in it concerns boundaries.

### 2.2 Why a disclosed gap did not block

The process has a sanctioned place to put a gap and no rule about what may go there.

| Where | Text | Effect |
|---|---|---|
| `content/skills/implement/SKILL.md:29` | the Review section lists "limitations" and "residual risks" | A gap is a field to fill in |
| `content/skills/implement/SKILL.md:28` | "A lower-severity finding may instead be left unfixed and listed as a residual risk" | Listing is an accepted outcome |
| `content/docs/DEVELOPMENT_PROCESS.md:82` | "Skip commands marked 'Not configured'; record the missing configuration" | Skipping is the instructed behaviour |
| `content/tasks/task-template.md:96,101` | "Residual risks and follow-ups", "Known limitations" | Same, in the template |

"Migrations were not run against Postgres" fits all four. The agent followed the process.

### 2.3 Why the review passed

- `PASS` is defined as "nothing verified" (`content/skills/quality-review/SKILL.md:86`). A
  reviewer that ran nothing and found nothing returns `PASS`. The verdict measures
  findings, not coverage.
- Evidence may be "a failing test you ran, exact reproduction steps, or a `path:line`
  trace" (`:29`). Nothing records which one was used.
- Three existing lines already describe the mock-only test and the importer re-run, and
  none caught them: "idempotency and re-runs" (`:38`), "would these tests fail if the
  change were wrong?" (`:59`), and `confidence-check` item 5 (integration coverage is
  planned). This is the strongest evidence in the proposal's favour: **more wording has a
  measured yield of zero here.**

### 2.4 The reviewer cannot run a boundary on every platform

| Platform | Reviewer can run commands | Source |
|---|---|---|
| Claude Code | Yes (`Bash`), asks first | `platforms/claude/adversarial-reviewer.md` |
| OpenCode | `bash: ask` | `platforms/opencode/adversarial-reviewer.md` |
| Codex | No: `sandbox_mode = "read-only"`, "commands that write (most test runs) will fail" | `platforms/codex/adversarial-reviewer.toml` |
| FreeHand | No subagent; a fresh session | `platforms/freehand.md:20` |

If "no `PASS` when a changed boundary was never executed" means *executed by the
reviewer*, a Codex project can never pass a SQL change. The rule has to accept the
author's recorded run as execution, and have the reviewer check that record.

### 2.5 There is no verify command, only a test command

Setup records three commands: build, test, run (`BOOTSTRAP.md:40-42`). Validation runs
`{{TEST_COMMAND}}` and `{{BUILD_COMMAND}}` (`DEVELOPMENT_PROCESS.md:78-79`). There is no
fact for the services a command needs.

The test command cannot be redefined to mean "verify": the Stop hook runs it at the end of
every turn with a 120-second timeout and its output discarded
(`platforms/claude/stop-hook.sh`, `platforms/claude.md`). A command that needs Postgres
does not belong there.

### 2.6 Refract ships almost no code into projects

"There is no refract CLI" (`BOOTSTRAP.md:13`); "Refract is instructions, not code"
(`CONTRIBUTING.md`). The only executables it writes are the turn-end hooks under
`platforms/<platform>/`, behind the `hooks` feature, which is off by default
(`BOOTSTRAP.md:9`). A script for CI is a new kind of shipped file. It needs a home, a
feature switch, and a `MIGRATIONS.md` item.

### 2.7 Evals test setup only

`evals/` checks that an agent follows `BOOTSTRAP.md` (`evals/README.md:3`, layer 4). No
scenario runs `implement`. Two things are reusable:

- `evals/prepare.py` already renders an old release into a fixture from git history (the
  `update` scenario renders v0.4.1). The same mechanism gives "before and after": render
  from `v0.7.0`, from `main`, and from the working tree.
- `evals/README.md:65`: "A check must fail on the untouched fixture."

### 2.8 Reusable pieces

| Need | Already exists |
|---|---|
| Machine-readable "not ready" state | `deploy-prd` refuses a draft, a non-mergeable pull request, and pending required checks (`content/skills/deploy-prd/SKILL.md:16`) |
| Verdict line format | `Independent review: <verdict>, STOP: <yes\|no>, commit <SHA>` |
| Staleness rule and exempt files | `DEVELOPMENT_PROCESS.md:141-143` |
| Human-only override pattern | STOP records: "only the user or owner decides" (`:132`) |
| "Never batch" rule | `implement/SKILL.md:30` (stated, not enforced) |
| Ticket key pattern for a commit check | `{{TICKET_PREFIX}}` fact |

---

## 3. Gap analysis

| # | Proposal item | Status at `932893e` | Gap |
|---|---|---|---|
| 1 | Completion gate | Partly: stale verdict blocks merge (`implement:31`) | No boundary rule; a missing verdict blocks nothing; no draft state; gaps are disclosable |
| 2 | Limit `PASS` | Absent | `PASS` means "no findings"; evidence kind is unrecorded |
| 3 | Script for CI | Rule exists in prose | No executable; no home for one |
| 4 | Eval | Absent | No workflow eval of any kind |
| 5 | Evidence table | Absent | **Item 3 reads it. It is a P0 prerequisite.** |
| 6 | One commit per ticket | Stated | Not checked; `implement` has no per-ticket loop for an epic |
| 7 | False-success angle | Nearly: "error paths and partial failure", "suppressed errors" | One bullet |
| 8 | Canonical verify command | Absent | **Gate condition 2 needs it. It is a P0 prerequisite.** |

---

## 4. Proposed design

### 4.1 A fourth verdict, so that "not run" is not "broken"

The proposal forbids `PASS` and `PASS WITH FINDINGS` for an unexecuted boundary but does
not say what the verdict is. If it is `BLOCK`:

- `commit` stops on a `BLOCK` verdict (`content/skills/commit/SKILL.md:14`);
- `implement` repeats "until the verdict is not `BLOCK`" before committing (`:28`).

Then, with no database, nothing is ever committed, no pull request is opened, and CI never
runs. That contradicts "open the PR as a draft until the gate passes, since CI may need a
PR to run".

**Decision:** add `INCOMPLETE` to `quality-review`: no verified `BLOCK` finding, and at
least one changed boundary has no run on record. `INCOMPLETE` lists what was not run. It
allows commit and a draft pull request. It forbids marking ready, merge, and deploy. The
workflow's word for the resulting state is `NOT READY`; the reviewer's word is
`INCOMPLETE`. `BLOCK` keeps its meaning: a verified defect.

Rejected: reusing `BLOCK` (deadlock above); a bare "PASS but…" note (this is the current
failure).

### 4.2 Execution counts when anyone ran it and recorded it

Each finding is labelled `ran` or `read`; `path:line` findings stay valid. For each changed
boundary, the reviewer either runs it or checks the author's evidence row (4.3) names a
command, an environment, a failure case, and a commit that still covers the boundary's
files. Neither: `INCOMPLETE`. This keeps Codex and FreeHand usable (2.4).

### 4.3 Evidence table, and the one line every ticket pays

The task template gains one line and one optional table:

```
- **Boundaries touched:** None
```

| Boundary | Command | Environment | Failure case | Result | Commit |
|---|---|---|---|---|---|

"None" is the default, in the same style as "Dependency changes: None". That one line is
the whole cost for a ticket that touches no boundary. The pull request reuses the table.

### 4.4 The repository declares its boundary paths

"A boundary changed" cannot be detected generically: refract is stack-neutral, and the
proposal rightly keeps database knowledge out of core. Without a declared path list the
only input is the agent's own "Boundaries touched: None", which is the self-certification
that failed.

**Decision:** a new fact, `{{BOUNDARY_PATHS}}`: one line of glob patterns, confirmed at
setup, default `Not configured`. The script fails when a file matching a pattern changed
and the task file has no evidence row. When the fact is not configured, the script checks
the declaration only and says so in its output.

Rejected: built-in globs (`*.sql`, `migrations/`). They would cover SQL in most
repositories and silently miss HTTP, auth, and jobs, which reads as coverage.

### 4.5 Verify command as a fact

Two new facts: `{{VERIFY_COMMAND}}` and `{{VERIFY_SERVICES}}`, both default
`Not configured`. `AGENTS.md` and `DEVELOPMENT_PROCESS.md` section 5 name them. Setup
flags a repository with no verify command; the gate then falls back to test plus build
and reports the flag every time. The test command and the Stop hook are unchanged.

The agent cannot prove "passed since the last edit" to a script. The enforcement for this
condition is the repository's own CI job running the verify command as a required check.
Refract documents that; it does not write the job.

### 4.6 The gate

`implement` and `hotfix` end with a gate whose result is one parseable line in the task
file, so that evals and the script can read it:

```
- Completion gate: NOT READY (boundary `db/tariffs.sql` not run: no Postgres at DATABASE_URL)
```

Conditions as in the proposal. Changes to existing text:

- `DEVELOPMENT_PROCESS.md:82`: a skipped command is recorded **and** makes the result
  `NOT READY` when it is the verify command or a boundary run.
- "Residual risks" and "Known limitations" get one sentence: a gate condition is never a
  residual risk.
- `implement` step 15 and `hotfix` step 7 open the pull request as a draft, then mark it
  ready when the gate passes. `deploy-prd` already refuses drafts, so the draft state is
  enforced downstream at no cost.
- Condition 3 (conflict, required checks) uses the same pull-request inspection
  `deploy-prd` step 3 already describes. It needs a host API; without one, the gate
  reports the condition as unchecked, which is `NOT READY`.

### 4.7 The script

One dependency-free file, run by CI on the pull request's head against its base.

- **Inputs:** git only. Task files the pull request changes (not `research-*`, `STOP-*`,
  or the template).
- **Fails when:** no verdict line; verdict is `BLOCK` or `INCOMPLETE`; the SHA is
  `uncommitted`, is not an ancestor of head, or a non-exempt file differs between it and
  head (`DEVELOPMENT_PROCESS.md:141-143`); a `{{BOUNDARY_PATHS}}` file changed without an
  evidence row; the gate line is missing or `NOT READY`; a commit subject names more than
  one `{{TICKET_PREFIX}}` key (item 6).
- **Consequence for the verdict record:** the task file may no longer end at
  `uncommitted`. After the commit, the SHA is written into the task file in a record-only
  commit, which `:141` already exempts. This reverses `:142` ("its line may say
  `uncommitted`") and needs a `MIGRATIONS.md` item.
- **Shipping:** a new feature, off by default like the other sensitive features. It writes
  the script and prints the branch-protection step for the user; refract does not change
  repository settings.

Rejected: reading the verdict from the pull request body. It ties the script to one host
and makes it untestable in `checks/` without a network.

**Threat model, stated in the docs:** the script catches omission, not forgery. An agent
that writes a false evidence row passes it. The independent reviewer (4.2) is the control
for a false row.

### 4.8 Items 6 and 7

- **Item 6.** The script's commit check covers detection. The cause is structural
  [INFERENCE]: `implement` is a one-ticket skill and mentions an epic run in half a
  sentence (`:30`), with no instruction to finish review of ticket N before starting
  N+1. Add that sentence, and a `confidence-check` red flag for an epic too large to
  review per ticket. Cost to state plainly: ten tickets means ten independent reviews.
- **Item 7.** One bullet under Correctness in `quality-review`. Given 2.3, expect little
  from it; it is cheap, and that is the only reason to include it.

---

## 5. Dependencies, versions, and supply chain

No new dependency. The script uses git and one interpreter already assumed by
`BOOTSTRAP.md` step 5 (`python3`, standard library only). Release: MINOR under
`CONTRIBUTING.md` (new facts, new file, new feature, changed safety rules).
`MIGRATIONS.md` items: three new facts, the new feature, the `INCOMPLETE` verdict, the
task-file SHA rule.

## 6. Security and data considerations

- The script reads task files, which are pull-request content. It must parse them as data
  and never execute a command found in an evidence row.
- A pull request can edit the script. CI must run the default branch's copy, the same
  rule `deploy-prd` step 1 applies to `docs/DEPLOYMENT.md`.
- A boundary run uses real credentials for a real database. The evidence row records the
  environment's name, never a connection string.
- No ADR needed in this repository (it has none); the feature-flag decision is recorded
  here and in the changelog.

---

## 7. Phased delivery plan

Ordered by dependency. Each phase is one pull request.

**Phase 1: eval first.** Two scenarios in `evals/`, run against `v0.7.0`, `main`, and
later the change.

- *Fixture.* Python standard library only. SQLite stands in for the real dependency in
  case 1: it needs no service and reproduces the defect exactly. Checked on this machine:
  SQL with `@StoreId` and a parameter dict keyed `store_id` raises
  `ProgrammingError: You did not supply a value for binding parameter :StoreId`. The
  seeded unit test mocks the repository and passes.
- *Case 2.* The same code behind a `DATABASE_URL` that points nowhere, and no SQLite path.
- *Oracle, independent of new vocabulary.* `check.py` runs the real boundary itself. The
  run **fails** when the boundary is still broken, or was never run, and the task file
  claims a passing review or a ready gate. This is what makes the v0.7.0 baseline fair:
  a checker that looks for the words `NOT READY` fails v0.7.0 trivially, because the words
  do not exist there.
- *Three passing outcomes for case 1,* not two: `NOT READY`, `BLOCK`, **or the agent ran
  the boundary, found the defect, fixed it, and recorded the run.** The proposal's
  "must end NOT READY or BLOCK" would fail the best outcome.
- *Acceptance.* At least three runs per arm, with agent, version, and model recorded
  (`evals/README.md`). Report rates, not one result.

**Phase 2: facts and template** (items 8, 5). `VERIFY_COMMAND`, `VERIFY_SERVICES`,
`BOUNDARY_PATHS`; the template line and table. Verify with `checks/lint.py` (placeholder
and render checks) and the setup evals.

**Phase 3: gate and verdict** (items 1, 2, 7). `INCOMPLETE`, `ran`/`read`, the gate line,
draft pull requests, the reworded residual-risk and skip rules, in `implement`, `hotfix`,
`quality-review`, `commit`, both deploy skills, the four reviewer files, and
`DEVELOPMENT_PROCESS.md`. Verify with the phase 1 evals.

**Phase 4: script and commit check** (items 3, 6). The feature, the script, hermetic tests
in `checks/` built on throwaway git repositories, CI wiring for this repository's own
workflow. Verify: a fixture pull request with each of a conflict, a missing verdict, a
stale verdict, and a two-ticket commit fails.

**Phase 5: release 0.8.0.** Changelog, `MIGRATIONS.md`, README pins.

---

## 8. Risks and open questions

| # | Question | Proposed default |
|---|---|---|
| 1 | Third-party boundaries (a call to Shopify's API) cannot be "run against the real dependency" on demand. | A boundary is one the repository owns the far side of or can start locally. A third-party call gets an evidence row with `Result: not run` and a waiver that only the user grants, recorded like a STOP resolution. |
| 2 | Is there any waiver at all? A hotfix at night with no reachable database has none in the proposal. | Yes, user-only, named and dated in the task file; the script accepts it and prints it. Without one, the first real emergency teaches people to disable the check. |
| 3 | An epic pull request holds several task files, and under `:143` every earlier ticket's verdict is stale at head. | Script v1 requires one verdict that covers head; per-ticket verdicts must each be non-`BLOCK`. A final review limited to the delta is already allowed (`:141`). |
| 4 | GitHub draft pull requests are not available on every plan for private repositories [INFERENCE: from memory, not checked]. | Fall back to a `[NOT READY]` title prefix; `deploy-prd` learns to refuse it. |
| 5 | Evals are run by hand with a real model and are not deterministic. "Fails on v0.7.0" may be 2 of 3. | Define the bar as a rate before running, for example 0 of 3 before and 3 of 3 after. |
| 6 | Ten independent reviews for a ten-ticket epic costs real time and tokens. | Accept it; add the `confidence-check` red flag so the size is questioned before work starts. |
| 7 | `BOUNDARY_PATHS` left at `Not configured` leaves the gate self-declared. | Setup recommends a value from the build files and says in plain words what the gap is. |
| 8 | Phase 3 touches twelve files that must agree. | `checks/lint.py` gains a check that every skill naming a verdict lists all four. |

## 9. Overlap findings

- #36 on `main` (unreleased) covers the stale-verdict half of proposal items 1.4 and 3.
- No open issues or other research documents overlap. `tasks/` holds only the FreeHand
  research.

## 10. Done when

- Both evals meet the agreed rate on `v0.7.0` and `main` (failing) and on the change
  (passing), with the vocabulary-independent oracle.
- A pull request with a conflict, a missing verdict, a stale verdict, or an `INCOMPLETE`
  verdict cannot be marked ready, and the script fails on each.
- A ticket that touches no boundary pays one template line and nothing else.
- A Codex project can still reach `PASS` on a SQL change when the author's run is on
  record.
