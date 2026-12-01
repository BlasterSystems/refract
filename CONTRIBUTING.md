# Contributing to refract

Refract is instructions, not code: `BOOTSTRAP.md`, the files in `content/` and `platforms/`, and `MIGRATIONS.md`. Agents follow them literally, so a vague sentence is a bug.

## Before a pull request

- Run `python3 checks/lint.py` and `bun checks/hooks.test.mjs`. CI runs both.
- If the change affects what an agent does during setup, run the affected scenarios in `evals/` with at least one agent and say which in the pull request.
- Changing what refract writes into projects that are already set up? Add an item to the `Unreleased` section of `MIGRATIONS.md`. Examples: a withdrawn or renamed file, a changed config key or hook command, a new fact.
- Every pull request gets an independent adversarial review before merge, the same rule refract asks of the projects it sets up.

## What a version number promises

Refract is pre-1.0; a project pins the release it was set up from in `.refract.md`.

| Bump | Allowed changes |
|---|---|
| PATCH (`0.5.x`) | Wording and fixes that don't add, remove, or rename files, facts, or features. A fix that changes something refract already wrote, such as a hook command, still needs a `MIGRATIONS.md` item. |
| MINOR (`0.x.0`) | Anything else, including new files, skills, facts, or platform behaviour, and changes to safety rules or to the `.refract.md` format. Every change an update can't see by comparing files gets a `MIGRATIONS.md` item. |
| MAJOR (`1.0.0`) | Declaring the process stable. Only with explicit agreement. |

## Releasing

1. Start from a clean `main` that has passed CI.
2. In `CHANGELOG.md`, move `Unreleased` into a dated section for the new version, and leave an empty `Unreleased`.
3. In `MIGRATIONS.md`, rename `## Unreleased` to the version, for example `## 0.5.0`, if it has items.
4. Pin the README's three quick-start prompts to the new tag. `checks/lint.py` fails until the pins match the newest CHANGELOG release.
5. Run `python3 checks/lint.py` and `bun checks/hooks.test.mjs`.
6. Open the release as a pull request titled `chore(release): vX.Y.Z`, and merge it once CI passes and it has been reviewed.
7. Tag the merge commit on `main`: `git tag -a vX.Y.Z -m "Release vX.Y.Z" <commit>`, and push the tag only after a maintainer confirms. A moved tag breaks every project that recorded its commit SHA: never move or delete a release tag.
