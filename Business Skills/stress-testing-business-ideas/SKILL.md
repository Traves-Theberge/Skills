---
name: stress-testing-business-ideas
description: Use when the owner asks whether a business, product, price or feature is viable, wants market or audience research, a SWOT analysis, how many customers would stay, leave or abandon, what could break an idea, or a stress test of an existing plan.
---

# Business Viability Testing

Try to break the idea before the market does, and report what held. **You are looking for the reason to stop.** If you can't find one after an honest search, that is worth something.

**Needs** the skill `making-business-reports`, in the folder beside this one: its tool counts, checks and prints. Read its `SKILL.md` first for the words, the look and the risk levels.

> The sums were recounted by a second program. [The checklist](references/checklist.md) says how sure each part is.

## Procedure for Every Test

1. **Classify** the question with [intents](references/intents.md): the full test, or one or two pages.
2. **Write down the claim** in one sentence: who pays how much for what, and why they stay. If the owner has a plan, take its numbers, not new ones.
3. **Start**: `python ../making-business-reports/scripts/report.py new DIR stress`, with full paths, and DIR in the owner's private project.
4. **Research** by the rules of `../making-business-reports/references/research.md`: the questions and what would speak against the idea are written **before** the first search. How much a find is worth: [evidence](references/evidence.md). Then `report.py sources DIR`.
5. **Numbers**, before you see what they do to the result: `OFFERS`, `GUESS`, `CASES`, then `GROUPS`, `START` and `PRESSURE`. What each means: [numbers](references/numbers.md). Count one group by hand.
6. **Pages**: read each page's file in [references/pages](references/pages/) and fill it. The verdict comes last.
7. **Check, build, look** as in `making-business-reports`. `check` counts everything a second time and lists the tests that don't hold: the verdict or the page viability names each one.
8. **Second look**, always: somebody who knows neither the owner's hope nor your verdict checks the claims against their sources, and writes the best case against the idea. What isn't in the report yet goes in. Note it in `second`.
9. **Hand it over**: the verdict, what decides it, and the cheapest test to do next. Add what surprised you to [the log](references/log.md).

## What Is Not Evidence

- **An AI that plays customers.** Invented interviews, personas and “simulated” surveys are guesses. Never count them and never report them as research.
- “I would buy that.” Only money, time or something they did counts.
- The size of a whole market.
- An average for another kind of business, without its source and date.

## Comparisons

Every comparison, in the SWOT and with rivals, names its source on the line. A strength needs two: our own proof and the rival's own page. `check` refuses the rest.

## The Verdict

One of four, and it follows from the pages: **Go**, **Change it** (say what), **Stop**, or **Not known yet** (say which test decides). An owner who hopes for “go” gets the same verdict as one who doesn't.
