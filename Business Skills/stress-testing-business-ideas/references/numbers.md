---
type: Guide
title: Quantitative Model
description: Groups, start, pressure, and how the sums are made.
status: draft
---

`OFFERS`, `GUESS` and `CASES` are as in `making-business-reports`. A stress test adds three.

# GROUPS: Who Could Buy, and Who Stays

| Value | Is |
|---|---|
| `people` | How many exist in the area that you can serve. From a register, not from a feeling |
| `reach` | The part that hears of you in a year, with the ways and hours you really have |
| `tries` | Of these, the part that tries it or asks for an offer |
| `buys` | Of these, the part that pays |
| `first` | The part of buyers that leaves in the first month. Usually the biggest loss |
| `leave` | The part that leaves in each later month |
| `sure` | Known, Fair, Cautious or Guess. Known and Fair name a source of `research.js`: `[register]` |

- Would buy = people × reach × tries × buys.
- Still there after n months = (1 − first) × (1 − leave)ⁿ⁻¹.
- The mix of all customers follows from who would buy. With groups, `leave` in `GUESS` isn't used.
- A summer, a holiday, the end of a contract: `season` in `GUESS` has 12 factors on leaving, from the opening month.
- Something that is bought once: `first: 1`. Then `staying` is about buying again: usually `drop` it.

# START: What There Is

`cash` in the bank for this, `hours` of your own in a month, `perCustomer` hours for each customer in a month, `perNew` hours for each new one. `winning` in `GUESS` is what winning one customer costs in money. 0 means “not known”, and the test stays open. No partner: `PARTNER = null`.

# PRESSURE: What Goes Badly

Each line changes one thing in the middle case. `by` is a factor, for `wait` it is months. Keep the seven, and set each to something that really happens in this business. Add your own with the same keys.

# What the Marks Mean

| Test | Holds | Thin |
|---|---|---|
| Each customer leaves money | 30% of what they pay | Above 0 |
| A customer brings back what winning them costs | 3 times, counted up to 36 months | Once |
| A month pays for itself | By month 6 | By month 12 |
| The money lasts, middle case | A quarter of it stays | Above 0 |
| The money lasts, careful case | Above 0 | |
| There are enough people | 3 times what the middle case needs | Once |
| Your hours are enough | 80% | 100% |

They are rules of thumb. A business with other habits changes them in `stress.js`, and the page says so. **Never move a limit or a guess because a test failed.** A guess changes when a source says so.
