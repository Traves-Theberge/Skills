---
type: Tool Interface
title: Command Reference
description: The commands, the number model and the parts of a page.
status: draft
---

`python scripts/report.py COMMAND`. Every command checks its result and prints `OK` (exit 0) or `NOT PROVEN` (exit 1). It needs Python 3.9 and Chrome or Edge, which runs hidden with a profile of its own. Only `sources` uses the internet.

# Commands

| Command | Does | Checks | Tried |
|---|---|---|---|
| `new DIR KIND` | A new report from the templates | The folder is new or empty | yes |
| `pages` | All pages, and the pages of each kind | | yes |
| `add DIR PAGE [AFTER]` | One more page, at its usual place or after AFTER | It wasn't there | yes |
| `drop DIR PAGE [--written]` | Takes a page out. `--written` also when somebody wrote on it | It is gone | yes |
| `check DIR` | Measures every page | No `[[..]]` left, no empty value, no missing picture, nothing from the internet, not too full or too wide. Every amount has a source. Facts and comparisons name one, a strength in a SWOT names two, and the search looked at both sides. Everything is counted a second time by `recount.py` | yes |
| `sources DIR` | Opens each address of `research.js` | The words of `says` stand there. `check` wants this for every address. What the tool can't read (a picture, a PDF, a page that refuses) needs `byHand` | yes |
| `build DIR` | `check`, then the PDF. Its name is Name-Title-Date.pdf, from `REPORT` | The PDF has as many pages as the report | yes |
| `look DIR [N...\|calc]` | A picture of each page or of the calculator, in a temporary folder | Every picture is there | yes |
| `scan DIR WORD...` | Looks for private words in the text | None is there. Give it names, addresses, secret figures | yes |

It refuses a title without capitals and a date that isn't written out, such as 2027-01-31 or 1/2/27 on a page.

`check` also prints `LOOK`: guesses that carry the profit, hopeful guesses, old sources, viability tests that don't hold. They don't stop the report, but the report has to say them.

# Files of a Report

| File | Holds | Change it |
|---|---|---|
| `numbers.js` | Name, date, offers, costs, guesses, cases, partner's pay | Always first |
| `research.js` | Questions, searches, sources, second look | Always |
| `report.html` | The pages | Always |
| `report.css` | The look | The first block, for the brand |
| `report.js` | Sums, tables, charts, calculator | Rarely |
| `Name-Title-Date.pdf` | The result. Send only this one: the others show every cost | By `build` |

# Values for the Text

Write `<span data-x="NAME"></span>`.

| Name | Is |
|---|---|
| `name` `title` `about` `date` `state` `secret` | From `REPORT` |
| `prices` | Lowest to highest price |
| `main` `mainPrice` `mainLeft` | The main offer, its price, what is left of it |
| `average` `keeps` `mine` | What a customer pays on average in a month, what is left, and what is left after the partner's part |
| `fixed` `even` | Fixed costs, and how many customers cover them |
| `win` | What a new customer may cost at most |
| `endCustomers` `endSales` `yearSales` `yearOurs` | The middle case after 12 months, rounded to two digits |
| `yearNew` `yearTries` `monthVisits` | What the middle case needs |
| `share` `shareMonths` | The partner's part |

Anything else goes in `SAY` in `numbers.js`, as a function: `SAY = { half: () => cash(keeps / 2) }`. There you can use `num`, `cash(n, digits)`, `pct`, `rough` (two digits, for guesses), `pays` and `keeps` (one customer on average in a month), `left(OFFERS[0])`, `mid.y` (the twelve months) and `total(mid.y, 'sales')`.

`<tr data-s="rent register">` or any element with `data-s` gets the numbers of these sources.

`<span data-page="rivals"></span>` is the number of that page. `data-if="rivals"` keeps an element only if that page exists.

# Tables and Charts

These fill themselves where the id stands: `offers`, `split`, `cases`, `lines`, `assumed`, `deals`, `funnel`, `sources`, `research`, and `inputs`, `out`, `calcline` in the calculator. Each one once in a report.

# Other Businesses

- **Bought once** (a product, a job): `leave: 1` and `back: 1`. “Customers” is then the buyers of a month: say so on the page.
- **Seasons**: new customers by month in `CASES`, for example `m => [0,9,4,2,1,1,1,0,0,0,0,1][m-1]`. Months when many leave: `season` in `GUESS`.
- **Hours**: an offer is a typical job, with the hours as a cost.
- **Something extra beside it** (a single job, one more unit): not in `OFFERS`, or `mix` counts it as a customer. Put its price and cost in `SAY`, and compare the price of one unit with the main offer.
- **No partner**: `PARTNER = null`, and `drop DIR partner`.
- **Another shape** (rent, stock, commissions): work it out in `SAY` or a small table of its own, and take the `year` page out rather than force it.
