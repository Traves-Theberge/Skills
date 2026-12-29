---
type: Page Guide
title: Chat and Model Selection
description: Questions, files and answers. The page every other tool starts from.
resource: https://gemini.google.com/app
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/14903178
  - resource: https://support.google.com/gemini/answer/18648722
  - resource: https://support.google.com/gemini/answer/13275745
  - resource: https://support.google.com/gemini/answer/14184041
  - resource: https://support.google.com/gemini/answer/13743730
---

**Use when** the owner wants an answer, or a tool that has no page of its own. **Not** for repeated work ([Scheduled](scheduled.md)) or work in mail and calendar ([Agent](agent.md)).

# Controls

| Control | Does |
|---|---|
| Prompt box "Ask Gemini" | The text. In Task mode it says "Describe a task" |
| Open input menu (+) | Files and tools, below |
| Selected model | Model and thinking level, below |
| Dictate (Ctrl+Shift+D) | Speech. Don't use: it needs the owner's microphone |
| Send message | Shown only when the box has text |
| Chat / Task | Task works in the owner's accounts: see [Agent and Task](agent.md) |
| Turn on temporary chat | Not in recent chats, not used for training, kept about 2 months for safety. No connectors or skills. Chat / Task disappears |
| `@` in the box ▸ | The connectors and the owner's own skills. `/` chooses a skill, say the help pages |

## Input Menu (+)

| Entry | Does |
|---|---|
| Upload files | Documents, data and code. 10 files a prompt, 100 MB each, video 2 GB |
| Add from Drive | Opens the Google Drive picker: the owner's files. Only when asked |
| More uploads ▸ | Google Photos (a window: search, Photos, Albums, File type) · Avatar · Notebooks (a window: a list, then Add) · Import code (a window: a GitHub address and Import, or Upload folder; 5,000 files, 100 MB) |
| Search Google | Answers with fresh facts from the web |
| Create images | See [Images](images.md) |
| Create videos | See [Videos](videos.md) |
| Create music | See [Music](music.md) |
| Canvas | See [Canvas](canvas.md) |
| More tools ▸ | [Deep research](deep-research.md) · Personal Intelligence (on from the start: Gemini uses what it knows about the owner. Turn it off for neutral work) |

A chosen tool shows a "Deselect NAME" button. One press on it turns the tool off.

## Model Menu

| Entry | Take it for |
|---|---|
| Auto | When unsure |
| Everyday help: Helium | Short, simple work. On every plan |
| Deeper analysis: Neon | Hard questions, full-length music. Needs Pro or Ultra |
| Code & complex work: Carbon | Large code. Needs Ultra |
| Thinking level ▸ | Low (default), Medium, High. Higher is slower and uses more of the limit |

# Procedure

1. `tab open app`, then `compose new`.
2. Temporary chat, if it mustn't be kept. Do this first: it clears the page.
3. Tool, then model, then files.
4. Text last. Check that the box holds exactly it: an old draft is kept, and appears in every new chat.
5. Send once, wait, read the answer.

# After the Answer

Good / Bad response (sends feedback) · Redo (uses the limit again) · Copy response.

| Menu | Entries |
|---|---|
| Show more options ▸ (below the answer) | Branch in new chat, Copy image, **Download image**, Listen, Report legal issue, Show thinking steps |
| Open menu for conversation actions ▸ (top) | Files in this chat, Pin, Rename, Download PDF, Export to Docs, Add to notebook, **Delete** |
| Share conversation (top) | Makes a **public link** |
| Toggle studio sidebar (top) | Files in this chat: Created, Added. It hides the menu at the top until Close panel |

A chat in the sidebar has its own More options ▸ Pin, Rename, **Delete**: never take that for the answer's menu.

The entries depend on the answer:

| In the answer | Adds |
|---|---|
| Text | Export to Docs, Draft in Gmail (both write to the owner's account) |
| A table | Its own More options ▸ Export to Sheets, Copy |
| Code | Download code and Copy code on the block. Below the answer: Export to Colab, Export to Replit (**public** on a free Replit account, say the help pages) |
| A suggestion, such as "Want to update the function?" | A button Yes, which **sends** it |

Show thinking steps opens a panel with what Gemini did, step by step, and Close panel. It is there when the thinking level was High.
