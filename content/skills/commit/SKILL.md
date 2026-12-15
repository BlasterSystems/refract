---
name: commit
description: Commit the current work on a feature branch with a conventional commit message, keeping the living branch document in docs/branches up to date; pushes only when the user asks.
---

# Commit

## Steps

Record-only STOP commit: during a STOP, the only commit allowed is the one that `docs/DEVELOPMENT_PROCESS.md` describes, which contains the STOP record and nothing else. For that commit, do step 1, confirm that the record holds no secret value, skip steps 2 to 5 (the review gates, the validation, and the branch document), and continue from step 6 with the record as the only staged file. Every other commit stays stopped until the user gives direction.

1. **Check the branch.** If the current branch is the default branch (or any branch the process protects), stop: create a feature branch named per the project's conventions, or ask the user. Never commit or push directly to the default branch. The one exception is committing only, never pushing: the user, after you named the branch and the rule, tells you in this conversation to commit there. A repository's first commit is the usual case.
2. **Review everything that will be committed**: `git status`, `git diff`, and `git diff --staged`. Files staged earlier are part of the commit too. Check for scratch or temporary files, debug output, and leftover artifacts: do not stage them. Remove only files that this change created; never delete any other untracked file without asking the user, because it may be their own work and git cannot restore it. Apply the `self-review` skill to the complete change unless the calling workflow already ran it on this diff. On a `FAIL` result (an unmet acceptance criterion, or an unfixed correctness, compatibility, or security finding), stop and ask the user before committing. On a `STOP` result, do not commit, push, or deploy; confirm that the one STOP record exists (`tasks/STOP-<YYYYMMDD>-<slug>.md`, `Status: OPEN`; write it from the check's report only when the check ran read-only), report it to the user with evidence, containment, and an action plan, and wait for human direction (the STOP rule in `docs/DEVELOPMENT_PROCESS.md`).
3. **Keep secrets out.** Unstage and warn about credentials, `.env` files, keys, local or personal settings, and generated secrets, whether staged earlier or not. Apply the `security-check` skill to the staged changes and stop on any CRITICAL finding or a `STOP: yes` result. If the latest independent `quality-review` verdict has `STOP: yes` or is `BLOCK`, stop as well. A CRITICAL finding is fixed and `security-check` run again; a `BLOCK` is fixed in the working tree and resolved by a fresh `quality-review` of the fixed diff. Record that fresh verdict in the task file's Review section, and in the pull request when one is open, as the review verdict record in `docs/DEVELOPMENT_PROCESS.md` defines; then the commit proceeds. A STOP waits for human direction as in step 2. A known risk that this task remediates is reported with `STOP: no` and does not stop the commit.
4. **Validate**: the `process-check` skill and the configured test command. Tell the user before committing anything that fails.

Reusing checks: when the calling workflow (for example `implement`) ran `self-review`, `security-check`, `process-check`, and the test command after its last change to any file, you may reuse those results in the applicable steps instead of running them again. Any change since then, including a fix for a review finding, means running them again; the branch document written in step 5 is the only exception. Say in the report which results you reused.
5. **Update the branch document** at `docs/branches/<branch-name>.md`, with each `/` in the branch name replaced by `-` (see `docs/branches/README.md`): update the affected sections and add one changelog entry, newest first. It is a living business document, not a git log.
6. **Stage explicitly**, file by file.
7. **Write the message** from the staged diff: `type(scope): summary`, with types such as `feat`, `fix`, `refactor`, `docs`, `test`, `chore`. Reference the ticket key when the project uses one, mention dependency or security-relevant changes when present, and add any attribution the project's rules require.
8. **Commit.**
9. **Push only when the user asked for it** (or the calling workflow, such as `implement` opening a pull request, requires it), and only the current feature branch. Never force-push without explicit confirmation.
10. **Report** the commit hash, branch, files changed, whether it was pushed, and the branch-document sections touched.
