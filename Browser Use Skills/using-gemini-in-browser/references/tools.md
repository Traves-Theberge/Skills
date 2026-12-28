---
type: Tool Interface
title: Tool interface
description: The commands an agent uses, what each one checks, and how to combine them for each page.
status: draft
---

`python scripts/gemini.py GROUP ACTION [ARGUMENT...]`. Every command finds its control by name, checks the result, and prints `OK` (exit 0) or `NOT PROVEN` (exit 1). After `NOT PROVEN`, look with `tab state` before anything else.

# Commands

| Command | Does | Checks | Risk | Tried |
|---|---|---|---|---|
| `tab open PAGE` | Opens an own background tab, and connects first if needed | Address, signed in | look | yes |
| `tab goto PAGE` | Goes to another page in it | Address | look | yes |
| `tab state [all]` | Lists the controls. `all` adds the sidebar with the owner's chats | | look | yes |
| `tab close` | Closes it | | look | |
| `menu tree NAME` | Every entry of a dropdown, and every dropdown inside it | Closed again; names those that stayed shut | look | yes |
| `menu choose NAME ENTRY...` | Presses an entry: `menu choose Settings Theme Dark` | The entry was there | by entry | yes |
| `compose new`, `compose clear` | An empty chat, an empty box | The box is empty | prepare | clear |
| `compose temporary on\|off` | A chat that isn't kept | The switch | prepare | |
| `compose mode chat\|task` | Task works in the owner's accounts | The tab | prepare | |
| `compose tool NAME [off]` | Search Google, Create images, Create videos, Create music, Canvas, Deep research | Its Deselect button | prepare | yes |
| `compose model NAME` | Auto, Helium, Neon, Carbon | The model button | prepare | |
| `compose thinking LEVEL` | Low, Medium, High | | prepare | |
| `compose attach FILE...` | Files from the computer, without a file window | Remove NAME | prepare | yes |
| `compose detach NAME` | Takes one off | | prepare | |
| `compose prompt FILE` | Replaces the text in the box | Exactly that text | prepare | yes |
| `compose send [--acts]` | Sends once. `--acts` in Task, Agent and Scheduled | The box still held our text; it went | send | yes |
| `result wait [SECONDS]` | Until the answer is finished | | look | yes |
| `result text` | The newest answer | | look | |
| `result stop` | Stops it | | prepare | |
| `result download` | Saves the newest picture or video | The new file, with its size | look | yes |
| `ui press LABEL [ROLE]` | Any other button or link | It was there | by button | yes |
| `ui switch LABEL on\|off` | Any switch | Its state | account | |
| `ui fill LABEL FILE` | Any other field | The text | prepare | |

# Recipes

| Intent | Commands |
|---|---|
| A picture | `tab open image` → `compose attach` → `compose prompt` → `compose send` → `result wait` → `result download` |
| The next one larger or wider | `menu choose Resolution 2K`, `menu choose "Aspect ratio" 16:9` → prompt, send |
| Change one thing in a picture | `ui press "Edit image"` → `ui press Select` → `ui press "NAME OF THE OBJECT"` → fill "Edit NAME", or press "Delete NAME" |
| A video | `tab open app` → `compose tool "Create videos"` → `menu choose "Aspect ratio" Portrait` → prompt, send → `result wait` for minutes |
| A song | `compose tool "Create music"` → `menu choose Length Short`, `Vocals`, `Genre` → prompt, send |
| A report | `compose tool "Deep research"` → prompt, send → read the plan → `ui press "Start research"` |
| A setting | `tab goto browser` → `menu choose Permissions "Always ask"` → `tab state` |
| How much is left | `tab goto usage` → `tab state` |
| Two jobs at once | `GEMINI_TAB=a` and `GEMINI_TAB=b` before the commands |
