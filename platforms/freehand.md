# FreeHand

Checked against FreeHand 0.1.2 (`microsoft/FreeHand` commit `024c3fa41d5a5ea46b91c17c9b777a5a645e5fc0`, 2026-12-04) and smoke-tested with the installed `freehand` 0.1.1 on 2026-12-04. Re-check the discovery paths and record the exact CLI version when FreeHand changes them.

## Always

- **Instructions.** `AGENTS.md` is read natively. FreeHand loads every `AGENTS.md` from the repository root down to the current directory, and uses `CLAUDE.md` only in a directory that has no `AGENTS.md`. Write nothing; the root `AGENTS.md` is enough.
- **Trust.** The first interactive session in a folder asks whether to trust it. Project `AGENTS.md` and project skills load only after the user answers yes. A headless `freehand -p` run in a folder that has not been trusted does not ask and leaves them out. Tell the user to run `freehand` in the project once and accept the prompt; `freehand skills` shows which skills a session here would load.
- **Skills.** `.agents/skills/<name>/SKILL.md` is read natively, and so is `.freehand/skills`; no link or copy is needed. Do not create a `.claude/skills` link for FreeHand.
- **Invocation.** `/<skill>`. FreeHand expands a skill name to a request to read that skill's file first and follow it. No command files are needed.
- **Session start.** FreeHand builds the first message, including the skill list, when a session starts. Start a new session after setup; an already-running session does not see files created later.
- **Deploy skills.** FreeHand ignores `disable-model-invocation`. The skills' own rule — run only when the user explicitly asks — is the guard.

## Only when selected

FreeHand supports none of the four optional features as project files. Selecting one writes nothing; explain the limitation and leave it off for FreeHand. If another selected platform supports the feature, keep it on for that platform.

- **Permissions.** Unsupported. FreeHand has no sandbox and no approval prompt: every command runs with the user's permissions and environment, and `.env` files are not protected. A user-level `pre_bash` hook can refuse a command, but it is global and not installed by refract. For code you do not trust, use a container or VM.
- **Hooks.** Unsupported. Hooks are configured only in `$FREEHAND_HOME/config.json` (default `~/.freehand/config.json`) and apply to the user's sessions, not to this project. Never write that file. If the user wants a test at the end of a turn, they add a `post_turn` hook themselves.
- **Subagents.** Unsupported. FreeHand has no subagent tool. The `quality-review` skill's fallback applies: run the adversarial review in a fresh FreeHand session, not in the context that wrote the change.
- **MCP.** Unsupported as a project file. MCP servers live only in `$FREEHAND_HOME/config.json`; the model reaches them from `bash`. Never write a project `.mcp.json`. If the user wants Context7, they add it themselves with `freehand mcp add`.

## Support row

| FreeHand | Enabled | `AGENTS.md` | `.agents/skills` | `/<skill>` | Not supported (no sandbox or approval prompt; commands run as the user) | `AGENTS.md` | Not supported (no subagent tool) | Not supported (user-level only) | Not supported (user-level only) |
