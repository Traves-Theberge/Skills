---
type: Router
title: Request Classification
description: Which pages a question needs.
status: draft
---

The tool is `../making-business-reports/scripts/report.py`. Take the first row that fits.

| The owner asks | Do | Not this when |
|---|---|---|
| “Is this a good idea?”, “stress test it”, “is it viable?” | `new DIR stress`: 13 pages | They need an answer today: verdict, viability and pressure only |
| “How many would stay, who would leave?” | `new DIR one`, `drop` the summary, `add` verdict, staying | They have real customers: count those, and mark them Known |
| “Who would buy it?”, “do market research” | `new DIR stress`, `drop` prices, year, viability, staying, pressure | They only want to know the rivals: `making-business-reports`, kind `market` |
| “Make a SWOT” | `add DIR swot` to their report, or `new DIR one`, `drop` the summary, `add` swot, decisions | |
| “What could kill this plan?” | `add DIR pressure` and `add DIR proof` to the plan. Its numbers stay | |
| “Which of two ideas?” | Two folders, the same limits, then one table of the results in the answer | |

`add` brings `GROUPS`, `START` and `PRESSURE` into `numbers.js` when a page needs them.

# Ask Only This

If the project doesn't tell, all at once: how much money and how many hours are there to begin with? Who has paid so far? Everything else is researched or guessed, and marked.

# Risk

Searching and reading public pages is **read**. Writing to people, a survey, an advertisement or a test page is **beyond**: propose it on the page [proof](pages/proof.md), and do it only after a yes.
