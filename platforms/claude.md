# Claude Code

Checked against code.claude.com/docs/en/memory.md and skills.md on 2026-11-19. Tested with Claude Code 2.1.328 on a greenfield run: `AGENTS.md` loaded with no `CLAUDE.md`, and skills were found through the `.claude/skills` link.

## Always

- **Instructions.** Claude Code v2.1.277 and later reads `AGENTS.md` natively, but only when no `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` exists in the project or any parent folder. Check all three names, in the project and in every parent folder up to the filesystem root (read only; never write outside the project).
  - If none exists anywhere, write nothing.
  - If the project has `CLAUDE.md` or `.claude/CLAUDE.md`, one of them must contain the line `@AGENTS.md`. Propose adding it near the top of `CLAUDE.md` (or of `.claude/CLAUDE.md` when that is the only one) as an approved diff.
  - Otherwise (only a `CLAUDE.local.md`, or a file in a parent folder), create `CLAUDE.md` containing only the line `@AGENTS.md`, and tell the user which file would otherwise have hidden `AGENTS.md`. Never edit `CLAUDE.local.md` (it is personal and usually not committed) or a file outside the project.
  - The import never makes Claude read `AGENTS.md` twice, and it also covers older versions.
- **Skills.** Claude Code discovers skills only under `.claude/skills/<name>/SKILL.md`, never `.agents/skills/`.
  - If `.claude/skills` does not exist, create it as a relative symbolic link to `.agents/skills`.
  - If the link cannot be created (for example on Windows without developer mode), or `.claude/skills` already exists as a folder, copy each refract skill into it instead. Skills in it that refract did not create are handled by `BOOTSTRAP.md` step 6: one with the same name as a refract skill is set aside, and all others are left alone.
  - Record which option you used in `.refract.md`.
- **Invocation.** `/<skill>`.

## Only when selected

All of these go in `.claude/settings.json`. Merge into an existing file through a JSON serializer and show the diff. Never rewrite a file by hand, and never drop keys you did not add.

- **Permissions.** `"permissions": {"deny": ["Read(.env)", "Read(.env.*)"]}`. A bare file name follows gitignore rules and matches at any depth at or under the folder Claude Code starts in, so nested `.env` files are covered too; `./.env` would match only the one in that folder. Tell the user to start Claude Code at the project root: started in a subfolder, the rules do not cover `.env` files above it (code.claude.com/docs/en/permissions, checked 2026-12-01).
- **Hooks.** A `Stop` hook that blocks once when the configured test command fails. Skip it if there is no test command. Put the shell command below into a JSON string with a serializer, because the test command may contain quotes:

  ```json
  {"hooks": {"Stop": [{"hooks": [{"type": "command", "timeout": 120, "command": "<COMMAND>"}]}]}}
  ```

  where `<COMMAND>` is `platforms/claude/stop-hook.sh` from the source, filled as in `BOOTSTRAP.md` step 5, without its final newline.

  The `stop_hook_active` check stops an endless fix loop: on a turn a hook already continued, it lets Claude stop. The parentheses run the test command in a subshell, so an `exit` inside it cannot end the hook early, and the redirect silences every command in it, not only the last one. The line break before `)` keeps a `#` comment in the test command from swallowing the parenthesis; the command is two lines, and the JSON string holds that line break.
- **Subagents.** Write `.claude/agents/architecture-reviewer.md` from `platforms/claude/architecture-reviewer.md`, and `.claude/agents/adversarial-reviewer.md` from `platforms/claude/adversarial-reviewer.md`. The adversarial reviewer may run shell commands, to run tests; Claude Code still asks before each one unless the user's permissions allow it.
- **MCP.** `.mcp.json`: `{"mcpServers": {"context7": {"type": "http", "url": "https://mcp.context7.com/mcp"}}}`.

## Support row

| Claude Code | Enabled | `AGENTS.md` (native, or `@AGENTS.md` in `CLAUDE.md`) | `.claude/skills` → `.agents/skills` | `/<skill>` | `.claude/settings.json` (reads of `.env` files denied at any depth) | `AGENTS.md` | `.claude/agents/*.md` | `.mcp.json` | `.claude/settings.json` Stop hook |
