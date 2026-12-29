---
type: Tool Interface
title: Command Reference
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
| `tab close` | Closes it | | look | yes |
| `menu tree NAME` | Every entry of a dropdown, and every dropdown inside it | Closed again; names those that stayed shut | look | yes |
| `menu choose NAME ENTRY...` | Presses an entry: `menu choose Settings Theme Dark` | The entry was there | by entry | yes |
| `compose new`, `compose clear` | An empty chat, an empty box | The box is empty | prepare | yes |
| `compose temporary on\|off` | A chat that isn't kept | The switch | prepare | yes |
| `compose mode chat\|task` | Task works in the owner's accounts | The tab | prepare | yes |
| `compose tool NAME [off]` | Search Google, Create images, Create videos, Create music, Canvas, Deep research | Its Deselect button | prepare | yes |
| `compose model NAME` | Auto, Helium, Neon, Carbon | The model button | prepare | yes |
| `compose thinking LEVEL` | Low, Medium, High | | prepare | yes |
| `compose attach FILE...` | Files from the computer, without a file window | Remove NAME | prepare | yes |
| `compose detach NAME` | Takes one off | Its Remove button is gone | prepare | yes |
| `compose prompt FILE` | Replaces the text in the box | Exactly that text | prepare | yes |
| `compose send [--acts]` | Sends once. `--acts` in Task, Agent and Scheduled | The box still held our text; it went | send | yes |
| `result wait [SECONDS]` | Until the answer is finished | | look | yes |
| `result text` | The newest answer | There are words | look | yes |
| `result report FILE` | Saves a Deep research report with the addresses of its sources | At least one address | look | yes |
| `result stop` | Stops it | | prepare | |
| `result download [ENTRY] [--to FILE]` | Saves the newest picture, video, song (`Video` for the film) or canvas code | The new file, with its size. With `--to` it is a copy: the original stays in Downloads | look | yes |
| `mark file IN OUT.jpg MARK...` | Draws rings, lines and notes on a copy, to attach. The dependable way | Every mark could be read | prepare | yes |
| `mark compare BEFORE AFTER` | Says where two pictures differ | | look | yes |
| `mark open\|show FILE\|undo\|close` | The marking editor on the newest picture | It is open; the file is there | prepare | yes |
| `mark ring X,Y W,H [COLOR]`, `mark line X,Y...`, `mark note X,Y WORDS` | Draws and writes on the picture | Undo is possible; the note holds the words | prepare | by hand |
| `mark send FILE` | Sends picture, marks and text once | The editor closed | send | by hand |
| `mark animate` | Starts a video from the picture | | prepare | |
| `edit open\|objects\|close` | The tools editor, and what Gemini sees in the picture | | look | yes |
| `edit object WORD delete\|recolor RRGGBB\|say FILE` | Changes one object | Another picture is shown | send | delete, recolor |
| `edit erase X,Y... [--size N]` | Paints from point to point, and applies | Another picture | send | yes |
| `edit say FILE`, `edit resize SHAPE`, `edit restyle STYLE` | Changes the whole picture | Another picture | send | yes |
| `edit undo\|redo`, `edit save` | A step back or forward; saves the file | Another picture; the path | look | yes |
| `canvas read`, `canvas select WORDS` | Prints the document; selects the paragraph with these words | There is text; the tools appeared | prepare | yes |
| `canvas do Shorten\|Elaborate\|Formalize`, `canvas ask FILE` | Changes only the selected part | The document changed, and stopped changing | send | yes |
| `ui press LABEL [--public]` | Any other button or link. A name with Share needs `--public`: it can make a public link in one press | It was there | by button | yes |
| `ui switch LABEL on\|off` | Any switch | Its state | account | |
| `ui fill LABEL FILE` | Any other field | The text | prepare | yes |
| `ui upload LABEL FILE` | For a button whose menu has Upload files, such as Add sources | Its name is on the page | account | yes |

# Recipes

| Intent | Commands |
|---|---|
| A picture | `tab open image` → `compose attach` → `compose prompt` → `compose send` → `result wait` → `result download` |
| The next one larger or wider | `menu choose Resolution 2K`, `menu choose "Aspect ratio" 16:9` → prompt, send |
| Change one thing in a picture | `edit open` → `edit objects` → `edit object WORD say FILE` → `edit save` |
| Change one place | `mark file` → look at it → `compose attach` → `compose prompt` → `compose send` → `result wait` → `result download --to` → `mark compare` |
| A video | `tab open app` → `compose tool "Create videos"` → `menu choose "Aspect ratio" Portrait` → prompt, send → `result wait` for minutes |
| A song | `compose tool "Create music"` → `menu choose Length Short`, `Vocals`, `Genre` → prompt, send → `result wait` → `result download` |
| A page or small app | `compose tool Canvas` → prompt, send → `result wait` → `result download` |
| A report | `compose tool "Deep research"` → prompt, send → read the plan → `ui press "Start research"` → `result report FILE` |
| Change one part of a document | `canvas select` → `canvas ask` → `canvas read` |
| A schedule | The order in [Scheduled](pages/scheduled.md) |
| A setting | `tab goto browser` → `menu choose Permissions "Always ask"` → `tab state` |
| How much is left | `tab goto usage` → `tab state` |
| Two jobs that wait for Gemini | `GEMINI_TAB=a` and `GEMINI_TAB=b` before the commands. Send both, one after the other, then wait. Never run commands at the same moment |
