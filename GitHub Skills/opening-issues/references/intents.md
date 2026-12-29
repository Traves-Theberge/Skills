---
type: Router
title: Request Classification
description: Which kind of issue a request needs.
status: draft
---

Take the first row that fits.

| Somebody says | Kind | Title starts with | Not this when |
|---|---|---|---|
| "It's broken", an error, a crash, a wrong result | `bug` | `fix` | It never did that: `feature` |
| "I want", "it should be able to" | `feature` | `feat` | |
| "Find out", "which is better", "is it possible" | `research` | `research` | You can answer it now in a few minutes: do that |
| "It's slow" | `task` | `perf` | It became slow after a change: `bug` |
| Clean up, update, document, test, build | `task` | `refactor` `chore` `docs` `test` `build` `ci` | |
| "An epic", "a big one" | `feature`, and one issue for each part with `parent: NUMBER` | `feat` | |
| "Fix this issue", "retitle", "add labels" | The same kind, with `number: NUMBER` in the head | | |
| "Set up labels", "issue templates" | `labels`, `scaffold` in [tools](tools.md) | | |

When the kind is `task` and the title isn't `chore`, change the label `type: ...` with it.

# Ask Only This

At most two questions, all at once, and only if the project doesn't tell: what does "done" look like? How urgent is it? Otherwise choose, and say what you chose.
