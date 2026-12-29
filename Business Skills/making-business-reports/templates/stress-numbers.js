/* For the stress test. Who could buy, and who stays. Count from below: `people` who exist, the part you can `reach` in a year,
   the part of these that `tries` it, and of these the part that `buys`. `first` is the part that leaves in the first month, `leave` in each later one.
   With groups, these replace `leave` in GUESS. `sure` says where the numbers come from: Known and Fair need a source of research.js in brackets. */
const GROUPS = [
  { n: 'Dentists', people: 900, reach: .4, tries: .12, buys: .3, first: .08, leave: .03, sure: 'People: known, a public register [register]. The rest: guess' },
  { n: 'Shared offices', people: 300, reach: .5, tries: .15, buys: .3, first: .15, leave: .06, sure: 'Guess' },
  { n: 'Shops', people: 2500, reach: .2, tries: .05, buys: .2, first: .3, leave: .1, sure: 'People: fair, a trade list [trade]. The rest: guess' },
];
/* What there is to begin with. Hours are your own, in a month. */
const START = { cash: 6000, hours: 80, perCustomer: 1, perNew: 3 };
/* One thing goes badly at a time. `key`: add (new customers), leaveBy, price, cost, fixedBy, winningBy as a factor, or wait in months. */
const PRESSURE = [
  { n: 'Half as many new customers', key: 'add', by: .5 },
  { n: 'Twice as many leave', key: 'leaveBy', by: 2 },
  { n: 'We have to sell 20% cheaper', key: 'price', by: .8 },
  { n: 'A customer costs us half as much again', key: 'cost', by: 1.5 },
  { n: 'Fixed costs are half as much again', key: 'fixedBy', by: 1.5 },
  { n: 'Winning a customer costs double', key: 'winningBy', by: 2 },
  { n: 'We open three months later', key: 'wait', by: 3 },
];
