# Migrations

`BOOTSTRAP.md` describes the end state of a release. This file lists what an update must also do to reach it from an older release: changes that the golden rule (`BOOTSTRAP.md` step 6) cannot see, because a key was withdrawn, a value refract wrote changed, or a path moved.

In update mode, apply every section that applies, oldest first; `BOOTSTRAP.md` ("Update mode: migration notes") says which. Before tagging a release, rename `Unreleased` to the version, and pin the README's three quick-start prompts to the new tag: the upgrade prompt only works with a release whose `BOOTSTRAP.md` has these sections. Each item is a separate change in the plan, with its diff shown and approved. "Refract's value" means the exact value an earlier release wrote, with the recorded facts filled in; a value the user changed is left alone and reported.

Every release that withdraws or renames something adds a section here. A release with nothing to migrate has no section.

## Unreleased

- **OpenCode, permissions off.** Releases up to 0.4.1 wrote `"permission": {"edit": "ask", "bash": "ask"}` to `opencode.json` even when permissions were not selected. If OpenCode stays selected with permissions off in this run, and `permission.edit` and `permission.bash` both still hold `"ask"`, propose removing those two keys, and `permission` if it is then empty. Tell the user this turns off OpenCode's ask-before-edit and ask-before-shell prompts for the default agent, and that selecting the permissions feature keeps them. The `plan` agent keeps `edit: deny` and gains `bash: ask` through the normal merge.
- **Claude Code and Codex hook command.** The Stop hook now runs the test command in a subshell, `( <TEST_COMMAND> )`. If `.claude/settings.json` or `.codex/hooks.json` has a Stop hook whose command is exactly refract's 0.4.x command for the recorded test command, propose replacing it with this release's command.
- **Claude Code instructions.** Re-apply the instructions rule in `platforms/claude.md`: a `CLAUDE.local.md` in the project, or a `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` in a parent folder, now leads to a project `CLAUDE.md` containing `@AGENTS.md`.
- **Claude Code `.env` deny rules.** Releases up to 0.4.1 wrote `Read(./.env)` and `Read(./.env.*)` to `permissions.deny` in `.claude/settings.json`. This release writes `Read(.env)` and `Read(.env.*)` instead, which also match nested `.env` files.
  - Permissions stay on: the merge adds the new entries; then propose removing the two old ones, which the new ones cover.
  - Permissions or Claude Code turned off in this run: propose removing the two old entries too, as refract's values for that feature.
- **New facts.** Confirm two facts that older records lack: the default branch and the issue tracker (`BOOTSTRAP.md` step 2). `AGENTS.md` gains a "Default branch" line; it arrives through step 6, as a replacement or, for an edited file, a three-way merge.
- **`.refract.md`.** Add the `Format: 1` line, and the commit SHA after the release tag.

## From 0.3.x (the Python CLI)

Legacy mode (`BOOTSTRAP.md` step 1) applies this section once, before the sections above. The record built from `.refract/manifest.json` already makes every file the CLI wrote either a refract file to update or a withdrawn file to set aside. What the record cannot show:

- **Hook entries that call the CLI.** In `.claude/settings.json` and `.codex/hooks.json`, a `Stop` hook whose command mentions `.refract/bin/agent-check` can no longer run anything useful. Propose removing that entry; if hooks stay on, this release's hook takes its place.
- **The git hook launcher.** `setup-hooks.sh` installed a launcher at `$(git rev-parse --git-path hooks)/pre-commit`, marked by the line `# refract pinned pre-commit launcher`. If that file holds the marker, show it and propose deleting it. It is untracked, inside `.git`, so it can't be set aside with `git mv`. A `pre-commit` without the marker is the user's: leave it.
  - The launcher refuses every commit once any file it pins changes: `.githooks/pre-commit`, `.refract/bin/validate`, `.refract/bin/docs-check`, and `.refract/config.json`. Those four are withdrawn files, so propose them and the launcher together. If the user keeps the launcher, keep all four too, and say why.
  - In a linked worktree, or with a custom `GIT_DIR`, the hooks folder can be outside the target root. Then don't delete it: show the user the path and the command, and let them decide (rule 4).
- **`core.hooksPath`.** If `git config --get core.hooksPath` is `.githooks`, propose `git config --unset core.hooksPath`; otherwise leave it. The config can be shared with other worktrees; if `git rev-parse --git-common-dir` is outside the target root, show the command to the user instead of running it.
- **CLI state.** Propose setting aside `.refract/manifest.json`, which the manifest doesn't list itself, once `.refract.md` is written.
- **Facts from `.refract/config.json`.** Map `project.name`, `project.description`, `project.languages` and `components` (joined with commas), `commands.build`, `commands.test`, `commands.run` (`null` becomes `Not configured`), and `ticket_prefix`. Platforms come from `features.requested.platforms`, without `pi`. Features are per platform in `features.effective_by_platform`, and refract 0.4+ sets each feature once for the whole project. Propose a feature as on when it is on for any selected platform, and list the platforms where it was off. `agents` is the CLI's name for subagents, and `github` and `scheduled_audit` no longer exist (see the withdrawn files). The user confirms each, as in any update.
- **Pi.** Refract dropped Pi support in 0.4.0. If the config lists `pi`, tell the user; Pi gets nothing from this release.
