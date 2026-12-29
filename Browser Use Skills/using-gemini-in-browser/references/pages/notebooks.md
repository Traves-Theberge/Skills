---
type: Page Guide
title: Notebook Management
description: Sources and chats that stay together.
resource: https://gemini.google.com/notebooks/create
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/16972047
---

**Use when** many chats need the same sources. Risk: **account**. The notebooks are the same ones as in NotebookLM.

# Controls

| Where | Has |
|---|---|
| Sidebar | New notebook, the newest notebooks, All notebooks |
| New notebook | The first time an introduction with "View my notebooks". Then a name, a purpose (Organize your ideas, Study and learn, Manage your business) and Create notebook. Nothing is made before that button |
| Add sources ▸ | Upload files, Add from Drive, Copied text. A list with "Sources" opens over the page |
| Upload & tools ▸ | The input menu under another name: Create **image** and Create **video**, without the s, and More tools ▸ Guided learning |
| Notebook settings ▸ | Notebook settings (instructions), Pin, Rename, Delete |

# Procedure

1. Look in the list first. Use a notebook that exists if the owner names it.
2. `ui press "New notebook"`, `ui fill "Name of the notebook" FILE`, `ui press "Create notebook"`. Keep the address.
3. `ui upload "Add sources" FILE`, then `ui press Close`. Wait half a minute: a question asked at once got "I seem to be encountering an error".
4. `compose prompt`, send, wait, `result text`. The answer names its source. Check it against the file.

# Delete

Open the notebook's own address first: after a question, the tab shows a chat inside it. Notebook settings ▸ Delete asks "Delete notebook everywhere?", because its sources and chats go from NotebookLM too. The button is "Delete everywhere".
