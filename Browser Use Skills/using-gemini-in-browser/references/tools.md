---
type: Tool Interface
title: Tool interface
description: The commands an agent uses, by page, with what each one checks.
status: draft
---

`python scripts/gemini.py PAGE ACTION [ARGUMENT]`. Each command finds things by label, checks the result, and prints `OK` (exit 0) or `NOT PROVEN` (exit 1). **Planned**: the script is being rebuilt on `chrome-devtools`, and the checklist says which commands are proven.

# Any page

| Command | Does | Checks | Risk |
|---|---|---|---|
| `tab open PAGE` | Opens its own background tab | The address is right, and it is signed in | look |
| `tab state` | Lists the controls, without chat titles | | look |
| `tab menu NAME` | Lists a menu as a tree: opens each entry that has an arrow, and each one inside that, until none is left. Then closes it | Nothing was chosen; no entry with an arrow stayed shut | look |
| `tab close` | Closes its own tab | The tab is gone | look |

# Compose: Chat, Images and every tool

| Command | Does | Checks | Risk |
|---|---|---|---|
| `compose new` | New chat | The box is empty | prepare |
| `compose tool NAME [off]` | Create images, Create videos, Create music, Canvas, Search Google, and More tools | The "Deselect" chip | prepare |
| `compose model NAME` | Auto, Helium, Neon, Carbon | The model button | prepare |
| `compose thinking LEVEL` | Low, Medium, High | The menu shows it | prepare |
| `compose attach FILE...` | Adds files from the computer | A "Remove NAME" button for each | prepare |
| `compose detach NAME` | Takes one off | The button is gone | prepare |
| `compose temporary on\|off` | A chat that isn't kept | The switch | prepare |
| `compose prompt FILE` | Fills the box | The box holds exactly that text | prepare |
| `compose send` | Sends once | The answer started | send |

# Result

| Command | Does | Checks | Risk |
|---|---|---|---|
| `result wait [SECONDS]` | Waits for the end | No Stop button, and answer buttons | look |
| `result stop` | Stops it | | prepare |
| `result text` | Prints the newest answer | | look |
| `result download [N]` | Saves the full-size file | The file opens, with its size | look |
| `result share`, `result export` | Public link, or a file in Docs | | account |

# By page

| Command | Does | Risk |
|---|---|---|
| `images style NAME`, `images category NAME` | Chooses a template | prepare |
| `library list documents\|media\|styles`, `library open N` | Finds earlier work | look |
| `scheduled list [active\|paused\|completed]` | Lists tasks | look |
| `scheduled create FILE`, `pause`, `resume`, `delete` | Changes tasks | account |
| `customize list discover\|connectors\|skills` | Lists them | look |
| `customize add NAME`, `disconnect NAME` | Changes them | account |
| `notebook list`, `notebook open NAME` | Finds a notebook | look |
| `notebook create`, `notebook source FILE` | Changes notebooks | account |
| `settings limits` | Shows what is left of the plan | look |
| `settings set NAME VALUE` | Changes a setting | account |
| `agent send FILE`, `task send FILE` | Acts in the owner's accounts | account |
