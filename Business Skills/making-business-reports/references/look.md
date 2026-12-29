---
type: Guide
title: Design Standards
description: Colours, font, pictures and room on the page.
status: draft
---

# Brand

If the project has a look of its own, use it. Change only the first block of `report.css`:

| Name | Is |
|---|---|
| `--accent` | The one strong colour: what matters in a chart, the edge of a key point |
| `--paper` `--card` `--ink` `--soft` `--hair` | Page, boxes, text, side text, thin lines |
| `--mid` `--pale` | Greys of the charts |
| `--night` `--bone` | Cover and dark boxes, and their text |
| `--words` `--titles` `--weight` | Fonts |

Fonts are files in `assets/`, with their licence. Nothing loads from the internet: a report has to open without it. The font that comes with it is Atkinson Hyperlegible Next, under the Open Font License.

# Pictures

- The cover works without one. With one: `<img src="assets/cover.jpg" alt="">` as the first child of the cover. Its lower part fades into the dark.
- Use the project's own pictures. A new one can come from the Gemini website if the owner says “browser use”.
- A picture of the product says what it is: “the design”, “a real screen”.
- Under 300 KB each, or the PDF is too heavy to send.

# Room

- 12 pixels free is the least. Too full: cut words first, then a row, then use `class="page tight"`. Never make the text smaller.
- A third empty: write what is missing, or join two pages. Don't stretch.
- One dark box, one `key` box and one chart are enough for a page.

# Charts

The accent colour is for what the page is about, and grey for the rest. Names stand at the line or below the bar. Never two scales in one chart, and no pie.
