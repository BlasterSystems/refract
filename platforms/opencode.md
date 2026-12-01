# OpenCode

Taken from refract 0.3.1's OpenCode adapter (verified 2026-11-18 against OpenCode 1.19.5). The hook plugin's use of `Bun.spawn` and `client.tui.showToast` was checked against OpenCode 1.19.5 on 2026-12-01.

## Always

- **Instructions.** `AGENTS.md`, read natively.
- **Skills.** `.agents/skills`, read natively.
- **Invocation.** One slash command per skill, `.opencode/commands/<skill>.md`. Fill it as in `BOOTSTRAP.md` step 5, with two extra values for each skill: `SKILL_NAME` (the skill's folder name) and `SKILL_DESCRIPTION_JSON` (the `description` from its front matter, as a JSON-quoted string).
  - For the advisory skills (`docs-check`, `security-check`, `quality-review`, `process-check`), use `platforms/opencode/command-advisory.md`. It sets `agent: plan`, so they run read-only.
  - For every other skill, use `platforms/opencode/command.md`.
- **`opencode.json`.** Write it through a JSON serializer, merging into an existing file and showing the diff:

  ```json
  {
    "$schema": "https://opencode.ai/config.json",
    "agent": {"plan": {"permission": {"edit": "deny", "bash": "ask"}}}
  }
  ```

  These rules apply only to the `plan` agent that the advisory commands use (`agent: plan`). `edit: deny` keeps them read-only, and `bash: ask` stops them running shell commands without asking: without it, OpenCode 1.19.5 allows `plan` every shell command. They are not a project permission policy, so they are written whatever the user chose for permissions.

## Only when selected

- **Permissions.** Add this `permission` object to `opencode.json`. Tell the user that grep and shell commands can still read `.env`.

  ```json
  {"edit": "ask", "bash": "ask", "read": {"*": "allow", "*.env": "deny", "*.env.*": "deny"}}
  ```

  OpenCode applies the last matching rule, so the agent-scoped rules above must stay in place: they keep `plan` read-only over the project-level `edit: ask`.
- **Subagents.** Write `.opencode/agents/architecture-reviewer.md` from `platforms/opencode/architecture-reviewer.md`, and `.opencode/agents/adversarial-reviewer.md` from `platforms/opencode/adversarial-reviewer.md`.
- **MCP.** Add `"mcp": {"context7": {"type": "remote", "url": "https://mcp.context7.com/mcp", "enabled": true}}` to `opencode.json`.
- **Hooks.** OpenCode hooks are JavaScript plugins, the only code this setup writes. Skip the hook if there is no test command. The handler does not await the test command: it starts the run in the background and shows a warning toast for every run that fails or times out. A run is stopped after 120 seconds: the test command runs in its own process group, which gets SIGTERM and, 5 seconds later, SIGKILL, so nothing it started keeps running. Only one run is in flight at a time; a session that goes idle during a run queues one follow-up run, so the final state is always tested. Write `.opencode/plugins/refract-check.js` from `platforms/opencode/refract-check.js`, filled as in `BOOTSTRAP.md` step 5 (the test command goes in as a JSON string literal).

## Support row

| OpenCode | Enabled | `AGENTS.md` | `.agents/skills` | `.opencode/commands/<skill>.md` | `opencode.json` permission (edits and shell commands ask; Read tool denied on `.env`; grep and shell can still read) | `AGENTS.md` | `.opencode/agents/*.md` | `opencode.json` mcp | `.opencode/plugins/refract-check.js` (session.idle) |
