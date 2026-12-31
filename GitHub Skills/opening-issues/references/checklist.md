---
type: Checklist
title: Verification Checklist
description: Every part of issue opening and of the tool, and how sure we are of it.
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-29" }
---

For the owner to audit: add a line for anything that is missing.

- `USED`: done on GitHub in a private trial repository, and read back
- `TESTED`: a test without the internet ran it, also with mistakes put in on purpose
- `OPEN`: we don't know yet

- [x] `USED` A fresh agent set up the labels and opened an issue by the instructions alone
- [x] `USED` Changing an open issue, with its old text kept
- [x] `USED` labels, similar, new, check, post, pull, scaffold
- [x] `TESTED` Every scaffold passes when it is filled, and is refused when it is empty
- [x] `TESTED` It refuses: poor titles, wrong labels, missing sections, vague criteria, keys, emails, folders with a name
- [x] `USED` `--rename` on a repository that has only the old labels
- [x] `USED` A rough sentence became an issue, and a fresh agent built the feature from that issue alone
- [x] `USED` `load`, `parent`, `blocked-by`, `assignee`
- [ ] `OPEN` `milestone`
- [ ] `OPEN` A repository of others with its own forms (`style: house`): only tested without the internet
- [ ] `OPEN` macOS and Linux. It was only run on Windows
