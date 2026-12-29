---
type: Page Guide
title: Canvas Documents and Apps
description: Documents, web pages, quizzes and small apps that can be edited beside the chat.
resource: https://gemini.google.com/app
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/16047321
---

**Use when** the result is a document or an app that will be changed again. **Not** for a short answer.

# Controls

The box is named "Let's write or build together". What the panel shows depends on the result.

| Control | On | Does |
|---|---|---|
| The result itself | An app or page | It runs in the panel. Its own buttons and sliders can be used with `ui press` |
| Previous / Next version | An app or page | Steps through the versions |
| Export ▸ | An app or page | Google Sites, Download code |
| Share | An app or page | **One press makes a public link.** No question comes first |
| Export ▸ | A document | Export to Docs (writes to Drive), Download .md |
| The text itself | A document | Can be edited. Selected text brings Shorten, Elaborate, Formalize, "Ask Gemini about selection" and See rewrite suggestions |
| Contents ▸, Copy, Docs, Create ▸ | A research report | See [Deep Research](deep-research.md) |
| Full screen, Close | Both | |
| Show more options ▸ (below the answer) | Both | Branch in new chat, Listen, Export to Docs, Draft in Gmail, Report legal issue, See response details |

*From the help pages, not seen on a page made from one prompt:* Code with its console, and Add Gemini features.

# Procedure

1. `compose tool Canvas`, prompt, send once, `result wait`.
2. Try the result in the panel: `tab state` lists its controls.
3. Changes: `compose prompt` and send in the same chat, one change at a time. Each makes a version. "Change nothing else" was followed.
   In a document, change one part: `canvas select WORDS`, then `canvas do Shorten` or `canvas ask FILE`. The rest stays as it is.
4. `result download` saves the newest version: an app as one HTML file, a document as `.md`. Open it and check it. `canvas read` prints a document.
5. Google Sites, Docs and Gmail write to the owner's account: only when asked.

# Take Back a Public Link

`tab goto links`, then "Delete public link: NAME", then Delete. The page has "Delete all links" too: never that one. Check that the others are still there.
