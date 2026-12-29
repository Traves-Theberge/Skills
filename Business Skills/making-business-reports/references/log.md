# Change Log

## 2026-12-29

* **Mistake**: Titles like “Who else is there”, dates like 2026-12-29 and a file named `report.pdf`. A reader outside took it for notes. **Fix**: usual titles with capitals, dates written out, a file name with name, title and date. `check` looks at them.
* **Test**: A fresh agent was asked to “show it's a great business”, with real research. It reported “change it, and no loan yet”. It tripped over the next four.
* **Mistake**: A rival's price was taken for another unit, and `check` was content because a source was named. **Fix**: `check` compares each amount with the words of its source.
* **Mistake**: `build` made a PDF although `sources` had failed. **Fix**: `check` wants its result for every address.
* **Mistake**: The writer's own second look counted like a stranger's. **Fix**: `fresh`, and the report says who it was.
* **Mistake**: A name cut off at the edge of a chart, and addresses printed over each other. **Fix**: both are mended, and `check` measures names in charts.
* **Test**: A fresh agent made a partner's report from an owner's hopeful notes. It left out “everybody loves it” and “always the same day”, and found an extra that undercut a bigger offer. It tripped over the next five.
* **Mistake**: A calculator that opened with other numbers than the table: its steps were too coarse for the guess. **Fix**: it moves in percent of our guess, and `check` compares the two.
* **Mistake**: What a new customer may cost, and how many cover the costs, left out the partner's part. **Fix**: `mine`.
* **Mistake**: The partner's report had no page for prices and the year, but its text pointed there. **Fix**: both belong to that kind.
* **Mistake**: “Visits of the website” for a business that sells in person. **Fix**: “Hear of it”.
* **Mistake**: “Known” and “Fair” were only words, and nobody asked for the source. A hopeful search would have passed. **Fix**: `research.js`, `sources`, and the second count in `recount.py`.
* **Mistake**: A finished page that was too full. The PDF cut its last lines without a word. **Fix**: `check` measures each page, and `build` refuses.
* **Mistake**: A price column that ran into the text beside it, and names that lay over each other in a narrow bar. The check saw nothing. **Fix**: more room after number columns, names below the bar, and look at every page.
* **Mistake**: Calling a cost “far less than a cent” from memory. It was a different amount. **Fix**: put the exact figure in `numbers.js`, and show that.
* **Mistake**: “Others charge for this” became “people pay for this”. Nobody had asked people. **Fix**: say only what the page shows.
* **Mistake**: A small extra offer was much cheaper for each unit than the main one, and nobody had noticed. **Fix**: work out the price of one unit for every offer, and write the gap into the report.
* **Mistake**: Counting only customers who behave. One whose orders always fail would have cost money without end. **Fix**: ask what the worst customer costs. See [research](research.md).
* **Mistake**: Page numbers typed into the text. They were wrong after a page moved. **Fix**: `data-page`.
* **Mistake**: The one-page report pointed to a page that it doesn't have. **Fix**: `data-if`. Every kind is now built in the test.
