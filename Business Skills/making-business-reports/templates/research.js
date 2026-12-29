/* The research behind the report. `report.py check` compares it with the numbers and pages; `report.py sources` opens each address and looks for the words. */
const RESEARCH = {
  /* Written BEFORE the first search: what you want to know, and which finding would speak against the idea. Don't change it afterwards. */
  questions: [
    { ask: 'How many dentists are in the area?', against: 'Fewer than 500' },
    { ask: 'What do others charge for plant care?', against: 'Less than $50 a month for the same' },
  ],
  /* Every search, also those that found nothing. `side`: for, against or open. At least a third look against the idea. */
  searches: [
    { words: 'office plant care monthly price', side: 'open', found: 'Two price pages' },
    { words: 'cancelled office plant service not worth it', side: 'against', found: 'Nothing' },
  ],
  /* If nothing was researched: why. The report then says so. */
  skipped: '',
  /* A second look at the claims by somebody who doesn't know what the owner hopes for. A final report needs it.
     `fresh`: true only if it was another person or agent, who didn't write the report. */
  second: { by: '', fresh: false, date: '', checked: 0, wrong: 0 },
};
/* `says`: the exact words or figure on the page. `first: true`: first-hand, such as a bill, a register or the maker's own page.
   `side`: for, against or open. `weight` from 0 to 5: references of the skill. An own paper has `file` in place of `where`.
   `byHand`: how you read it, if the tool can't: 'a picture on the page', 'a PDF, page 3'. */
const SOURCES = [
  { id: 'rent', what: 'Quotes for rent and insurance', file: 'papers/quotes.pdf', says: '400', read: '2027-01-01', first: true, side: 'open', weight: 5 },
  { id: 'register', what: 'Public register of dentists', where: 'https://example.com/register', says: '900 dentists', read: '2027-01-01', first: true, side: 'for', weight: 3 },
  { id: 'trade', what: 'Trade list of shops', where: 'https://example.com/shops', says: 'about 2,500', read: '2027-01-01', side: 'for', weight: 3 },
];
