---
type: Page Guide
title: Deep Research Reports
description: Long reports with sources.
resource: https://gemini.google.com/app
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/15719111
---

**Use when** a question needs many sources. It takes 5 to 10 minutes. **Not** for one fact.

# Controls

Input menu ▸ More tools ▸ Deep research. The box then says "What do you want to research?" Google Search is on. Gmail and Drive are the owner's data (**account**).

| When | Control |
|---|---|
| The plan is there | More research plan details · Edit plan · Start research · Cancel · Try again without Deep Research |
| The report is there | "Open NAME in Canvas" |
| In the report | Contents ▸ (every heading, and the number of sources) · Copy · Docs (writes to Drive) · Create ▸ Web page, Infographic, Quiz, Flashcards, Audio overview · Full screen · Close panel · "View source details" beside each claim |

# Procedure

1. `compose tool "Deep research"`. Leave Gmail and Drive off unless asked.
2. Prompt: the question, the period, what to leave out, the length and form.
3. Send. Gemini shows a **plan**, not the report.
4. Read it: `ui press "More research plan details"`, `tab state`. A change goes in the box as a prompt.
5. `ui press "Start research"`, once. Go and do something else: it runs on without the tab. A one-page question was ready within 10 minutes, and Gemini says up to an hour.
6. `result report FILE.md` saves the text and the addresses of its sources.
7. Check the sources yourself before you repeat a claim. It wrote four times more than the one page that was asked for.

There is a daily limit.
