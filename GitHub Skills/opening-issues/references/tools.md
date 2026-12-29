---
type: Tool Interface
title: Command Reference
description: The commands, the files and what they refuse.
status: draft
---

`python scripts/work.py COMMAND`. It needs Python 3.9 and the GitHub CLI (`gh`), signed in. It prints `OK` (exit 0) or `REFUSED` (exit 1). `NOT READY` names what to fix, `LOOK` what to think about.

| Command | Does | Sends |
|---|---|---|
| `repo OWNER/NAME` | Default branch, rules, templates, labels, last titles | Nothing |
| `labels OWNER/NAME [--areas a,b] [--rename]` | Lists what is missing. `--rename` turns `bug`, `enhancement`, `documentation` into ours, and issues keep them. Without it the old ones stay beside ours, and then it can't rename them any more: use it the first time. It never deletes one | Only with `--yes` |
| `scaffold DIR` | Writes `.github/ISSUE_TEMPLATE/` and the pull request template, for people who open one by hand | Nothing |
| `similar OWNER/NAME "WORDS"` | Issues and pull requests, open and closed, with these words in the title | Nothing |
| `new KIND OWNER/NAME FILE` | A draft from the scaffold | Nothing |
| `check FILE [--offline]` | Title, sections, criteria, labels, secrets, similar issues, branch | Nothing |
| `pull OWNER/NAME NUMBER DIR` | Everything about a pull request, for a review | Nothing |
| `post FILE` | Checks again and shows it | Only with `--yes`. Then it reads it back |

KIND: `feature` `bug` `task` `research` for issues, `pr`, and for comments `update` `answer` `question` `decision` `triage` `reproduction` `blocked` `duplicate` `closing`.

# The Head of a Draft

One `key: value` for each line, between two `---` lines. Empty ones are ignored. Several values are separated by commas.

| Key | For |
|---|---|
| `repo` `kind` | All |
| `title` `labels` `assignee` `milestone` | Issues and pull requests |
| `parent` `blocked-by` | Issues: numbers |
| `base` `head` `draft: yes` `reviewer` | Pull requests. `head` is the branch, or `owner:branch` for a fork |
| `number` | Comments: where. Issues and pull requests: change this one instead of opening a new one. The old text is kept beside the draft |
| `replace` | Comments: the ID of your own older comment |
| `add-labels` `remove-labels` `close` | Comments. `close` is `completed`, `not planned` or `duplicate` |
| `style: house` | The repository's own form: no check of title, labels and sections |

# What It Refuses

Places left open, sections missing or empty, a title out of format, a criterion that nobody can test, a label that doesn't exist, keys and tokens, email addresses, folders with a person's name, the same comment twice, a second pull request for one branch.

It can't know a customer's name or a private project. Look for those yourself.
