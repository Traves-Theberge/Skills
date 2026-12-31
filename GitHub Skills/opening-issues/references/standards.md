---
type: Standard
title: Writing Standards
description: Titles, descriptions, acceptance criteria and labels for issues and pull requests.
status: draft
---

# Titles

`type(area): do something`, for issues and pull requests alike. The pull request that finishes an issue takes its title word for word, so the history reads as one list.

- It says what will be true afterwards, as an order: `fix(queue): keep messages after a restart`. Not the symptom ("queue broken") and not the method ("refactor QueueStore").
- At most 72 characters, a small letter after the colon, no mark at the end.
- `area` is one word for a part of the project that already has a name: a folder, a program, a page. Without a clear one, leave it out.
- `!` before the colon when people have to change something: `feat(api)!: require a key for each call`.

| Type | For | Label |
|---|---|---|
| `feat` | Something new that people can do | `type: feature` |
| `fix` | Something that doesn't work as it should | `type: bug` |
| `perf` | Same result, faster or cheaper | `type: performance` |
| `refactor` | Same behaviour, better code | `type: refactor` |
| `docs` `test` | Only words, only tests | `type: docs` `type: test` |
| `build` `ci` `chore` | Building, dependencies, upkeep | `type: chore` |
| `research` | A question. Issues only | `type: research` |

# Description

Three parts, always in this order:

| Part | Answers | Poor | Good |
|---|---|---|---|
| What Is This | The thing itself, for somebody who doesn't know it | "Improve queue handling" | "Messages that wait in the queue are lost when the server restarts." |
| Why It Is Important | Who, how often, what it costs | "Users want this" | "Every update restarts the server. Whoever asked just before gets no answer and isn't told." |
| What It Does | What one sees afterwards | "Uses a write-ahead log" | "After a restart the queue goes on with the oldest message." |

No numbers without a source. "Reported by a user, not seen by me" is a good sentence.

# Acceptance Criteria

The usual form is Given, when, then. Each one can be answered with yes or no by somebody else, with a command, a click or a look.

- Form: "Given a full queue, when the server restarts, then all messages are answered in their old order."
- Each line stands alone, because it is copied into the pull request: "given notes of ann and bob", not "given that file".
- One result for each line, and three to seven lines. More than that: split the issue.
- One line for what must not happen or change, and one for the failure ("Given a full disk, ...").
- "Works properly", "as expected", "user-friendly" and "etc." are refused. Give the number or the exact words.

In a pull request the same lines come back word for word: `- [x] ... Proof: ...`, `- [ ] ... Failed: ...` for one that you tried and that isn't met, or `- [ ] ... Open: ...` for one that isn't done or tried yet.

# Implementation Notes

Required on features, bugs and tasks. A person can ask; an agent that starts alone can't.

| Line | Holds |
|---|---|
| Start here | The file and function, or the page where it shows. You looked: no guess from the name |
| Check with | The command or steps that show it is done, tried by you as far as that goes today |
| Don't change | What others rely on: a format, a call, a table. "Nothing special" is an answer |
| Cause (bugs) | Proven with its line, a guess marked as one, or "Not known" |

Say where, not how: the way to build it is for whoever builds it. "Not known" for the first two means `status: triage`, not `ready`.

# Labels

| Group | On an issue | On a pull request |
|---|---|---|
| `type: ...` | One | One |
| `priority: critical`, `high`, `medium`, `low` | One | None |
| `status: triage`, `ready`, `needs info`, `blocked` | One | None: draft, open and merged say it |
| `size: XS` to `XL` | None | One. The tool counts and sets it |
| `area: ...` | One, if the project uses them | The same |
| `breaking change`, `security` | When true | When true |

Priority is about harm, not about who asks. `critical` is only for lost data, a security hole, or nobody being able to work. A guess of yours is said to be one when you hand it over.

`status: ready` means that every criterion can be tested and nothing is unknown that would change the work. Otherwise it is `triage`.

# Tags

Only what the repository already uses: milestone, assignee, parent, blocked-by. Never invent a milestone and never assign somebody who didn't ask for it.

# House Style

A repository with its own templates, title format or labels keeps them, and so does every repository that belongs to others. Fill **their** form, and put `style: house` in the head: the tool then checks only for places left open, secrets and names. Existing labels go in as they are called there.

# Words

Plain and short. No praise, no "simply", no emoji, no apology. Code, commands and errors stand in code blocks, exactly as they were. Pictures only when words can't show it.
