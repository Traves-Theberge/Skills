# Skills

Skills for AI agents. Each one is a folder with a `SKILL.md`, and its `references/` is an [OKF](https://github.com/open-knowledge-format/open-knowledge-format) v0.3 bundle.

| Folder | Skills |
|---|---|
| [Browser Use Skills](Browser%20Use%20Skills/) | [using-gemini-in-browser](Browser%20Use%20Skills/using-gemini-in-browser/SKILL.md): everything on gemini.google.com, in the owner's own Chrome |

## Setup for browser use

The agent works inside the pages of your own Chrome, in background tabs. You need Chrome 144 or newer.

1. In Chrome, open `chrome://inspect/#remote-debugging` and allow remote debugging. It then shows `Server running at: 127.0.0.1:9222`.
2. Install the tool: `npm i -g chrome-devtools-mcp`
3. Connect: `chrome-devtools start --sessionId b0b0 --autoConnect --usageStatistics=false --performanceCrux=false`
4. Press **Allow** when Chrome asks. It asks once for each new session.

Use `--autoConnect`, not the address: it finds the server by itself.

While the switch is on, a program on this computer that you allow can reach every tab of that Chrome, with your sign-ins. The server listens only on this computer (`127.0.0.1`). Never open that port to a network, and turn the switch off when you don't need it.
