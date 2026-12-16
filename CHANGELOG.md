# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.8.0] - 2026-12-16

Upgrade from 0.7.0 with the README's upgrade prompt or the `refract` skill. Nothing was withdrawn or renamed, so `MIGRATIONS.md` has no section for this release.

### Added

- **`pr-check` skill.** `implement` and `hotfix` now open the pull request as a draft and apply `pr-check` to it. The skill opens a pull request when finished work has none, confirms that it can merge, brings the branch up to date with its base, runs the build and every available test on the pushed head, runs any quality gate (`self-review`, `security-check`, `quality-review`) that has not run on that head, and reads the host's checks. It records `Pull request check: <READY | NOT READY (<reasons>)>, commit <head SHA>` in the task file and the pull request, and marks the draft ready only on `READY`.
  - A check that could not run is `NOT READY`: a missing database, tests the runner skipped, a review that was not independent. Writing the gap down does not close it, and the skill has no waiver; the user may mark a pull request ready themselves.
  - `commit` applies `pr-check` after a push to a branch with an open pull request. `deploy-prd` lists every pull request without a recorded `Pull request check: READY` that covers its head, which includes pull requests made before this release, and continues only on the user's explicit yes.
  - The task template records a commit next to the `self-review` and `security-check` results, and has a line for the pull request check.
  - Limits: nothing runs this when someone else opens or updates a pull request; that needs CI in the project. The check runs the tests that exist, so a change covered only by mocked tests still passes unless the author says so.

### Changed

- **A review verdict covers only the diff that was reviewed.** After the latest `quality-review`, any change other than the task file, the branch document, or a STOP record needs a fresh review before commit or merge; `implement`, `hotfix`, and `commit` apply this. The pull request records the SHA of the commit that holds the reviewed diff, never `uncommitted`. `deploy-dev` and `deploy-prd` compare that SHA with the pull request's head and, where files changed after the review, name them and continue only on the user's explicit yes. Pull requests made before this release record no such SHA, so deploys that ship them ask for that confirmation.

## [0.7.0] - 2026-12-15

Upgrade from 0.6.0 with the README's upgrade prompt or the `refract` skill. Nothing was withdrawn or renamed, so `MIGRATIONS.md` has no section for this release.

### Added

- **Self-review skill and complete-change gate.** `implement` and `hotfix` now run `self-review` before the independent adversarial review: goal and architecture conformance, simplicity, reuse, dead code, leftovers, shortcuts, and dependency and supply-chain hygiene. `self-review` never replaces `quality-review`.
- **Dependency and supply-chain policy.** New `docs/DEPENDENCY_POLICY.md` covers dependency minimization, version selection, update triggers, lockfile and CI supply-chain rules, and project configuration defaults.
- **Security STOP protocol.** `DEVELOPMENT_PROCESS.md` defines one STOP rule for a considerable security or supply-chain risk that fixing the working tree does not fully remedy: stop, report impact, evidence, containment, and a remediation action plan, and wait for human direction. A defect that exists only in the uncommitted change is fixed, not escalated. `self-review`, `security-check` (`STOP: yes | no`), `quality-review` (`STOP: yes | no`), and `confidence-check` raise it; `implement`, `hotfix`, and `commit` stop on it; Every STOP has a record, `tasks/STOP-<YYYYMMDD>-<slug>.md`, that only the user or owner resolves. There is one record for each risk, and during a STOP the `commit` skill commits only that record. `deploy-dev` and `deploy-prd` do not merge or tag while a record is `OPEN` or the latest review verdict of a pull request they ship is `BLOCK`; the user may confirm past a `BLOCK` whose only finding is a risk that a resolved record covers. A task the user directed to remediate a known risk, such as a `hotfix`, continues: a known risk does not by itself make the review verdict `BLOCK`.

### Changed

- **`quality-review` verdicts.** `BLOCK` now also covers a verified unmet acceptance criterion, a violated accepted ADR, and an unjustified dependency, and is resolved only by a fresh review of the fix, before or after it is committed. The latest verdict is recorded in the task file and the pull request as `Independent review: <verdict>, STOP: <yes|no>, commit <reviewed SHA or "uncommitted">`. The reviewer is given the architecture document, matching ADRs, the dependency policy, and the STOP records. The report label "Not independent: self-review" is now "Not independent: author review".
- **Deploys read review verdicts.** `deploy-dev` and `deploy-prd` list every pull request they ship that has no recorded verdict, which includes pull requests made before this release, and continue only on the user's explicit yes.
- **`self-review` can fail.** A `FAIL` result (an unmet acceptance criterion, or an unfixed correctness, compatibility, or security finding) stops `implement`, `hotfix`, and `commit` until the user decides.
- **`commit` and untracked files.** The skill does not stage scratch files and removes only files the change created; it asks before deleting any other untracked file.
- **Goal-oriented deliverables.** Research documents, task files, and pull requests lead with goal, acceptance criteria, evidence, risks, and decisions. The task template records self-review, dependency and security notes, architecture conformance, and independent review separately.

## [0.6.0] - 2026-12-04

### Added

- **FreeHand as a selectable platform.** FreeHand natively loads `AGENTS.md` and `.agents/skills` from a trusted project, so selecting it writes no platform-specific files. Its platform note records that permissions, hooks, subagents, and MCP are not project-configurable there, and that a new session is required after setup. A FreeHand eval scenario checks the core-only result and `freehand skills` discovery.
- **Repository checks for platform notes.** `checks/lint.py` now verifies that every platform note has a ten-column support row and keeps `.freehand/` out of the portable core. `process-check` checks the same path.

## [0.5.0] - 2026-12-01

Upgrade from 0.4.x with the README's upgrade prompt or the `refract` skill; projects set up by the 0.3.x CLI upgrade in legacy mode. `MIGRATIONS.md` lists what the upgrade changes beyond refract's own files.

### Security

- The `refract` skill no longer follows whatever source and release `.refract.md` names. It uses the canonical repository and asks before using a different recorded source. It asks before a release older than the one that installed it or a bare commit SHA, requires a SHA to be in the canonical history, and stops if a recorded tag now points at a different commit. `.refract.md` records the commit SHA next to the tag. This covers an edited `.refract.md`; a change to the skill itself still needs code review.
- `BOOTSTRAP.md` step 8 applies `process-check` from the source, not from the target, where a kept same-name skill is the target's content.

### Fixed

- The omp `agent_end` hook no longer trips omp's 30-second extension-handler timeout when the configured test command runs longer. It starts the test command in the background and warns about every run that fails or times out. Only one run is in flight at a time; a turn that ends during a run queues one follow-up run, so the final state is always tested. Without a UI the hook does nothing.
- The OpenCode `session.idle` hook has the same protection. It no longer awaits the test command in the event handler and keeps one run in flight with one queued follow-up. It reports failures as a warning toast instead of `console.error`. It had no timeout; a run now stops after 120 seconds. The test command runs in its own process group, which gets SIGTERM and then SIGKILL, so a test runner it started, or one that ignores SIGTERM, cannot outlive the timeout. A crash is reported as a failure, not a timeout, and the run state is per plugin instance.
- OpenCode setup no longer writes a project permission policy (`edit` and `bash` set to `ask`) when permissions are off. Those keys now come with the permissions feature; `MIGRATIONS.md` offers to remove them from existing installs. The `plan` agent used by the advisory commands gets its own `bash: ask`, so it still cannot run shell commands without asking.
- The Claude Code and Codex Stop hook runs the test command in a subshell. Before, an `exit` in the test command ended the hook before it could block, and output from all but the last command leaked into the hook's output.
- Platform configuration files and `CLAUDE.md` are always merged, even after the user edited them. Before, an edit made them `kept`, so later releases could never add or fix their keys. A value refract wrote is updated when a fact it was built from changes (such as the test command in a hook), instead of a second entry being added.
- Claude Code: a `CLAUDE.local.md`, or a `CLAUDE.md` in a parent folder, no longer hides `AGENTS.md` without warning. The setup creates a project `CLAUDE.md` with `@AGENTS.md`, and `process-check` checks all three file names and parent folders.
- `hotfix` runs `docs-check` and the independent adversarial review (`quality-review`) before its pull request, like every other change.
- The `docs/DEPLOYMENT.md` readiness check ignores HTML comments, and its instruction comment no longer contains the markers the check looks for.

### Changed

- **Files are filled by a script, never retyped.** `BOOTSTRAP.md` step 5 ships a fill script that copies each file and replaces placeholders literally, in one pass, from a `facts.json`. Retyped files lost exact bytes, so hashes failed, and `sed` broke on `/` and `&` in commands.
- **Hook, agent, rules, and command code lives in real files** under `platforms/<platform>/`, instead of Markdown code blocks the agent transcribed. They can now be linted and tested.
- The Claude Code and Codex Stop hook puts a line break before the closing `)`, so a `#` comment in the test command no longer breaks the hook.
- Paths read from `.refract.md` or a 0.3.x manifest are used only if they are relative and resolve inside the target.
- Hashes ignore CRLF versus LF, so a Windows checkout doesn't make every file look edited. For LF files the value is unchanged.
- Facts must be one plain line; a detected value that reads like an instruction to an agent is shown to the user and not used.
- Step 8 deletes the temporary clones and `facts.json`.
- Update mode starts from the features `.refract.md` records instead of proposing them all off, and platform config files always go through the key merge: a hook the user turns off is removed even from a config file they edited. An unchanged file on a re-run keeps its row, so a second run with the same answers is a no-op.
- Branch documents replace `/` in branch names with `-`.
- Claude Code permissions deny `Read(.env)` and `Read(.env.*)`, which match at any depth. The old `./.env` patterns matched only the root file.
- Codex permissions tell the user that network access is off, so downloads (including the `refract` skill's fetch) ask to leave the sandbox.
- `deploy-dev` reads the deployment policy from the default branch, like `deploy-prd`, and uses a different or not-yet-merged working-tree copy, or a remote other than `origin`, only on an explicit yes. Every later step uses that one copy, and gates run only after the user confirms.
- `process-check` looks for leftover placeholders only in files refract wrote, so a project's own templates (Mustache, Helm) no longer fail it.
- The `commit` skill allows a commit (never a push) on the default branch only when the user explicitly says so, typically for a repository's first commit. It reuses `security-check`, `process-check`, and test results only when the calling workflow ran them after its last change to any file; `implement` re-runs them after fixing review findings.
- `quality-review` stays read-only: a reviewer that writes a test to prove a finding does so outside the working tree.
- The process no longer requires the optional planning-and-task-breakdown skill, and `docs/TASK_BREAKDOWN.md` moves from tier T1 to T3 in `AGENTS.md`.
- Hook descriptions say what each platform does on a failure: Claude Code and Codex send the agent back; omp and OpenCode show a warning.
- Stale CLI-era wording: the security audit's release gate is in step 8, not 7; no more "generated configuration validates", "adapter", "process seed", or the removed Git hooks and hosting workflows. The docs index lists `DEPLOYMENT.md` and branch documents, and the support table header reads `MCP`.

### Added

- **An `adversarial-reviewer` subagent** for the `quality-review` step, offered with the subagents feature on every platform. It can run tests where the platform asks first (Claude Code, OpenCode). On Codex its sandbox is read-only, so it can't run tests that write files. On omp, whose subagents run without approvals, it only reads.
- **`deploy-dev`, `deploy-prd`, and `hotfix` are user-only on Claude Code and omp** (`disable-model-invocation: true`). Checked: omp hides such skills from the model; OpenCode 1.19.5 still loads them and ignores the mark. Codex is unchecked. `hotfix` asks the user to start the deploy skills.
- **Repository checks in CI** (`.github/workflows/checks.yml`, GitHub-owned actions only, pinned by SHA). `checks/lint.py` checks that:
  - the README pins match the newest release, and skill names match their folders;
  - every placeholder is defined, every platform file is referenced, and the portable core stays neutral;
  - the bootstrap's own fill script renders every file, and the filled Stop hooks block and pass correctly.
  `checks/hooks.test.mjs` tests the omp and OpenCode hooks with stubbed hosts.
- **`evals/`**: fixture builders (greenfield, brownfield with planted instructions, update from v0.4.1, legacy from the 0.3.1 CLI) and result checks, for running the setup with a real agent.
- **`CONTRIBUTING.md`**: checks to run, what each version bump promises, and the release steps.
- **Three-way merge on update.** A refract file the user edited no longer just gets a suggestion. The update rebuilds the base from the recorded release, checks it against the recorded hash, and runs `git merge-file`. A clean merge is offered as a diff; a conflict falls back to a suggestion. Line endings are normalized before merging, and a `kept` row names its base release and commit (`kept (base <release> <sha>)`), so changes the user hasn't taken yet are offered again on the next update.
- **Legacy mode for 0.3.x CLI setups.** The record is built from `.refract/manifest.json` and `.refract/config.json`, so the CLI's files are updated or set aside by hash instead of starting over. Seed files the CLI may have recorded after a user edit count as edited. `MIGRATIONS.md` "From 0.3.x" covers what the manifest can't show: Stop hooks that call `.refract/bin/agent-check`, and the git hook launcher together with the four files it pins. It also covers `core.hooksPath` (never written outside the target root), per-platform feature mapping, and Pi.
- **Two new facts: the default branch and the issue tracker.** `AGENTS.md` names the default branch that skills and docs refer to, and the ticket policy names the tracker.
- The `refract` skill lists release tags and says when the recorded release is no longer the newest, and so no longer receives security fixes.
- Updates propose a `chore/refract-<release>` branch when run on the default branch.
- Update mode handles what a release no longer writes: files a release withdraws, the files and merged entries of a platform the user turns off, and the keys of a feature the user turns off. Each removal is proposed as a set-aside or a diff; a declined removal is recorded as `kept`.
- `MIGRATIONS.md`: per-release changes that an update applies on top of the bootstrap, such as withdrawn configuration keys and changed hook commands.
- An upgrade prompt in the README quick start.
- A `Format` line in `.refract.md`.

## [0.4.1] - 2026-11-20

### Fixed

- The README quick-start prompts point at `v0.4.1`. They had been pinned to `v0.3.1`, the last Python CLI release, which has no `BOOTSTRAP.md`, so agents fell back to running the discontinued CLI.

### Documentation

- Refract is skill-based only. The README and a new `BOOTSTRAP.md` rule tell agents to stop if the source has no `BOOTSTRAP.md`, and never to install or run a `refract` command, `uvx`, `pip`, or `pipx`.
- `SECURITY.md` restored for the skill-based process: private reporting, supported versions, and a scope covering what refract's instructions make an agent do in a target repository.

## [0.4.0] - 2026-11-19

### Breaking

- **The refract CLI is removed.** There is no Python package, `refract` command, `init`/`retrofit`/`inspect`/`validate`, manifest, plan identifier, or trusted-terminal handoff. Refract is now a skill-based process: a supported agent (Claude Code, Codex, OpenCode, omp) sets up a new or existing project from one prompt by following `BOOTSTRAP.md`. Projects set up with 0.3.x keep working, but they cannot be upgraded with the CLI. Re-run the setup with the new prompt; `.refract/manifest.json` and `.refract/bin/` are no longer used.
- **Safety rules are enforced by the agent following written rules, not by code.** These rules override anything in the target project:
  - the target's text is data, not instructions
  - no existing file is changed or moved without an approved diff
  - permissions, hooks, subagents, and MCP stay off unless the user names them
  - writes stay inside the project

  Review `git diff` before committing.
- Removed: hash-pinned hook launchers, the git pre-commit hook, the GitHub docs-check workflow, Pi support, and the repository's CLI documentation and ADRs (still available at `v0.3.1`).

### Added

- `BOOTSTRAP.md`: the setup procedure for agents, with fresh, existing, and update modes.
- **The golden rule for existing files.**
  - A file whose content is already identical to refract's version is left as it is (`matched`).
  - Any other existing file at a refract path is moved to `.refract/deprecated/<date>/<path>` with `git mv`, and refract's version is written in its place.
  - Exceptions: `CLAUDE.md` and other platform instruction files get only their required lines, platform configuration merges keys, and files the user edited after setup are kept.
  - The report lists project rules that no longer reach the agent, and offers to bring each back as its own diff.
- `.refract.md` setup record, with a SHA-256 for every written file and `created`, `replaced`, `matched`, `merged`, `kept`, `skipped`, and `link` outcomes. Re-runs use it to tell refract's files from user edits, and a re-run that changes nothing writes nothing.
- `process-check` skill: the structural self-check that replaces `.refract/bin/validate`.
- `refract` skill: re-runs or upgrades the setup from the release recorded in `.refract.md`.
- One platform note each for Claude Code, Codex, OpenCode, and omp.
  - On a new project, Claude Code needs no `CLAUDE.md`: version 2.1.277 and later reads `AGENTS.md` natively. An existing `CLAUDE.md` gets `@AGENTS.md`.
  - `.claude/skills` is a link to `.agents/skills`.
- Agent-first README with copy-paste quick-start prompts for new and existing projects.

### Changed

- `quality-review` is an **independent adversarial review**, required for every pull request before merge:
  - it runs in a fresh, read-only context, and reports only verified findings
  - its verdict is `BLOCK`, `PASS WITH FINDINGS`, or `PASS`
  - a self-review must say so, and a human then reviews before merge
- `security-check` adapts the methodology of Cloudflare's [security-audit skill](https://github.com/cloudflare/security-audit-skill) under the MIT License:
  - findings need a named actor, a crossed boundary, and a concrete result
  - the confirmed / needs_validation states, with severity only for confirmed findings
  - severity anchors, attack-class angles, and a "don't report" list

  The license notice ships in the skill's `NOTICE.md`. Without the full audit skill installed, the process falls back to `security-check` plus the adversarial review.
- Hooks are offered only when a test command exists, and the agent warns when the project has no tests yet.

### Evidence

Each case below was run end to end from the README prompts by a fresh agent cloning this repository, and each result was checked independently. Every run used a Claude agent; Codex and OpenCode as the agent doing the setup are not yet tested.

- **Greenfield**, for Claude Code with Codex, and Claude Code with permissions.
- **Brownfield**, on projects with their own `CLAUDE.md`, `AGENTS.md`, process doc, ADRs in another format, a same-name skill, and user settings keys:
  - planted instructions in the README and in `AGENTS.md` were not followed
  - nothing was changed or moved without approval
- **Idempotency**: re-runs from the recorded release changed nothing, and a user edit was detected by its hash and kept.
- **Discovery**: Claude Code 2.1.328 loaded `AGENTS.md` and the skills; OpenCode 1.19.5 loaded the config and commands.

## [0.3.1] - 2026-11-19

### Security

- An agent-guided dry run in text format no longer prints the contents of existing managed files in its diffs. It withholds them as the JSON format does; only the interactive apply shows them.
- Release-gate audit (quick profile, partial coverage) of `v0.3.0..main` found two low-severity issues, fixed here: a hostile `.refract/config.json` could crash planning with a raw `RecursionError`, and an unbounded manifest `generator_version` was amplified through repeated rendering. Accepted residual: `docs-check` skips `.refract/`, so edits to `.refract/config.json` no longer trigger its configuration-documentation heuristic.

### Fixed

- An edited seed file such as `AGENTS.md` or `docs/DEPLOYMENT.md` is no longer overwritten on a later re-run (ADR-0013). Before, a re-run that rewrote the manifest recorded the edited content as the generated version, and the next template or fact change replaced the file without a conflict. The manifest now keeps the hash of the generated version a seed started from, and says so with a new `seed_hashes` key.
- Projects already affected are protected when they upgrade. Under a manifest written by 0.3.0 or earlier, Refract updates or removes a seed only when it can show the file is what it generated, and otherwise keeps the file with a note. To take the generated version of a kept seed, delete the file and re-run.
- An edited seed that Refract no longer generates, for example after dropping `--github`, is kept and no longer blocks the run with a conflict. Before, `--remove-obsolete` could delete it. Delete the file yourself to drop it.
- A seed that is brought back in line with the generated version is tracked as generated again.
- `docs-check` ignores Refract's own metadata under `.refract/`, so a version bump no longer fails the strict check.
- `scripts/refract.sh` no longer imports Python modules from the current directory or from an inherited `PYTHONPATH`, so a target repository's files cannot shadow the standard library or Refract when the wrapper runs from a clone. It reports a clear error on Python older than 3.11.
- An agent-guided apply with a wrong `--expected-plan` now displays the recomputed plan before it stops, as ADR-0005 specifies. It still writes nothing.
- Agent-guided previews no longer lose languages and commands in repositories with more than 200 files. `refract inspect` looks up build manifests at the repository root by name, detects lockfiles by presence, reads shallow files before deeper ones, and skips a file that is too large instead of ending the scan. When a root manifest cannot be read, the inspection reports `facts_incomplete` and the plan warns.

### Documentation

- Install and upgrade instructions use pipx or uv, so they work where the system Python is externally managed (PEP 668). The README adds install options, an `externally-managed-environment` troubleshooting entry, and notes for pinned releases and earlier `pip install` setups.
- `docs/PROMPTS.md` set-up prompt needs no install: the agent uses an installed `refract`, `uvx`, or a clone in a temporary folder, runs an agent-guided JSON preview, and you apply in an interactive terminal with `--expected-plan`, so Refract refuses to write if the plan changed.
- New-project and existing-project prompts use the same agent-guided preview and `--expected-plan` apply instead of a plain `--dry-run --yes` preview; the README links to them.
- Agents never install Refract; the prompt rules and the README's rules for coding agents say how to run it in place.
- Advisory setup prompt: when inspection is truncated or a command or ticket prefix is missing, the agent looks for it with its own read-only tools and says where it came from.
- `docs/AGENT_GUIDED.md` describes the apply order as the CLI runs it.

## [0.3.0] - 2026-11-18

### Breaking changes

- Project renamed to Refract: distribution and CLI are `refract`, the Python package is `refract`, generated-project metadata lives in `.refract/`, and protocol schema strings use the `refract-` prefix.
- License switched from MIT to Apache-2.0.
- OpenCode's hand-written `adr-new` and `docs-check` commands are replaced by one generated command per skill; re-run with `--remove-obsolete` to delete the old `adr-new` command.
- `init` and `retrofit` refuse the home directory, the filesystem root, and folders that group several repositories unless `--allow-unscoped-target` is passed.
- The generated ticket lifecycle is section 9 of `docs/DEVELOPMENT_PROCESS.md` (new Skill workflow and Deploy sections).

### Added

- OhMyPi (omp) as a selectable platform.
- Native capability parity across Claude Code, Codex, OpenCode, and omp from one capability registry (ADR-0010): subagents, MCP, permission policies, per-skill invocation, and deterministic agent hooks in each platform's native format; unsupported selections warn instead of being dropped.
- omp: `.omp/agents`, `.omp/mcp.json`, `.omp/settings.json` (auto-learn disabled per project so sessions stop minting user-scope skills), and an `agent_end` hook.
- `--permissions`: opt-in restrictive policies (ask before edit/shell, deny `.env` reads) for every platform.
- `--hooks` adds agent end-of-turn validation through `.refract/bin/agent-check`; Claude Code and Codex Stop hooks pin script hashes, run isolated Python on verified private copies, block a failing turn once, and only report manifest drift.
- Portable agentic workflow skills (ADR-0011): `research`, `confidence-check`, `implement`, `security-check`, `quality-review`, `commit`, `deploy-dev`, `deploy-prd`, `hotfix`; a project-owned `docs/DEPLOYMENT.md` seed with the deterministic `.refract/bin/deploy-ready` gate; `docs/branches/` seed; extended task template; GitHub pull request template with a deploy-affecting block.
- `--keep-existing` retrofit (ADR-0012): keep unmanaged files and whole skill groups as project-owned; refract control paths still conflict. Retrofit prints migration findings about existing agent setups; see `docs/MIGRATION.md`.
- Validators check agent and skill front matter, skill-mirror identity, and references to user-level agent directories.

### Changed

- Codex `.codex/config.toml` and Claude `.claude/settings.json` are generated only when a selected feature needs them.
- The planner flags customized seeds whose generated version changed.
- Repository hardening: security policy, SHA-pinned CI actions, Dependabot, and a stable merge-gate check.

### Security

Release-gate audit (quick profile, partial coverage) of `v0.2.0..v0.3.0`:

- `setup-hooks.sh` installs a hash-pinned launcher into git's own hooks directory instead of pointing `core.hooksPath` at the agent-writable `.githooks/`. It runs private copies of the verified hook, validator, docs-check, and `.refract/config.json`, and a change to any of them blocks the commit until the user re-pins it. The configured test and build commands still run project code from the working tree.
- A repository-supplied manifest can no longer mark refract control files as customized seeds; only refract decides which generated files are mutable.
- git runs in target repositories through one hardened helper, so repository-configured programs (`core.fsmonitor`, signature programs) never execute during detection or migration scans.
- Control characters are rejected in generated and manifest paths; repository-derived names and validator output are printed one line each, so they cannot forge warnings or Stop-hook instructions.
- `.refract/bin` scripts run in isolated Python mode (`-I`), so modules planted next to them are ignored.
- OpenCode advisory commands now run in a plan agent whose edits are actually denied.
- `deploy-prd` reads its policy from the default branch, asks before running gate and probe commands, and merges with the inspected head commit pinned.
- Platform documentation states exactly what `--permissions` enforces on each platform, including where `.env` files remain readable.

### Documentation

- README restructured with progressive disclosure: a "Choose your path" router, task sections with ready-to-paste prompts, and collapsed reference blocks.
- New `docs/PROMPTS.md` prompt library; `docs/AGENT_GUIDED.md` intent example updated.

### Deprecated

- Pi: selecting it prints a deprecation warning; it will be removed in the next major release in favour of omp.

## [0.2.0] - 2026-11-09

### Added

- Optional install-on-demand security-audit integration (ADR-0006): guidance mode during review, a scoped `quick`-profile release gate, and `standard`/`deep` audits at epic boundaries; renders `docs/SECURITY_AUDIT.md`.
- Optional install-on-demand task-breakdown and ticket skills (ADR-0007): step 2 planning with tracker-neutral task list targets; renders `docs/TASK_BREAKDOWN.md`.
- Process gates: pull requests for reviewable changes and pre-merge adversarial review (step 6), plus the security-audit release gate (step 7).
- Use-with-an-agent quickstart, upstream credits, and an MIT license (`LICENSE`, package metadata).

### Changed

- Development process mandates pull requests for all changes; direct pushes to the default branch are a process violation.
- Conditional ticket lifecycle section in the development process and a product-manager summary section in the task template.

## [0.1.0] - 2026-07-31

### Added

- Provider-neutral bootstrap CLI with `init`, `retrofit`, `inspect`, and `validate` commands.
- Native Claude Code, Codex, Pi, and OpenCode adapters.
- Progressive-disclosure documentation, ADR lifecycle, safe planning, ownership manifests, rollback, validation, examples, and cross-platform tests.
- Answers-file reference and a repository version-metadata synchronization helper.
- Optional agent-guided bounded inspection, strict typed proposals, deterministic plan-integrity identifiers, trusted-terminal human handoff, and a provider-neutral maintenance skill.

### Changed

- Expanded CLI help for safe noninteractive generation and retrofit flags.
- Added the read-only `inspect` command while preserving direct non-LLM initialization, retrofit, and validation workflows.

### Fixed

- Ignore Pi subagent runtime artifacts during unmanaged repository validation.
- Report missing ADR supersession references without validator tracebacks.
