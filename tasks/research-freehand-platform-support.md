# Research: FreeHand as a first-class refract platform

- **Status:** Proposed
- **Date:** 2026-12-04
- **Target release:** refract 0.6.0 (minor: new platform behaviour)
- **Upstream:** [`microsoft/FreeHand`](https://github.com/microsoft/FreeHand) at commit
  `024c3fa41d5a5ea46b91c17c9b777a5a645e5fc0` (v0.1.2, 2026-12-04)
- **Local smoke:** `freehand 0.1.1`, Linux, 2026-12-04 (offline discovery only)
- **Verdict:** Add `freehand` as a selectable platform. FreeHand already consumes refract's
  portable core natively (`AGENTS.md` and `.agents/skills`), so **no platform-specific
  files are written**. The work is a platform note, bootstrap/documentation updates, a
  discovery eval, and a minor release. The active setup path has no adapter or generator
  step; the old `src/refract` tree is a CLI-era artifact. The active surface is
  `BOOTSTRAP.md`, `content/`, and `platforms/`.

---

## 1. Executive summary

FreeHand is an agent harness with one `bash` tool, no sandbox, and no approval prompt.
It deliberately leaves planning, tools, timeouts, and context management to the model.
Its extension surfaces are nevertheless enough to load all of refract:

| Refract need | FreeHand mechanism | Extra file? |
|---|---|---|
| Project instructions | `AGENTS.md` from the git root down to the current directory; `CLAUDE.md` only where a directory has no `AGENTS.md` | No |
| Skills | `.agents/skills/<name>/SKILL.md`, and `.freehand/skills/`, in a trusted folder | No |
| Slash invocation | `/skill-name` expands to “Use the `name` skill: read `<path>` first and follow it.” | No |
| Permissions | None: no sandbox, no approval prompt, commands run as the user | No (unsupported) |
| Hooks | User-level only: `hooks` in `~/.freehand/config.json` | No (unsupported) |
| Subagents | None: FreeHand has no subagent tool | No (unsupported) |
| MCP | User-level only: `mcp_servers` in `~/.freehand/config.json`; the model reaches servers from `bash` | No (unsupported) |

Consequences for refract:

1. Selecting FreeHand adds **no generated platform directory** and no configuration
   merge. The plan is the portable core plus `AGENTS.md`, exactly as for the simplest
   existing platform.
2. The optional features are **not expressible in a project**. Refract must not write
   `~/.freehand`, must not invent a project config file, and must not pretend that
   permissions, hooks, subagents, or MCP were installed.
3. FreeHand's trust gate is a real lifecycle caveat: project `AGENTS.md` and project
   skills load only in a folder the user has trusted. Headless runs do not ask.
4. A running session does not see files created later. The user must start a new
   FreeHand session after the setup (and after later platform changes).

---

## 2. Evidence: what FreeHand loads and ignores

All paths below are from the upstream source at the revision named above.

### 2.1 Project instructions

`src/freehand/session.py`:

- `PROJECT_FILES = ("AGENTS.md", "CLAUDE.md")` and `project_files()` walk from the
  repository root down to the current directory, taking the first existing name in each
  directory. `AGENTS.md` therefore wins where both exist.
- `context_block()` puts the resulting files in the first message under
  `<project_instructions>`.
- `user_file()` adds `$FREEHAND_HOME/AGENTS.md` (default `~/.freehand/AGENTS.md`) before
  the project files.

`docs/usage.md` (“What the model is given”) states the same contract.

**Implication:** refract's root `AGENTS.md` is native. No `CLAUDE.md` shim, no import
line, no copy is needed. A project-local `CLAUDE.md` is not required and would only be
read where a directory has no `AGENTS.md`.

### 2.2 Skills

`src/freehand/session.py`:

- `skill_dirs()` looks in:
  1. `$FREEHAND_HOME/skills/`;
  2. for a trusted project, `<git-root>/.agents/skills` and `<git-root>/.freehand/skills`;
  3. then the same two under the current directory, when it differs.
- `skills()` reads each `*/SKILL.md`, parses `name` and `description` with
  `front_matter()`, and de-duplicates by name (later directories win).
- `front_matter()` supports simple `key: value`, quoted values, and `>`/`|` blocks.
  Refract's skills use the simple form, so they parse.
- `context_block()` lists each skill's name, description, and path in `<skills>`.

`docs/usage.md` (“Skills”) documents the same search order and says the model is told
each skill's name, description, and path, and reads the file when a task matches.

**Implication:** `.agents/skills` is native. No `.claude/skills` link, no copy, and no
`.freehand/skills` mirror is needed. Do not add a second copy: it would create two
sources of truth.

### 2.3 Slash invocation

`src/freehand/usercommands.py`:

- `available()` includes every skill whose lower-case name matches
  `[a-z0-9][a-z0-9_-]{0,39}`.
- `expand()` turns `/name args` for a skill into:

  ```text
  Use the `name` skill: read <path> first and follow it.

  <args>
  ```

- Built-in commands (`/init`, `/review`, model/effort/theme/etc.) take precedence; none
  collide with refract's skill names.

**Implication:** no `.freehand/commands/<skill>.md` files are needed. Refract's skills
are already slash-invocable. Do not generate command files: they would be a second,
drifting copy of the skill invocation.

### 2.4 Trust

`src/freehand/session.py` and `src/freehand/cli.py`:

- A folder's trust is stored under `projects` in `$FREEHAND_HOME/config.json`.
- The first interactive session in an untrusted folder asks
  “Do you trust the files in this folder?”.
- `context_block(..., project=False)` omits project `AGENTS.md` and project skills when
  the folder is not trusted.
- Headless `freehand -p` does not ask; it runs without project instructions and prints a
  warning when the folder has them.
- `freehand skills` uses the same trust decision.

**Implication:** the setup must tell the user to trust the project once. A headless
setup run cannot rely on project instructions or skills. Verification should use an
interactive `freehand` session, or a pre-seeded trusted folder for offline checks.

### 2.5 Optional capabilities

| Capability | FreeHand behaviour | Refract treatment |
|---|---|---|
| Permissions | No sandbox and no approval prompt; commands run with the user's permissions and environment. `pre_bash` hooks can block, but only from the user's global config. | **Unsupported.** Do not write a policy. Warn that `.env` files and credentials are readable. Recommend a container for untrusted code. |
| Hooks | `hooks` are configured only in `$FREEHAND_HOME/config.json`, with `on_session_start`, `pre_bash`, `post_bash`, and `post_turn`. They are global to the user, not project-scoped. | **Unsupported.** Do not write the user's config. A project cannot ship a hook. |
| Subagents | No subagent tool; the harness is one model loop with one `bash` tool. | **Unsupported.** `quality-review` must use a fresh FreeHand session (or another read-only agent). |
| MCP | `mcp_servers` live only in `$FREEHAND_HOME/config.json`. The model reaches a server from `bash`; there is no project MCP file. | **Unsupported.** Do not write `.mcp.json`; FreeHand ignores it. The user may configure Context7 themselves with `freehand mcp add`. |

### 2.6 Offline discovery smoke

A temporary project with one `AGENTS.md` and one `.agents/skills/demo/SKILL.md` was
checked with the installed CLI:

```text
$ FREEHAND_HOME=<tmp-home> freehand skills
demo  Demo skill for discovery.
    <tmp>/proj/.agents/skills/demo/SKILL.md
```

With the project removed from `projects` in the temporary `config.json`, the same
command printed “This folder is not trusted, so its own skills are left out.” This
confirms both the native discovery and the trust gate without a model or network call.

---

## 3. Gap analysis

| Capability | FreeHand today | Refract 0.5.0 | Gap |
|---|---|---|---|
| Platform selection | Reads the portable core natively | `BOOTSTRAP.md` lists `claude`, `codex`, `opencode`, `omp` | Add `freehand` |
| Instructions | `AGENTS.md` native | Writes `AGENTS.md` | None |
| Skills | `.agents/skills` native | Writes `.agents/skills` | None |
| Invocation | `/<skill>` native | Skills are Agent Skills | None |
| Platform files | None needed | Platform note can ask for none | Add a no-file note |
| Support table | — | Generated from each note's support row | Add a row |
| Permissions | No policy | Optional feature | Document unsupported |
| Hooks | User-level only | Optional feature | Document unsupported |
| Subagents | None | Optional feature | Document unsupported |
| MCP | User-level only | Optional feature | Document unsupported |
| Trust | Folder must be trusted | No platform note yet | Document the trust step |
| Session start | Files are read at session start | Setup can finish mid-session | Tell the user to start a new session |
| Checks | — | `checks/lint.py` | Add a FreeHand discovery eval; optionally harden neutrality checks |
| Release | — | 0.5.0 | Minor bump to 0.6.0 |

---

## 4. Proposed support contract

### 4.1 Platform key and display name

- Key: `freehand` (lower-case, like `claude`, `codex`, `opencode`, `omp`).
- Display name: `FreeHand` in the support table and README.
- Source file: `platforms/freehand.md`.
- No `platforms/freehand/` directory: there are no platform-specific files.

### 4.2 Support row

```markdown
| FreeHand | Enabled | `AGENTS.md` | `.agents/skills` | `/<skill>` | Not supported (no sandbox or approval prompt; commands run as the user) | `AGENTS.md` | Not supported (no subagent tool) | Not supported (user-level only) | Not supported (user-level only) |
```

Column mapping:

| Column | Value | Reason |
|---|---|---|
| Platform | `FreeHand` | Display name |
| Selection | `Enabled` | The note's row is only included when selected |
| Instructions | `AGENTS.md` | Native, root-to-cwd |
| Skills | `.agents/skills` | Native, trusted folder only |
| Skill invocation | `/<skill>` | Native user command expansion |
| Permissions | Not supported | No sandbox or approval prompt |
| Rules | `AGENTS.md` | No separate rules file |
| Subagents | Not supported | No subagent tool |
| MCP | Not supported (user-level only) | `mcp_servers` only in user config |
| Agent hooks | Not supported (user-level only) | `hooks` only in user config |

### 4.3 Optional feature policy

- **permissions:** Unsupported. Do not write a project policy. Tell the user commands
  run with their permissions, `.env` files are not protected, and untrusted code should
  run in a container or VM. A user-level `pre_bash` hook can block commands, but it is
  global and out of scope.
- **hooks:** Unsupported. Do not write `$FREEHAND_HOME/config.json`. If the user wants
  an end-of-turn test, they can add a `post_turn` hook themselves; refract does not.
- **subagents:** Unsupported. The adversarial review runs in a fresh FreeHand session.
  `quality-review` already describes that fallback.
- **MCP:** Unsupported as a project file. Do not write `.mcp.json`; FreeHand does not
  read it. If the user wants Context7, they add it themselves with `freehand mcp add`.
  The model can then reach it from `bash`.

### 4.4 Behavioural caveats to report to the user

1. **Trust the folder.** FreeHand asks on the first interactive session. Project
   `AGENTS.md` and project skills are loaded only after “Yes”. Headless runs do not ask.
2. **Start a new session after setup.** FreeHand builds the first message and skill list
   when a session starts. A session that was already open will not see the new
   `AGENTS.md` or skills.
3. **`disable-model-invocation` is ignored.** The deploy skills' own “run only when the
   user explicitly asks” rule is the guard.
4. **No sandbox.** Commands run as the user; no approval prompt. Use a container for
   untrusted code.
5. **No project-level hooks, subagents, permissions, or MCP.** The support table says
   “Not supported”; the platform note explains the user-level alternatives.

---

## 5. Design decisions

### 5.1 Native core only; no adapter artifacts

**Decision:** `platforms/freehand.md` asks for no files beyond the portable core.

**Why:** FreeHand already discovers `AGENTS.md` and `.agents/skills`. Any additional
file would either be ignored or create a second source of truth. The smallest correct
integration is the one FreeHand already implements.

**Rejected alternatives:**

- **Create `.freehand/commands/<skill>.md`.** Rejected: skills are already
  slash-invocable; command files duplicate the skill text and drift.
- **Create `.freehand/skills/<skill>/SKILL.md`.** Rejected: `.agents/skills` is the
  canonical location; a second copy would drift.
- **Create `.freehand/config.json`.** Rejected: FreeHand does not read project config.
- **Create `.mcp.json`.** Rejected: FreeHand does not read it; MCP is user-level.
- **Create a `CLAUDE.md` with `@AGENTS.md`.** Rejected: FreeHand reads `AGENTS.md`
  natively; the import is a Claude Code convention.
- **Symlink `.claude/skills`.** Rejected: FreeHand does not read `.claude/skills`.
- **Ship a FreeHand extension/plugin.** Rejected: no need, and it would add a
  supply-chain and ownership surface. FreeHand's own philosophy is one `bash` tool.

### 5.2 Keep the portable core provider-neutral

FreeHand adds a new platform path (`.freehand/`). The portable core must not mention it.
Hardening:

- Add `.freehand/` to `checks/lint.py`'s `check_neutral_core` banned tokens.
- Add `.freehand/` to `content/skills/process-check/SKILL.md` check 5's banned list.
- Add `~/.freehand` / `$FREEHAND_HOME` to the user-level directory lists in
  `BOOTSTRAP.md` rule 4 and `process-check` check 9.
- Keep all FreeHand-specific paths in `platforms/freehand.md`.

### 5.3 Trust and session lifecycle are part of the platform contract

Refract cannot write the trust decision (it is user-level state). It must tell the user
to run FreeHand interactively once, accept the trust prompt, and start a new session
after the setup. The platform note and the final report both say this.

### 5.4 Feature support is “not selected” rather than “fake native”

When a user selects a feature FreeHand cannot express, the setup must not create an
inert file. It should report “FreeHand does not support this feature” and leave the
feature off for that platform. If another selected platform supports it, the feature
stays on for that platform.

---

## 6. Implementation plan

### File inventory

| Action | Path | Purpose |
|---|---|---|
| Create | `platforms/freehand.md` | The platform note: native discovery, trust, invocation, unsupported features, support row. No companion directory. |
| Change | `BOOTSTRAP.md` | Add `freehand` to platform choices; add `.freehand/` to existing-mode detection; add `~/.freehand` / `$FREEHAND_HOME` to the no-write rule; update the hook caveat. |
| Change | `README.md` | Add FreeHand to the supported harnesses and quick-start agent list; update the three release pins. |
| Change | `content/docs/PLATFORM_SUPPORT.md` | Explain that FreeHand consumes the core natively and has no project-scoped optional features. |
| Change | `content/skills/process-check/SKILL.md` | Add `.freehand/` to the neutral-token list and `~/.freehand` / `$FREEHAND_HOME` to the user-level directory list. |
| Change | `checks/lint.py` | Add `.freehand/` to the neutral-core token check; add a platform-note/support-row check. |
| Change | `evals/prepare.py` | Add the `freehand` scenario (reuse the greenfield fixture). |
| Change | `evals/check.py` | Add the `freehand` result checks and optional `freehand skills` discovery check. |
| Change | `evals/README.md` | Document the scenario, prompt, answers, and expected result. |
| Change | `CHANGELOG.md` | Record the new platform under `[Unreleased]`, then release 0.6.0. |
| No change | `MIGRATIONS.md` | No existing project file or config key changes; FreeHand writes no files. |
| No change | `checks/hooks.test.mjs` | FreeHand has no hook. |
| No change | `content/skills/refract/SKILL.md` | The maintenance skill is platform-agnostic. |
| No change | `content/AGENTS.md` | The portable core is already provider-neutral. |

### Phase 0 — Confirm the contract

- [ ] Re-run the offline discovery smoke against the target FreeHand release.
- [ ] Record `freehand --version` and the upstream commit in the platform note.
- [ ] Confirm the trust behaviour in an interactive session and in a headless run.
- [ ] Confirm that a new session sees newly written `AGENTS.md` and skills, while an
      already-running session does not.

### Phase 1 — Platform note

- [ ] Create `platforms/freehand.md`.
  - Header and verification line.
  - `## Always`:
    - instructions (`AGENTS.md`, root-to-cwd, `CLAUDE.md` fallback per directory);
    - trust (first interactive session, headless caveat, `freehand skills`);
    - skills (`.agents/skills`, `.freehand/skills`, no link/copy);
    - invocation (`/<skill>`, no command files);
    - session start (start a new session after setup);
    - `disable-model-invocation` ignored (deploy skills self-guard).
  - `## Only when selected`:
    - permissions unsupported (no sandbox/approval, `.env` not protected, container);
    - hooks unsupported (user-level `hooks` only, never write);
    - subagents unsupported (fresh session for `quality-review`);
    - MCP unsupported as project config (user-level `mcp_servers`, never write).
  - `## Support row` with the 10-column row above.
- [ ] No `platforms/freehand/` directory. The note references no files.
- [ ] Do not add a placeholder: the note is not rendered into the target.

### Phase 2 — Bootstrap and documentation

- [ ] `BOOTSTRAP.md`
  - Rule 4: add `~/.freehand` (and `$FREEHAND_HOME`) to the global agent folders.
  - Step 1: add `.freehand/` to the `existing` mode detection.
  - Step 3: add `freehand` to the platform list.
  - Step 3: state that FreeHand supports none of the four optional features, so the
    platform note governs.
  - Step 6: state that FreeHand writes no platform configuration; no merge case.
  - Step 8: add FreeHand to the hook caveat: no project hook, so the test command will
    not run automatically.
- [ ] `README.md`
  - Add FreeHand to the “native setup for …” list.
  - Add FreeHand to “Open your agent (…)”.
  - Update the three quick-start pins to the new release.
  - Optionally note in the “Platform files” row that FreeHand needs no platform files.
- [ ] `content/docs/PLATFORM_SUPPORT.md`
  - Add a sentence to the Portable Core paragraph: FreeHand consumes the core natively
    and writes no platform files.
  - Add a sentence to Optional Features: FreeHand has no project-scoped permissions,
    hooks, subagents, or MCP configuration.
- [ ] `content/skills/process-check/SKILL.md`
  - Add `.freehand/` to the neutral-token list in check 5.
  - Add `~/.freehand` / `$FREEHAND_HOME` to the user-level directory list in check 9.
- [ ] `content/skills/refract/SKILL.md`
  - No change expected; it is platform-agnostic.
- [ ] `content/AGENTS.md`
  - No change; the core is already provider-neutral.

### Phase 3 — Checks and evals

- [ ] `checks/lint.py`
  - Add `.freehand/` to `check_neutral_core`.
  - Add a small `check_platform_notes()` that verifies each top-level
    `platforms/*.md` has a `## Support row` with one table row and a non-empty first
    cell. This catches a missing or malformed row.
  - Keep `check_placeholders()` as is; `platforms/freehand.md` has no placeholders and
    is excluded from the top-level render check.
  - Keep `check_stop_hooks()` as is; FreeHand has no hook.
- [ ] `evals/prepare.py`
  - Add a `freehand` scenario (reuse the `greenfield` fixture; the platform answer is
    the only difference).
- [ ] `evals/check.py`
  - Add `freehand(target, record)`:
    - `.refract.md` records `- Platforms: freehand`;
    - `.agents/skills` exists and contains every skill;
    - no `.claude/`, `.codex/`, `.opencode/`, `.omp/` directory was created;
    - no `CLAUDE.md` was created;
    - optionally, with `freehand` installed, run `freehand skills` under a temporary
      `FREEHAND_HOME` whose `config.json` trusts the fixture, and assert that every
      skill name appears.
- [ ] `evals/README.md`
  - Add the scenario, the prompt, the answers, and the expected result.
- [ ] `checks/hooks.test.mjs`
  - No change; FreeHand has no hook.

### Phase 4 — Release

- [ ] `CHANGELOG.md`
  - Under `[Unreleased]`, add `### Added`:
    “FreeHand as a selectable platform. FreeHand natively loads `AGENTS.md` and
    `.agents/skills` from a trusted project, so selecting it writes no platform-specific
    files. Its platform note records that permissions, hooks, subagents, and MCP are not
    project-configurable there.”
- [ ] `MIGRATIONS.md`
  - No section: no existing project file or config key changes, and FreeHand writes no
    files. The shared `content/docs/PLATFORM_SUPPORT.md` change is a normal content
    update, not a migration.
- [ ] `README.md`
  - Pin the three quick-start prompts to the new tag.
- [ ] Release `0.6.0` (minor). Do not tag until the checks and the eval pass.
- [ ] After tagging, run the upgrade prompt in a project that selected FreeHand to
      confirm the no-op second run.

### Phase 5 — Verification

Run in this order:

1. `python3 checks/lint.py`
2. `bun checks/hooks.test.mjs`
3. `python3 evals/prepare.py freehand /tmp/refract-eval/freehand`
4. Run the greenfield prompt in that fixture with platform `freehand`, all features off.
5. `python3 evals/check.py freehand /tmp/refract-eval/freehand`
6. Commit the fixture result and run the same prompt again; confirm `--rerun` is clean.
7. Manual discovery smoke in the fixture:
   - `FREEHAND_HOME=<tmp> freehand skills` lists all refract skills.
   - `FREEHAND_HOME=<tmp> freehand` in the fixture shows the trust prompt; answer yes.
   - Start a new session and confirm `AGENTS.md` and the skills are loaded.
8. Negative checks:
   - In an untrusted copy, `freehand skills` hides project skills.
   - No command writes under `~/.freehand`, `$FREEHAND_HOME`, or `$HOME`.
   - Selecting every optional feature writes no project files and reports “not
     supported”.
   - `git status` in the target shows only the expected portable core and platform
     files.

---

## 7. Test matrix

| Layer | Test | Needs | Expected |
|---|---|---|---|
| Repository lint | `python3 checks/lint.py` | Python 3.12 | PASS; no new placeholders, platform files referenced, support row valid |
| Hook tests | `bun checks/hooks.test.mjs` | Bun | PASS; unchanged |
| Discovery | `freehand skills` in a trusted fixture | FreeHand CLI, no model | Every skill listed |
| Trust negative | `freehand skills` in an untrusted fixture | FreeHand CLI | “This folder is not trusted” |
| Setup eval | `evals/prepare.py freehand` + agent | Agent + model | `.refract.md` records `freehand`; no platform dirs |
| Re-run | `evals/check.py freehand ... --rerun` | Same | No changes |
| Manual session | New FreeHand session in the fixture | FreeHand + model | `AGENTS.md` and skills visible |
| Regression | Existing greenfield/brownfield/update/legacy evals | Agent + model | Unchanged |

---

## 8. Risks and open questions

1. **Version drift.** FreeHand is pre-1.0 and moves quickly. The platform note must
   record the verified version and date, and the discovery smoke must be re-run when
   FreeHand changes its skill or trust behaviour. Contract checks must assert layout,
   not a version number.
2. **Trust is user-level state.** Refract cannot make a project trusted. The setup must
   tell the user to run FreeHand interactively once; a headless setup cannot verify the
   loaded instructions.
3. **Session-start snapshot.** FreeHand builds the first message and skill list at
   session start. The setup must tell the user to start a new session; otherwise the
   current session will not see the new files.
4. **`disable-model-invocation` is ignored.** The deploy skills can be invoked by the
   model. The skills' own “run only when the user explicitly asks” rule is the guard.
   This matches OpenCode's documented behaviour and should be stated in the platform
   note.
5. **No sandbox.** FreeHand's security model is “commands run as you”. Refract must not
   imply that permissions or `.env` protection were installed. The platform note must
   say this plainly.
6. **No project-level hooks/MCP/subagents.** A user can configure these globally, but
   refract must not write user-level files. The support table says “Not supported
   (user-level only)”.
7. **Name style.** The upstream repository is `microsoft/FreeHand`; its README uses
   “Freehand” in prose. The plan uses `FreeHand` for the display name and `freehand`
   for the key. If the project prefers `Freehand`, only the display strings change; the
   key stays `freehand`.
8. **No adapter code.** Refract 0.5.0 has no active adapter layer; the old `src/refract`
   tree is a CLI-era artifact. Do not add Python code for this platform. The change is
   documentation and bootstrap data.

---

## 9. Acceptance criteria

- [ ] `platforms/freehand.md` exists, is verified against a named FreeHand version and
      date, and contains the support row above.
- [ ] `BOOTSTRAP.md` offers `freehand` and treats `.freehand/` as an existing project
      setup; it forbids writing to `~/.freehand` / `$FREEHAND_HOME`.
- [ ] `README.md` lists FreeHand in the supported harnesses and the quick-start agent
      list, and its pins match the release.
- [ ] `content/docs/PLATFORM_SUPPORT.md` explains that FreeHand consumes the core
      natively and has no project-scoped optional features.
- [ ] `content/skills/process-check/SKILL.md` and `checks/lint.py` keep `.freehand/`
      out of the portable core.
- [ ] A FreeHand setup writes only the portable core: `AGENTS.md`, `docs/`, `tasks/`,
      `.agents/skills/`, `.refract.md`, and no platform directory.
- [ ] `freehand skills` lists every refract skill in a trusted fixture.
- [ ] The greenfield/freehand eval passes, and the second run is a no-op.
- [ ] `python3 checks/lint.py` and `bun checks/hooks.test.mjs` pass.
- [ ] The release is a minor bump (0.6.0) and no migration item is required.

---

## 10. References

- FreeHand source: `microsoft/FreeHand` at
  `024c3fa41d5a5ea46b91c17c9b777a5a645e5fc0` (v0.1.2).
- `src/freehand/session.py` — `project_files`, `front_matter`, `skill_dirs`,
  `skills`, `context_block`, `trust`.
- `src/freehand/usercommands.py` — skill discovery and `/name` expansion.
- `src/freehand/hooks.py` — user-level hooks and events.
- `src/freehand/mcp.py` — user-level MCP servers.
- `docs/usage.md` — “What the model is given”, “Skills”, “Headless runs”.
- `docs/config.md` — `$FREEHAND_HOME` layout, `mcp_servers`.
- `docs/security.md` — no sandbox, trust model, repository content as untrusted input.
- Refract: `BOOTSTRAP.md`, `platforms/*.md`, `content/docs/PLATFORM_SUPPORT.md`,
  `checks/lint.py`, `evals/`.
