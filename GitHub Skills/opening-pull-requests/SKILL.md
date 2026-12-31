---
name: opening-pull-requests
description: Use when somebody wants a pull request (PR, merge request) opened, drafted, described, retitled, relabelled or updated on GitHub, or finished work has to go up for review.
---

# Pull Request Opening

Open a pull request that a reviewer can judge without asking you anything. **Say only what the diff does and what you really ran.**

**Needs** the skill `opening-issues`, in the folder beside this one: `work.py` is its `scripts/work.py` (use the full path, commands in its [tools](../opening-issues/references/tools.md)), and its [standards](../opening-issues/references/standards.md) hold the titles, criteria and labels. Read them first.

> [The checklist](references/checklist.md) says how sure each part is.

## Procedure for Every Pull Request

1. **Look at the repository**: `work.py repo OWNER/NAME`. Its own template and rules win.
2. **Read your own diff** as a stranger would, against the base: `git fetch`, then `git diff origin/BASE...HEAD`. Name debug lines, foreign changes, secrets and files that don't belong, and take them out if the work is yours. If the owner said not to touch the code, you only report.
3. **Commit what is left**, if the owner's request covers it: one commit for each subject, with a title in the same format as a pull request. No identity in Git: use the one of the last commits for this commit only (`git -c user.name=... -c user.email=...`), never change the settings.
4. **One subject.** Two unrelated changes are two pull requests. Over 1000 changed lines: propose a split.
5. **Run the project's checks** now, on the last commit, and keep the real results. A failed or skipped check is written down as that.
6. **Read the issue** and take its title and its criteria word for word. No issue: open one with `opening-issues` if the work deserves it, otherwise write `No issue:` and why. When the issue comes after the code, its criteria come from what was wanted, not from what the code happens to do.
7. **Push the branch** (a new one is named `type/short-title`, like `fix/keep-messages`, unless the repository has its own way), when the owner asked for a pull request. Never to the default branch, and never by force without a yes.
8. **Write**: `work.py new pr OWNER/NAME FILE`, with FILE outside the repository. `base` empty means the default branch. Take the issue's `area: ...` label along. See [the parts](references/parts.md).
9. **Check and post**: `work.py check FILE`, then `work.py post FILE`, then `--yes`. It sets the size label itself.
10. **Watch the checks**: `gh pr checks NUMBER -R OWNER/NAME --watch`. Red: read why, and say so. Then bring the part Testing up to date: checks of GitHub show up only now.
11. **Hand it over**: the link, what is open, and what you want the reviewer to look at first.

## Draft or Ready

`draft: yes` while a criterion is open or failed, a check fails, or you want an early opinion. Ready means that you would merge it.

## Risk

Pushing the branch and opening the pull request are part of the request. Merging, approving, forcing a push, asking a named person for a review and changing somebody else's text each need their own yes.

## After It Is Open

New commits change the truth: `work.py load OWNER/NAME NUMBER FILE`, correct Changes, Testing and the criteria, and post it again. After a review: fix and push first, then answer the threads with `commenting-on-issues`, then bring the text up to date.

Mistakes and their fixes go in [the log](references/log.md).
