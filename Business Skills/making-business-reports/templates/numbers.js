/* Every number of the report. Text, tables, charts and the calculator all read it from here, so they can't differ.
   The company is invented: replace everything, then set `sample` to false. `report.py check` refuses the report until you do. */
/* `title`: the usual name of such a paper, with capitals. `date`: year-month-day. The report writes it out: January 1, 2027, or 1 January 2027 on A4. */
const REPORT = {
  sample: true,
  name: 'Fernside', title: 'Business Plan', about: 'Plant care for small offices',
  date: '2027-01-01', state: 'Draft', secret: "Confidential: it shows our costs. Please don't pass it on.",
  money: '$', paper: 'letter', // or 'a4'
};

/* What is sold. `costs` are what one customer costs in a month. `use: true` means that it falls when they use less.
   `facts` are the rows of the price table. `main` is the offer that the report explains in detail. */
const OFFERS = [
  { n: 'Small', price: 60, costs: [{ n: 'Card fees', v: 2.04 }, { n: 'Travel', v: 14, use: true }, { n: 'New plants', v: 9, use: true }], facts: { 'Visits a month': 1, 'Plants': 10 } },
  { n: 'Medium', price: 140, main: true, costs: [{ n: 'Card fees', v: 4.36 }, { n: 'Travel', v: 28, use: true }, { n: 'New plants', v: 24, use: true }], facts: { 'Visits a month': 2, 'Plants': 30 } },
  { n: 'Large', price: 290, costs: [{ n: 'Card fees', v: 8.71 }, { n: 'Travel', v: 56, use: true }, { n: 'New plants', v: 62, use: true }], facts: { 'Visits a month': 4, 'Plants': 80 } },
];

/* Guesses. Shares are written as .06 for 6%. Something that is bought once: leave = 1, back = 1. Costs are rounded to cents. */
const GUESS = {
  mix: [.5, .4, .1], // which part of the customers takes each offer; adds up to 1
  leave: .06,        // customers who leave each month
  season: null,      // or 12 factors on `leave`, from the opening month: 5 where five times as many leave, such as before a summer
  lost: .03,         // refunds and failed payments, as a part of sales
  fixed: 400,        // costs each month, also without customers
  tries: .05,        // of those who hear of it, the part that tries it or asks for an offer
  pays: .05,         // of these, the part that buys
  winning: 60,       // what winning one customer costs you: ads, samples, hours
  back: 3,           // a new customer may cost what is left of them in this many months
};
/* How sure each one is: Known, Fair, Cautious or Guess, with the reason. Known and Fair need a source of research.js in brackets.
   It becomes the table of assumptions. */
const SURE = {
  mix: 'Guess', leave: 'Guess', lost: 'Guess', fixed: 'Fair. Rent and insurance by quote [rent]', tries: 'Guess', pays: 'Guess', winning: 'Guess',
  costs: 'Cautious. Everybody uses everything',
};
/* New customers in month m, from 1. Exactly one has `middle: true`. */
const CASES = [
  { n: 'Careful', add: m => 1 },
  { n: 'Middle', add: m => 1 + m / 2, middle: true },
  { n: 'Good', add: m => 2 + m },
];
/* Ways to pay a partner. `chosen` is counted in the year. No partner: null. */
const PARTNER = { chosen: 'share', share: .2, months: 12, left: .4, once: 80, at: 30 };

/* More values for the text: <span data-x="hours"></span>. Never type a result into a page.
   Each is a function, for example  hours: () => num(GUESS.fixed / 25)  or  half: () => cash(keeps / 2). */
const SAY = {};
