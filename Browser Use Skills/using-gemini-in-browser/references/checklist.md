---
type: Checklist
title: Checklist
description: Every page, menu, submenu and control of gemini.google.com, and how sure we are of it.
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
---

For the owner to audit: add a line for anything that is missing.

- `USED`: it was used, and the result was checked
- `SEEN`: it was on the page, but wasn't used
- `HELP`: only Google's help pages say so
- `OPEN`: we don't know yet what is in it

An entry with ▸ opens another menu, which can hold more of them. It gets its tick only when **every level below it** was opened and is written down.

# 1. Sidebar

- [x] `SEEN` Agent, New chat, Library, Images, Scheduled, Customize (links)
- [ ] `HELP` New notebook, All notebooks, a notebook's More ▸ Rename, Pin, Notebook settings, Delete
- [ ] `HELP` Recent chats: Search, and a chat's More ▸ Pin, Rename, Delete, Branch in a new chat
- [ ] `OPEN` The filter button beside the chats
- [ ] `OPEN` Show and hide the sidebar
- [ ] `OPEN` Get app; the account button (won't be opened: it is the owner's account)

# 2. Chat

- [x] `USED` Temporary chat on and off
- [x] `USED` Chat / Task switch
- [x] `USED` Input menu: open, close
- [x] `SEEN` Input menu: Upload files, Add from Drive, More uploads ▸, Search Google, Create images, Create videos, Create music, Canvas, More tools ▸
- [x] `USED` Upload files with one picture, and Create images on (with the old method)
- [ ] `HELP` More uploads ▸ Import code, Notebooks, Avatar
- [ ] `OPEN` More tools ▸
- [ ] `OPEN` Search Google and Canvas switched on: what changes on the page
- [x] `SEEN` Model menu: Auto, Helium, Neon, Carbon, Thinking level ▸
- [ ] `HELP` Thinking level ▸ Low, Medium, High
- [ ] `OPEN` `@` list and `/` list in the box
- [ ] `OPEN` "Let's get started" (starts the Agent set-up: won't be pressed)
- [ ] `OPEN` Dictate (won't be used)
- [ ] `OPEN` Send, Stop, wait, the finished answer
- [ ] `HELP` Below an answer: Redo, Copy, Share & export ▸, table and code exports
- [ ] `OPEN` Scrolling a long answer
- [ ] `OPEN` Keyboard shortcuts (Ctrl+/)

# 3. Images

- [x] `SEEN` Seven categories, about 28 templates, Upload a photo, Create your own style
- [ ] `OPEN` The templates in each category other than Featured
- [ ] `OPEN` A chosen template: what it adds to the box
- [ ] `OPEN` Edit image on an attached picture
- [ ] `OPEN` A finished picture: Download full size, Share, change it, more ▸
- [ ] `HELP` Limits: 4 or 10 pictures, 1K or 2K

# 4. Videos, Music, Canvas, Deep Research

- [ ] `HELP` Videos: templates, Add image, Add video, Share ▸ Download video, Share on YouTube
- [ ] `HELP` Music: length, vocals, genre, Download ▸ MP3 or MP4, Share
- [ ] `HELP` Canvas: Code, Create ▸, Share & export ▸, versions, Select & ask, text tools, More
- [ ] `HELP` Deep Research: Sources ▸, Edit plan, Start research, Open, Create ▸
- [ ] `OPEN` Where Deep Research and Guided Learning are switched on

# 5. Library

- [x] `SEEN` Documents, View all, Styles, Create a style, Media
- [ ] `OPEN` View all: sorting, search, an item's menu
- [ ] `OPEN` The picture viewer and its buttons
- [ ] `HELP` The style form, and a style's menu

# 6. Scheduled

- [x] `SEEN` Filter ▸ All, Active, Paused, Completed; the box; five suggestions
- [ ] `HELP` Create a scheduled task: name, plan, when, Create
- [ ] `HELP` A task's More ▸ Run now, Pause, Resume, Edit, Delete

# 7. Customize

- [x] `SEEN` Discover, Connectors and Skills tabs, their search, and what is installed
- [ ] `OPEN` The rest of the 26 connectors (the list was cut)
- [ ] `OPEN` A connector's own page, and More options ▸
- [ ] `HELP` Create custom app; Skills ▸ Create ▸; a skill's More ▸

# 8. Agent

- [x] `SEEN` Its input menu: Upload files, Add from Drive, Google Photos. No model button
- [x] `SEEN` Ideas to get started
- [ ] `HELP` Permission question, View live, Take over task
- [ ] `OPEN` A message's More options ▸

# 9. Settings & help

- [x] `SEEN` All 18 entries, by name
- [ ] `HELP` Usage limits, Personal Intelligence, Avatar, Task settings, Import memory, Your public links
- [ ] `OPEN` Theme ▸, Media watermark ▸, Help ▸, Location ▸
- [ ] `OPEN` Browser, Developer Mode, Keyboard shortcuts

# 10. The new way of working (`chrome-devtools`)

- [ ] `OPEN` Connects after the owner's one Allow, and stays connected
- [ ] `OPEN` Chrome stays in the background while the owner types
- [ ] `OPEN` Opens submenus, uploads a file, downloads a file
- [ ] `OPEN` Every command in [the tool interface](tools.md)
- [ ] `OPEN` A fresh agent finishes a task with only this skill
