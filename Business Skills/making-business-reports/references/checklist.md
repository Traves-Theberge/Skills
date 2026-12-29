---
type: Checklist
title: Verification Checklist
description: Every part of the skill, and how sure we are of it.
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-29" }
---

For the owner to audit: add a line for anything that is missing.

- `USED`: a real or trial report used it, and the result was checked
- `TESTED`: a test with invented data ran it, also with mistakes put in on purpose
- `OPEN`: we don't know yet

# 1. The Tool

- [x] `USED` new, check, build, look
- [x] `TESTED` add, drop, scan, pages, all eight kinds, letter and A4
- [x] `TESTED` It refuses: places left open, empty values, too full, too wide, a missing picture, something from the internet, sample data, a broken script
- [x] `TESTED` It refuses: an amount without a source, “Known” without a first-hand source, a search on one side only, a wrong share, a second count that differs
- [x] `TESTED` sources: words that are there, words that aren't, a page that doesn't exist
- [ ] `OPEN` macOS and Linux. It was only run on Windows

# 2. The Sums

- [x] `TESTED` Year, partner's pay, who stays, pressure: `recount.py` counts them in another way
- [x] `TESTED` Bought once, one offer, no partner, an offer that never pays
- [ ] `OPEN` Rent, stock, wages, loans: the model doesn't know them. See [tools](tools.md), Other businesses

# 3. The Pages

- [x] `USED` Cover, summary, offer, buyers, prices, year, marketing, partner, steps, decisions
- [ ] `TESTED` Rivals, risks, progress: built and measured. The first two were made from a real plan
- [x] `TESTED` Calculator: it opens with the numbers of the table

# 4. The Way of Working

- [x] `USED` A fresh agent made a whole report by the instructions alone
- [x] `USED` A biased request with real research: the report said no to it
- [ ] `OPEN` A second look by a fresh agent on a real report
- [ ] `OPEN` A status report from real books
