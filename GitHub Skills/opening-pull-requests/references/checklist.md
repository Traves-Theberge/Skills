---
type: Checklist
title: Verification Checklist
description: Every part of pull request opening, and how sure we are of it.
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-29" }
---

For the owner to audit: add a line for anything that is missing.

- `USED`: done on GitHub in a private trial repository, and read back
- `TESTED`: a test without the internet ran it, also with mistakes put in on purpose
- `OPEN`: we don't know yet

- [x] `USED` A fresh agent pushed a branch and opened a draft. It found the mistakes in the code by itself, and wrote them down as failed criteria
- [x] `USED` Into the default branch and into another one
- [x] `USED` The size label, and the refusal of a second pull request for one branch
- [ ] `OPEN` From a fork, with a named reviewer, with a project that has its own checks
- [ ] `OPEN` A change of an open pull request with `number`: only done for an issue
