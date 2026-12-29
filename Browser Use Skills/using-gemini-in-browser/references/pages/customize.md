---
type: Page Guide
title: Connectors and Skills
description: Connectors and skills.
resource: https://gemini.google.com/customize
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/13695044
  - resource: https://support.google.com/gemini/answer/17094296
  - resource: https://support.google.com/gemini/answer/17209137
---

Reading changes nothing. Add, Disconnect, Create and Delete change the owner's account: do them when that is the request.

# Tabs

| Tab | Address | Has |
|---|---|---|
| Discover | `/customize` | Search; Popular, From Google, Everyday tools; an Add button on each |
| Connectors | `/customize/connectors` | Search, Create custom app, Installed, All. An installed one opens a page: what it can do, three example prompts, and Disconnect. More options ▸ has Disconnect too |
| Skills | `/customize/skills` | Search, Create ▸, "Gems migrated to skills" (Not now, Review), All |

**Create ▸ (skills)**: Create with Gemini, Create manually, Upload (a SKILL.md, folder or zip). On a skill, More options ▸ Use now, Edit with Gemini, Edit manually, Share skill (**public**), Download, Replace skill, Uninstall, Delete. A skill that says "Needs review" has only Edit manually, Download and Delete.

**Create custom app**: "Connect to an MCP server": its https address, Additional settings, then Next. That server gets access to what the owner sends it.

# Procedure

1. `tab goto connectors`, `tab state`.
2. To add one: tell the owner what access it gets. The owner presses the consent screen.
3. In a chat, `@name` uses a connector and `/name` a skill.
