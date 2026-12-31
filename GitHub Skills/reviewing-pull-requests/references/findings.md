---
type: Standard
title: Findings
description: How to prove a finding, how to weigh it, and the fields of review.json.
status: draft
---

# Proof

Before you write a finding down, answer three things:

1. **With what input or state does it go wrong?** Name it.
2. **What happens then?** The wrong result, not "could be a problem".
3. **What would make me wrong?** A check earlier, a type, a caller that never does that. Go and look for it.

The best proof is a run. Next is the path through the code, line by line. Say in `proof` which one it is and what you saw: the author reads it. If the finding rests on something you couldn't see, say so in `problem`, or make it a `question` on its line. The summary is only for questions that belong to no line.

# Severity

| Severity | Means | Stops merging | Where it goes |
|---|---|---|---|
| `critical` | Lost data, a security hole, a crash for everybody | Yes | On the line |
| `major` | Wrong in a case that will happen. It has to be fixed first | Yes | On the line |
| `minor` | Wrong in a rare case, or it will cost time later | No | On the line |
| `question` | You need to know something before you can judge it. No `fix` needed, and `proof` says why you ask | No | On the line |
| `trivial` | Better, but not wrong | No | One folded list in the summary, at most five |

The tool writes "Blocking" or "Non-blocking" on each one, so the author sees at once what has to be done. In doubt, take the lower one. Ten findings of the same kind are one finding that names the other places.

# Tone

Write about the code, never about the person: "this line drops the last row", not "you forgot". Say why it matters, once. A question is a real question, not a hidden order.

# Fields

| Field | Holds |
|---|---|
| `event` | `REQUEST_CHANGES`, `COMMENT` or `APPROVE` |
| `verdict` | Empty, or other words for the verdict when `event` can't say it |
| `summary` | Two to four sentences: what the change does, whether it reaches its aim, the most serious thing. Questions that belong to no line |
| `walkthrough` | `{"files": ["a.py", "b.py"], "change": "..."}`, grouped by what belongs together. Every changed file once |
| `criteria` | `{"text": "...", "state": "met", "proof": "..."}`. State: `met`, `not met`, `unclear` |
| `checks` | `{"name": "...", "state": "passed", "note": "..."}`. State: `passed`, `failed`, `not run`. Good ones to have: title, description, tests, linter |
| `earlier` | Only in a second review: your older findings, filled in. Give each a `state` (`fixed`, `still open`, `withdrawn`) and a `proof` |
| `findings` | See below |

A finding:

```json
{
  "path": "src/queue.py", "start_line": 40, "line": 42,
  "severity": "major", "category": "data",
  "title": "A restart loses the message in progress",
  "problem": "The message is deleted before it is answered. If the server stops in between, nobody answers it.",
  "fix": "Delete it after the answer was sent.",
  "suggestion": "    send(answer)\n    delete(message)",
  "proof": "Ran it: stopped at line 41, the table is empty, no answer."
}
```

- `line` is the number after `R` in `diff.txt`. For a deleted line it is the number after `L`, with `"side": "LEFT"`. `start_line` only for several lines, in the same block.
- `suggestion` replaces **exactly** the lines from `start_line` to `line`, with their indentation. Only when it is complete and you are sure. Leave the field out otherwise.
- `title` names the problem in a few words.
- An empty `suggestion` (`""`) deletes the lines.
- When a change breaks something in another file, put the finding on the changed line that causes it, and name the other place in `problem`.
- A line that isn't in the diff is allowed. The finding then goes into the summary.

The tool adds the prompt for coding agents to each finding by itself.
