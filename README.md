# Skills

Skills for AI agents. Each one is a folder with a `SKILL.md`, and its `references/` is an [OKF](https://github.com/open-knowledge-format/open-knowledge-format) v0.3 bundle.

| Folder | Skills |
|---|---|
| [Browser Use Skills](Browser%20Use%20Skills/) | [using-gemini-in-browser](Browser%20Use%20Skills/using-gemini-in-browser/SKILL.md): **Gemini Browser Operations.** Everything on gemini.google.com, in the owner's own Chrome |
| [Business Skills](Business%20Skills/) | [making-business-reports](Business%20Skills/making-business-reports/SKILL.md): **Business Report Production.** Business plans, price, market and status reports as a PDF. Every fact needs a source, and every number is counted twice |
| | [stress-testing-business-ideas](Business%20Skills/stress-testing-business-ideas/SKILL.md): **Business Viability Testing.** Is it viable, who buys, who stays, who leaves, what breaks it, and a SWOT. Needs the skill above |
| [GitHub Skills](GitHub%20Skills/) | [opening-issues](GitHub%20Skills/opening-issues/SKILL.md): **Issue Opening.** One title format, one scaffold, testable acceptance criteria and one set of labels. Holds the tool for all four |
| | [opening-pull-requests](GitHub%20Skills/opening-pull-requests/SKILL.md): **Pull Request Opening.** The same titles and sections, with a proof for each criterion |
| | [commenting-on-issues](GitHub%20Skills/commenting-on-issues/SKILL.md): **Issue Commenting.** Ten kinds of comment, from triage to closing, and replies in reviews |
| | [reviewing-pull-requests](GitHub%20Skills/reviewing-pull-requests/SKILL.md): **Pull Request Review.** A walkthrough, proven findings on the lines, suggested changes and a verdict |

## Install

Link a skill's folder into the skills folder of your agent, so that a change here works at once. In PowerShell, from this folder:

    foreach ($s in Get-ChildItem -Directory 'Business Skills', 'Browser Use Skills', 'GitHub Skills') { New-Item -ItemType Junction -Path "$HOME\.claude\skills\$($s.Name)" -Target $s.FullName }

On macOS or Linux: `ln -s "$PWD"/*Skills/*/ ~/.claude/skills/`

The business reports need Python 3.9 and Chrome or Edge. The GitHub skills need Python 3.9 and the [GitHub CLI](https://cli.github.com), signed in.

## Setup for Browser Use

The agent works inside the pages of your own Chrome, in background tabs. You need Chrome 144 or newer.

1. In Chrome, open `chrome://inspect/#remote-debugging` and allow remote debugging. It then shows `Server running at: 127.0.0.1:9222`.
2. Install the tool: `npm i -g chrome-devtools-mcp`
3. Connect: `chrome-devtools start --sessionId b0b0 --autoConnect --usageStatistics=false --performanceCrux=false`
4. Press **Allow** when Chrome asks. It asks once for each new session.

Use `--autoConnect`, not the address: it finds the server by itself.

While the switch is on, a program on this computer that you allow can reach every tab of that Chrome, with your sign-ins. The server listens only on this computer (`127.0.0.1`). Never open that port to a network, and turn the switch off when you don't need it.
