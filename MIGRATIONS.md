# Migrations

`BOOTSTRAP.md` describes the end state of a release. This file lists what an update must also do to reach it from an older release: changes that the golden rule (`BOOTSTRAP.md` step 6) cannot see, because a key was withdrawn, a value refract wrote changed, or a path moved.

In update mode, apply every section that applies, oldest first; `BOOTSTRAP.md` ("Update mode: migration notes") says which. Rename `Unreleased` to the version before tagging a release. Each item is a separate change in the plan, with its diff shown and approved. "Refract's value" means the exact value an earlier release wrote, with the recorded facts filled in; a value the user changed is left alone and reported.

Every release that withdraws or renames something adds a section here. A release with nothing to migrate has no section.

## Unreleased

- **OpenCode, permissions off.** Releases up to 0.4.1 wrote `"permission": {"edit": "ask", "bash": "ask"}` to `opencode.json` even when permissions were not selected. If OpenCode stays selected with permissions off in this run, and `permission.edit` and `permission.bash` both still hold `"ask"`, propose removing those two keys, and `permission` if it is then empty. Tell the user this turns off OpenCode's ask-before-edit and ask-before-shell prompts for the default agent, and that selecting the permissions feature keeps them. The `plan` agent keeps `edit: deny` and gains `bash: ask` through the normal merge.
- **Claude Code and Codex hook command.** The Stop hook now runs the test command in a subshell, `( <TEST_COMMAND> )`. If `.claude/settings.json` or `.codex/hooks.json` has a Stop hook whose command is exactly refract's 0.4.x command for the recorded test command, propose replacing it with this release's command.
- **Claude Code instructions.** Re-apply the instructions rule in `platforms/claude.md`: a `CLAUDE.local.md` in the project, or a `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` in a parent folder, now leads to a project `CLAUDE.md` containing `@AGENTS.md`.
- **Claude Code `.env` deny rules.** Releases up to 0.4.1 wrote `Read(./.env)` and `Read(./.env.*)` to `permissions.deny` in `.claude/settings.json`. This release writes `Read(.env)` and `Read(.env.*)` instead, which also match nested `.env` files.
  - Permissions stay on: the merge adds the new entries; then propose removing the two old ones, which the new ones cover.
  - Permissions or Claude Code turned off in this run: propose removing the two old entries too, as refract's values for that feature.
- **`.refract.md`.** Add the `Format: 1` line, and the commit SHA after the release tag.
