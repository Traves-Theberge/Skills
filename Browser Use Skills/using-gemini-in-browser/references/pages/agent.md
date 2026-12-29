---
type: Page Guide
title: Agent and Task Automation
description: Work inside the owner's mail, calendar and websites.
resource: https://gemini.google.com/agent
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/19051148
  - resource: https://support.google.com/gemini/answer/17094710
---

**It acts in the owner's accounts.** Agent is one endless chat that can read Gmail, Calendar and Drive. Task does one job, and can use a browser.

# Controls

| Control | Does |
|---|---|
| Agent box | Sends to the agent |
| Agent input menu (+) | **Only** Upload files, Add from Drive, Google Photos. No tools and no model button |
| Reply to message, More options ▸ | On each message. *Not opened: messages are private* |
| Ideas to get started | Ready tasks. One press may start them |
| Task (in Chat, below the box) | The box says "Describe a task". Has tools and a model |
| Permission question | Don't allow, Allow once, Always allow |
| View live ▸ Take over task | The owner takes the task's browser. Go back to Gemini gives it back |

# Procedure

1. Check that the request really asks for this: it can write mail and change the calendar.
2. Send once, with `--acts`.
3. When Gemini asks for permission: Allow once, if it is exactly what the owner asked for. If it is more, show it to the owner. Always allow only if the owner said so.
4. Report what it did, from its own thread.
