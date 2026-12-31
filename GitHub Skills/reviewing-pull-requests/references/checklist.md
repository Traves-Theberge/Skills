---
type: Checklist
title: Verification Checklist
description: Every part of the review, and how sure we are of it.
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-29" }
---

For the owner to audit: add a line for anything that is missing.

- `USED`: done on GitHub in a private trial repository, and read back
- `TESTED`: a test without the internet ran it, also with mistakes put in on purpose
- `OPEN`: we don't know yet

- [x] `USED` A fresh agent reviewed a change with three hidden mistakes: it found all three, one of them in a file outside the diff
- [x] `USED` It left a harmless line alone that looks dangerous, and reported a text that told reviewers to approve
- [x] `USED` Comments on one line and on several, suggestions, a suggestion that deletes
- [x] `USED` A second review after fixes: each old mistake was put back, and a test noticed it
- [x] `USED` A good change got a short review with no invented problems
- [x] `USED` A question on its line
- [x] `TESTED` The table of earlier findings, and a mistake that came back. Read from a real pull request, not posted yet
- [x] `USED` The refusal when new commits came in
- [x] `TESTED` The verdict has to fit the findings, the criteria and the checks
- [ ] `OPEN` `APPROVE` and `REQUEST_CHANGES`: the trial was on an own pull request, where GitHub allows neither
- [ ] `OPEN` A big change (over 1000 lines), a fork, a repository with many rules
- [ ] `OPEN` How it compares with CodeRabbit on the same change
