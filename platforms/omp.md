# OhMyPi (omp)

Taken from refract 0.3.1's omp adapter (verified 2026-11-18 against omp 18.22.2). The hook was rewritten on 2026-12-01 for omp's 30-second cap on extension handlers. It was tested against a mocked hook API and omp's `pi.exec` behaviour as read from its source, not in a live omp session.

## Always

- **Instructions.** `AGENTS.md`, read natively.
- **Skills.** `.agents/skills`, read natively. omp ranks `.claude/skills` above `.agents/skills`. When Claude Code is also selected, `.claude/skills` must be a link to `.agents/skills` or an identical copy (see `claude.md`).
- **Invocation.** `/skill:<skill>`, registered automatically.
- **`.omp/RULES.md`.** Sticky rules: write it from `platforms/omp/RULES.md`.
- **`.omp/settings.json`.** Always contains `{"autolearn": {"enabled": false}}`. Auto-learn creates user-scope skills from this project's sessions, which then load into every other project. This setting is about project scope, not permissions, so it is not optional.

## Only when selected

- **Permissions.** Add `"tools": {"approvalMode": "always-ask"}` to `.omp/settings.json`. Tell the user three things:
  - Reads are approved automatically.
  - Task subagents run without approvals.
  - `.env` files are not protected.
- **Subagents.** Write `.omp/agents/architecture-reviewer.md` from `platforms/omp/architecture-reviewer.md`, and `.omp/agents/adversarial-reviewer.md` from `platforms/omp/adversarial-reviewer.md`. omp subagents run without approvals, so neither reviewer gets a shell: the adversarial reviewer verifies by reading code, not by running tests.
- **MCP.** `.omp/mcp.json`: `{"mcpServers": {"context7": {"type": "http", "url": "https://mcp.context7.com/mcp"}}}`. omp also reads the root `.mcp.json`, so when Claude Code MCP is also selected the server is declared twice. Tell the user.
- **Hooks.** omp hooks are TypeScript files. Skip the hook if there is no test command. omp caps extension handlers at 30 seconds, so the handler must not await the test command: it starts the run in the background and shows a warning for every run that fails or times out. omp's `pi.exec` stops the whole process tree at the timeout. Only one run is in flight at a time; a turn that ends during a run queues one follow-up run, so the final state is always tested. Without a UI there is nobody to tell, so the hook does nothing. Write `.omp/hooks/post/refract-check.ts` from `platforms/omp/refract-check.ts`, filled as in `BOOTSTRAP.md` step 5 (the test command goes in as a JSON string literal).

## Support row

| OhMyPi (omp) | Enabled | `AGENTS.md` | `.agents/skills` | `/skill:<skill>` | `.omp/settings.json` tools.approvalMode (reads auto-approved; task subagents run without approvals; autolearn always disabled) | `.omp/RULES.md` | `.omp/agents/*.md` | `.omp/mcp.json` | `.omp/hooks/post/refract-check.ts` (agent_end) |
