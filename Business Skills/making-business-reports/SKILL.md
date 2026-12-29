---
name: making-business-reports
description: Use when the owner wants a business plan, business report, pricing or cost report, market or competitor overview, partner or investor briefing, one-page summary or status report that people will read, print or go over together.
---

# Business Report Production

Classify the report, settle the numbers first, write the pages around them, and look at every page before you hand it over. **Weak points come first, nothing is invented, and you don't work towards the answer that the owner hopes for.**

> A fresh agent made a whole report with it, and its findings are fixed. [The checklist](references/checklist.md) says how sure each part is.

## Procedure for Every Report

1. **Classify** the request with [intents](references/intents.md). It gives one kind, its pages and one risk level.
2. **Start**: `python scripts/report.py new DIR KIND`, with the full path of this skill's folder before `scripts`, and DIR in the owner's private project. All commands: [tools](references/tools.md).
3. **Research**, by [its rules](references/research.md): questions first, then own facts, then others, a third of the searches against the idea. All of it goes into `research.js`. Then `report.py sources DIR`.
4. **Numbers**: fill `numbers.js`: prices, costs, and guesses marked as guesses. Check one result by hand before you write a word.
5. **Pages**: read each page's file in [references/pages](references/pages/) and fill it. Words: [writing](references/writing.md). Colours, font and pictures: [look](references/look.md).
6. **Check**: `report.py check DIR` until every line says OK, then `build DIR`.
7. **Look**: `report.py look DIR`, and read every picture. A page can pass the check and still be ugly or wrong.
8. **Second look**: somebody who doesn't know the hoped-for answer checks every claim against its source. See [research](references/research.md). Fix, note it in `second`, and build again.
9. **Hand it over**: where the PDF is, the two or three weakest points, and what the owner has to decide. Add what surprised you to [the log](references/log.md).

## One Number, One Place

A number that is worked out never stands in a page as typed text. It is in `numbers.js`, and the page has `<span data-x="NAME"></span>`. Otherwise the text and the table differ after the first change.

## Risk

| Level | Means | Rule |
|---|---|---|
| read | Own files, public pages, `sources` | Free. Never send the owner's name, project or numbers along |
| write | Files in the owner's private project | Free, for what was asked |
| public | The folder or its repository is public, and the report shows costs or plans | One short question first |
| beyond | Sending, publishing, contacting somebody, buying a domain or a tool | One short question first |

## When Something Goes Wrong

Look in [the log](references/log.md) first. A new mistake goes there **at once**, with its fix, and the page's file or the template is corrected in the same change. This repository is public: the log says what went wrong, never whose report it was.
