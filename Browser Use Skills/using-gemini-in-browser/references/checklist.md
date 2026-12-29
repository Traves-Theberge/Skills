---
type: Checklist
title: Verification Checklist
description: Every page, menu, submenu and control of gemini.google.com, and how sure we are of it.
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-28" }
---

For the owner to audit: add a line for anything that is missing.

- `USED`: it was used, and the result was checked
- `SEEN`: it was opened and written down, but not used
- `HELP`: only Google's help pages say so
- `OPEN`: we don't know yet what is in it

An entry with ▸ opens another menu. It counts as seen only when **every level below it** was opened.

# 1. Sidebar

- [x] `SEEN` Agent, New chat, Library, Images, Scheduled, Customize
- [x] `SEEN` More navigation options ▸ Business, Videos, Labs
- [x] `SEEN` Filter ▸ All, Ready, Needs attention, In progress
- [x] `SEEN` A chat's More options ▸ Pin, Rename, Delete
- [x] `SEEN` The pages Business and Labs. *Not opened:* the experiments, which are other sites
- [x] `SEEN` Search chats: a window with a search field and Recents. Escape closes it
- [x] `USED` New notebook: made, given a source, asked, deleted

# 2. Chat

- [x] `USED` Input menu, Upload files, tools on and off, prompt, send, wait
- [x] `SEEN` More uploads ▸ Google Photos, Avatar, Notebooks, Import code
- [x] `SEEN` More tools ▸ Deep research, Personal Intelligence
- [x] `SEEN` Model ▸ Auto, Helium, Neon, Carbon (locked by the plan)
- [x] `USED` Model Neon and back, Thinking level ▸ Low, High
- [x] `USED` Temporary chat on and off, Chat / Task
- [x] `SEEN` Show more options ▸, Open menu for conversation actions ▸
- [x] `SEEN` The windows behind Google Photos, Notebooks, Import code
- [x] `SEEN` `@` ▸ the connectors and the owner's skills
- [ ] `HELP` `/` chooses a skill. Text put in the box by a script doesn't open it
- [x] `SEEN` Files in this chat, Toggle studio sidebar
- [x] `SEEN` Show thinking steps: a panel
- [x] `SEEN` The menus of a table and of code. *Not pressed:* the exports, which write to other services

# 3. Images

- [x] `USED` A picture made from a prompt and a reference, and downloaded in 2048 x 2048
- [x] `SEEN` Aspect ratio ▸, Format ▸, Resolution ▸
- [x] `USED` Marking editor: a ring, a note, a text, sent. Only the marked eyes changed
- [x] `USED` Tools editor: Delete, Recolor, Erase, free text, Resize, Undo, Redo, save
- [x] `SEEN` Tools editor: Restyle, Add image ▸, More options ▸
- [x] `USED` Marks by a fresh agent: one eye of a cat, and nothing else, changed
- [x] `USED` Marks drawn on a copy: ring, line, note. Only the marked owl changed
- [ ] `OPEN` What opens the marking editor. It opened once; a reload, a real click and the sidebar don't matter
- [ ] `OPEN` Animate image, Prompt in chat, Choose a custom color
- [x] `SEEN` The templates in all seven categories

# 4. Videos

- [x] `SEEN` Categories, templates, Aspect ratio ▸, Format ▸
- [x] `USED` A video made and downloaded
- [x] `SEEN` A finished video: player and menu. It has no drawing tools
- [x] `USED` A video made from a picture, and changed by a follow-up prompt
- [ ] `OPEN` The video viewer in Library

# 5. Music, Canvas, Deep Research

- [x] `SEEN` Music: templates, Length ▸, Vocals ▸, Genre ▸
- [x] `SEEN` Deep research: its box
- [x] `USED` Music: a track made, and saved as MP3
- [x] `USED` Canvas: a page made, changed by a second prompt, and saved as code
- [x] `USED` Deep research: plan, start, report and its 21 sources saved
- [x] `USED` Canvas document: Shorten, a request on a selection, Download .md
- [ ] `HELP` Canvas: the code view. Deep research: Create ▸ was only seen

# 6. Library

- [x] `SEEN` Documents, View all, Styles, Media
- [x] `SEEN` The style form: Add references ▸, Add assets ▸, Edit guidelines ▸, More options ▸
- [x] `SEEN` Edit colors (Add color, a hex value, a hue slider), Edit fonts (headlines, paragraphs, accent)
- [ ] `OPEN` Set up in chat; a document's own menu

# 7. Scheduled

- [x] `SEEN` Filter ▸, five suggestions, and the form: title, plan, frequency ▸, time ▸, end ▸
- [x] `USED` A schedule made, paused, resumed, run and deleted

# 8. Customize

- [x] `SEEN` Discover, Connectors (all names), Skills, Create ▸ Create with Gemini, Create manually, Upload
- [x] `SEEN` A connector's own page and its More options ▸; a skill's More options ▸; the first step of Create custom app

# 9. Agent

- [x] `SEEN` Input menu: Upload files, Add from Drive, Google Photos
- [ ] `HELP` Permission question, View live, Take over task
- [ ] `OPEN` A message's More options ▸

# 10. Settings & Help

- [x] `SEEN` All 18 entries, with Theme ▸, Media watermark ▸, Help ▸, Location ▸
- [x] `SEEN` The pages Usage limits, Personal Intelligence, Instructions, Avatar, Task settings, Browser, Developer Mode, Import memory, Your public links, and the keyboard shortcuts
- [x] `SEEN` Extra usage: the switch Use AI credits, See activity, Done
- [x] `SEEN` Channels ▸ Agent chat, Text with Gemini (on Task settings)
- [ ] `OPEN` Memory summary: its button was off in this account
- [x] `USED` A setting changed and changed back: Theme

# 11. The Way of Working

- [x] `USED` It connects after one Allow, and stays connected
- [x] `USED` Submenus, upload, download and a brush, without the owner's mouse
- [ ] `OPEN` Proof that Chrome never comes to the front. It didn't in most runs; in one, the front window changed several times, and we don't know who did it
- [x] `USED` A fresh agent read the limits, made a picture and changed one object. It had to press the nameless send button by itself; `edit` does that now
