---
type: Page Guide
title: Customize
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
| Connectors | `/customize/connectors` | Search, Create custom app, Installed, All. An installed one opens a page with More options ▸ Disconnect |
| Skills | `/customize/skills` | Search, Create ▸, "Gems migrated to skills" (Not now, Review), All |

**Create ▸ (skills)**: Create with Gemini, Create manually, Upload (a SKILL.md, folder or zip). *From the help pages.* On a skill, More ▸ Edit with Gemini, Replace skill, Share skill, Activate or Deactivate, Download, Delete.

**Create custom app**: the address of an MCP server, then Next. That server gets access to what the owner sends it.

# Order

1. `customize list connectors`.
2. To add one: tell the owner what access it gets. The owner presses the consent screen.
3. In a chat, `@name` uses a connector and `/name` a skill.
