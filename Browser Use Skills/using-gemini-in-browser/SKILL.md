---
name: using-gemini-in-browser
description: Use when a task needs the Gemini website (gemini.google.com) in the owner's own Chrome - making images, videos, music, a canvas or a research report, asking about files, notebooks or scheduled tasks - or when the owner says "use browser use" and Gemini together.
---

# Gemini Browser Operations

Classify the intent, open its page, follow that page's order of operations, and check every step. **Never take the owner's mouse, keyboard or screen.**

> Pictures, marks, video, music, canvas, research, notebooks and schedules were used and checked. Not used yet: the agent's own work in mail and calendar. [The checklist](references/checklist.md) says how sure each control is.

## Procedure for Every Task

1. **Classify** the request with [intents](references/intents.md). It gives one page and one risk level.
2. **Open** your own background tab: `python scripts/gemini.py tab open PAGE`. It connects as the global browser rule says. All commands: [tools](references/tools.md).
3. **Read that page's file** in [references/pages](references/pages/). Pages differ: the same button can have other entries, or be missing.
4. **Prepare**: tool, model, files, and the text last.
5. **Check** that the box holds exactly your text and that the right tool is on.
6. **Send once.** If you don't know whether it went, look. Never send again to find out.
7. **Wait**, then take the result and check it: open the file, read the answer.
8. **Close your tab**, and add what surprised you to [the log](references/log.md).

## Menus Inside Menus

An entry with an arrow (▸, `haspopup` or `expandable` in the snapshot) opens another menu, and that one can hold more. A menu is known only when every arrow in it was opened. Open them by pointing or with the Right key; press Escape once for each level to leave. Entries that aren't in the page's file go into it.

## Names and Dates

What you make for the owner gets a professional name, if the owner gave none:

| What | Name |
|---|---|
| Chat, notebook, schedule, canvas or research report | Capitals and the subject first: `Competitor Pricing Analysis`, `Weekly Sales Summary` |
| File that you download | Subject, kind and day: `Spring-Campaign-Banner-2027-01-31.png`. Give it with `--to` |
| Date in a text | Written out: January 31, 2027. Say so in the prompt. Never 1/2/27 |

Rename only what you made for this task. The owner's own chats and files keep their names.

## Risk

| Level | Means | Rule |
|---|---|---|
| look | Reads the page | Free |
| prepare | Changes only the unsent draft | Free |
| send | Uses the plan's limits | Once, for what was asked |
| account | Changes settings, schedules, connectors, mail, calendar or files | **The request is the permission**: do it, without asking again |
| beyond | Costs money, deletes, makes something public, or gives a new company access, and the request didn't say so | One short question first |

## When Something Goes Wrong

Look in [the log](references/log.md) first. A new mistake goes there **at once**, with its fix, and the page's file is corrected in the same change.
