---
type: Standard
title: Pull Request Parts
description: What belongs in each part of a pull request, and what doesn't.
status: draft
---

| Part | Holds | Leave out |
|---|---|---|
| Description | What, why, and what one notices, before and after | The story of how you got there |
| Changes | One line for each part of the project, with the reason if it isn't obvious | A list of files: GitHub shows it |
| Acceptance Criteria | The issue's lines, each with `Proof:`, `Failed:` or `Open:` | New criteria that nobody agreed on |
| Testing | The exact command and its result, for example "214 passed, 0 failed" | "Tested locally". A test you didn't run |
| Risk and Rollback | What could break, how one notices, how to undo it. Data that can't come back is named | "None", unless only words changed |
| Breaking Change | Who changes what, with an example. Only with `!` in the title | |
| Screenshots | Before and after, for anything people see. No private data in them | |
| Review Notes | Where to start, and what you are unsure about | |
| Related | `Closes #12` for what is finished when this is merged, also on a draft. `Part of #9` for the rest | |

`Closes` only works when the pull request goes into the default branch, and each issue needs its own word: `Closes #12, closes #13`. Into another branch, close the issue by hand after merging.

# Proof

A test's name, a command with its result, or a picture. "The code does it" isn't proof.

# Screenshots

GitHub has no command for uploading a picture. Ask the owner to drop it into the page, or say that it is missing. Never commit pictures only to show them.
