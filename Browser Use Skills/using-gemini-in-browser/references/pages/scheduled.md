---
type: Page Guide
title: Scheduled Tasks
description: Tasks that run later or again and again.
resource: https://gemini.google.com/scheduled
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/17094710
  - resource: https://support.google.com/gemini/answer/16316416
---

**Everything sent here is a task.** Even text left in this box becomes one when Enter is pressed.

# Controls

| Control | Does |
|---|---|
| Filter by status ▸ | All, Active, Paused, Completed |
| Box "Describe a task" | Makes a task from text |
| Create a scheduled task | Opens the form below |
| Schedule title, Plan | The name, and what to do each time |
| Schedule frequency ▸ | Hourly, Daily, Weekly, Monthly, Yearly, Once |
| Schedule run time ▸ | Every full hour. Runs are approximate, and use more of the limit at busy hours |
| Schedule end date ▸ | Never, On date |
| Save changes, Cancel edits | |
| Suggested | Five ready tasks. Four use the owner's mail or calendar |
| A task in the list | Shows its name, frequency and state. Pressing it opens the form again: that is Edit |
| In that form, More options ▸ | Pause or Resume, Run now, Delete. **Delete asks nothing first** |
| Go to chat | The answers. Off until it has run |

Times: once, hourly, daily, weekly, monthly, yearly (Pro and Ultra); otherwise once a day. Also "watch my Gmail" and "watch a topic".

# Procedure

1. Take what and when from the request. Ask only for what is missing.
2. `tab goto scheduled`, `ui press "Create a scheduled task"`, `ui fill "Schedule title" FILE`, `menu choose "Schedule frequency" Weekly`, then time and end in the same way.
3. The plan: `compose prompt FILE`. While the form is open, it fills in Plan and not the box behind it. Say which apps it may use. **Never `compose send` here**: that makes a second task.
4. `ui press "Save changes"`, once. Then `tab state`: the name must be in the list, with "Waiting to run". Tell the owner when it runs.
5. To try it: open it, `menu choose "More options" "Run now"`. The answer opens as a new chat.
6. To delete it: open it, check the title, then More options ▸ Delete. Its chats stay, and are deleted separately.

Limits: 50 active with Pro or Ultra, 10 otherwise. The answer is prepared up to an hour early, so prices can be old. History must be on.
