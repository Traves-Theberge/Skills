---
type: Router
title: Comment Kinds
description: Which comment fits, and what goes with it.
status: draft
---

| Situation | Kind | Labels and state |
|---|---|---|
| A new issue that nobody has judged | `triage` | Removes `status: triage`. Add type, priority and the new status |
| You tried the steps of a bug | `reproduction` | Not reproduced: a `question` with the one thing you need |
| Something is missing | `question` | Adds `status: needs info`, removes `status: ready` |
| Somebody asked something | `answer` | Take `status: needs info` off if that was the reason |
| Work goes on, and something changed | `update` | None |
| Work can't go on without something from outside | `blocked` | Adds `status: blocked`, removes `status: ready` |
| It was agreed how to do it | `decision` | If a criterion or the scope changes: the issue's text too |
| It is the same as another one | `duplicate` | Closes it as `duplicate`. Keep the older or the clearer one open |
| It is finished, or won't be done | `closing` | Closes it as `completed` or `not planned` |

**News and a block together** is one `update`: its line "Blocked by" says it, and the head has the same labels as `blocked`.

A pull request with `Closes #12` closes the issue by itself. A `closing` comment is then only needed when something is left over.

# A Reply to a Review Comment

It belongs in its thread, not below: `gh api repos/OWNER/NAME/pulls/NUMBER/comments/ID/replies -f body="..."`. One of three, and short:

- `Fixed in abc1234.` and what you did, if it differs from the proposal
- `Not changed:` and the proof that it is right as it is
- `Follow-up: #45`, for something real that doesn't belong here

Whoever wrote the comment decides whether the thread is resolved.
