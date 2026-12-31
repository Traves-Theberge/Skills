---
type: Standard
title: Review Passes
description: What to look for in each category, and what to leave alone.
status: draft
---

One pass for each row, over the whole change. Mixed together, the easy remarks hide the serious ones.

| Category | Ask |
|---|---|
| `correctness` | Does it do what the issue says? Empty, zero, one, many, the last one, the same twice. Wrong operator, wrong branch, wrong unit, wrong time zone. Is every caller of a changed function still right? |
| `security` | Where does input come from, and where does it end: command, query, path, page, log? Who may call this? Is a secret in code, log or error? New dependency? |
| `data` | Can something be lost, doubled or half written? Old data with the new code, new data after going back? Money and counts under two calls at once? |
| `stability` | What happens when the call fails, hangs, comes twice or in another order? Is everything closed, freed and stopped? Is an error swallowed? |
| `performance` | Work inside a loop that grows with the data, a query for each row, everything in memory. Only with a size that really occurs |
| `tests` | Would a test fail without the change? Is the failure tested too? Was a test weakened or removed? The best proof: run the new tests on the old code, or put a mistake in on purpose, and see whether they notice |
| `maintainability` | The same thing twice, a name that lies, dead code, a rule of the repository broken |

# What Is Missing

The diff doesn't show what should be in it: the other place with the same mistake, the documentation, the migration, the test, the second platform. Search the code for it.

# Leave Alone

- What a formatter or linter finds. If the project has one, run that
- Taste. "I would" isn't a reason
- Old problems in lines that weren't touched, unless the change makes them worse. Propose an issue for a serious one when you hand over, and open it only after a yes
- Praise for its own sake, and remarks that ask for nothing
