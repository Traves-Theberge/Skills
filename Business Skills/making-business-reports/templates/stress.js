/* The stress test: market from below, who stays, viability, and pressure on one guess at a time. report.js calls it. */
function stress() {
  const W = 676, W0 = START.cash, low = y => { let c = W0, min = W0; y.forEach(r => { c += r.ours; min = Math.min(min, c) }); return min };
  const run = change => { const y = year(mid.add, change); return { ours: total(y, 'ours'), low: low(y) } }, base = run({}), careful = low(runs[0].y);

  /* Market */
  const all12 = sum(GROUPS, buyers), step = (n, f) => row(n, ...GROUPS.map(g => num(rough(f(g)))), `<b>${num(sum(GROUPS, g => rough(f(g))))}</b>`);
  put('#market-table', head('', ...GROUPS.map(g => g.n), 'Together') + step('There are', g => g.people) + step('We can reach in a year', g => g.people * g.reach) + step('Would try it', g => g.people * g.reach * g.tries) + step('<b>Would buy</b>', buyers));
  put('#market-sure', '<tr><th style="width:26%">Group</th><th>Reach, try, buy</th><th>Where that comes from</th></tr>' + GROUPS.map(g => `<tr><td>${g.n}</td><td>${pct(g.reach)}, ${pct(g.tries)}, ${pct(g.buys)}</td><td>${cite(g.sure)}</td></tr>`).join(''));

  /* Who stays */
  const of100 = g => a => 100 * stayOf(g, a), stayOf = (g, a) => remain(g, a), months = f => sum(Array.from({ length: 36 }), (_, a) => f(a)), avg = a => stays(a), greys = ['--ink', '--mid', '--soft', '--pale'];
  const best = [...GROUPS].sort((a, b) => stayOf(b, 12) - stayOf(a, 12)), curve = f => Array.from({ length: 13 }, (_, m) => ({ m, c: f(m) }));
  lines($('#staylines'), GROUPS.map(g => ({ n: g.n, color: g == best[0] ? '--accent' : greys.shift() || '--pale', y: curve(of100(g)) })));
  put('#staying-table', head('Of 100 who begin, still there', ...GROUPS.map(g => g.n), 'All') + [1, 3, 6, 12].map(a => row(`after ${a} month${a > 1 ? 's' : ''}`, ...GROUPS.map(g => num(of100(g)(a))), `<b>${num(100 * avg(a))}</b>`)).join('') + row('Leave in the first month', ...GROUPS.map(g => pct(g.first)), pct(1 - avg(1))) + row('Leave in each later month', ...GROUPS.map(g => pct(g.leave)), '') + row('Months they stay, counted up to 36', ...GROUPS.map(g => num(months(a => stayOf(g, a)))), num(months(avg))));

  /* Viability. `life` is what a customer leaves in up to 36 months, without the partner's part. The limits are rules of thumb: change them here if the business has better ones. */
  const paid = PARTNER && PARTNER.chosen == 'share' ? PARTNER.share * pays * sum(Array.from({ length: PARTNER.months }), (_, m) => avg(m)) : 0, life = keeps * months(avg) - paid, win = GUESS.winning, plus = mid.y.find(r => r.ours > 0)?.m, end = mid.y[11], work = r => r.c * START.perCustomer + r.add * START.perNew, busy = mid.y.reduce((a, b) => work(b) > work(a) ? b : a), need = work(busy);
  const grade = (v, good, thin) => v >= good ? 'Holds' : v >= thin ? 'Thin' : 'Fails', tests = [
    { n: 'Each customer leaves money', v: `${cash(mine)} of ${cash(pays)} a month`, limit: '30% or more', mark: mine <= 0 ? 'Fails' : grade(mine / pays, .3, 0) },
    { n: 'A customer brings back what winning them costs', v: win ? `${cash(rough(life))} for ${cash(win)}` : 'Cost of winning is not known', limit: '3 times or more', mark: win ? grade(life / win, 3, 1) : 'Open' },
    { n: 'A month pays for itself', v: plus ? `from month ${plus}` : 'not in the first year', limit: 'by month 6', mark: grade(-(plus || 99), -6, -12) },
    { n: 'The money lasts, middle case', v: `lowest point ${cash(rough(base.low))} of ${cash(W0)}`, limit: 'a quarter stays', mark: grade(base.low, W0 / 4, 0) },
    { n: 'The money lasts, careful case', v: `lowest point ${cash(rough(careful))}`, limit: 'above zero', mark: careful >= 0 ? 'Holds' : 'Fails' },
    { n: 'There are enough people', v: `${num(rough(all12))} would buy, ${num(news)} needed`, limit: '3 times or more', mark: grade(all12 / news, 3, 1) },
    { n: 'Your hours are enough', v: `${num(need)} of ${num(START.hours)} hours in month ${busy.m}, the busiest`, limit: '80% or less', mark: grade(-need / START.hours, -.8, -1) },
  ], sign = { Holds: '✓', Thin: '!', Fails: '✕', Open: '?' };
  put('#tests', '<tr><th>Test</th><th>Result</th><th>Limit</th><th style="width:13%">Mark</th></tr>' + tests.map(t => `<tr><td>${t.n}</td><td>${t.v}</td><td>${t.limit}</td><td><span class="mark ${t.mark.toLowerCase()}">${sign[t.mark]} ${t.mark}</span></td></tr>`).join(''));

  /* Pressure: one at a time, then the three worst together. The breaking point is where the money runs out in the middle case. */
  const breaks = p => {
    if (base.low < 0) return 'It runs out as it is';
    if (p.key == 'wait') { for (let w = 1; w <= 12; w++) if (run({ wait: w }).low < 0) return `${w} month${w > 1 ? 's' : ''} later`; return 'Not in the first year' }
    let a = 1, b = p.by < 1 ? 0 : 20; if (run({ [p.key]: b }).low >= 0) return 'Not in the first year';
    for (let i = 0; i < 40; i++) { const m = (a + b) / 2; run({ [p.key]: m }).low < 0 ? b = m : a = m }
    return p.by < 1 ? `at ${num(a * 100)}% of our guess` : `at ${a.toFixed(1)} times our guess`;
  };
  const hit = PRESSURE.map(p => ({ ...p, ...run({ [p.key]: p.by }), at: breaks(p) })).sort((a, b) => a.ours - b.ours), three = run(Object.fromEntries(hit.slice(0, 3).map(p => [p.key, p.by])));
  const rows = [{ n: 'Middle case, as we guess it', ...base, at: '' }, ...hit, { n: 'The three worst together', ...three, at: '' }], bold = r => r.at ? x => x : x => `<b>${x}</b>`;
  put('#pressure-table', head('If this happens', 'Left for us in the year', 'Lowest point of the money', 'The money runs out') + rows.map(r => row(...[r.n, cash(rough(r.ours)), cash(rough(r.low)), r.at].map(bold(r)))).join(''));
  { const min = Math.min(0, ...rows.map(r => r.ours)), max = Math.max(0, ...rows.map(r => r.ours)), l = 246, room = W - l - 116, x = v => l + 58 + (v - min) / (max - min || 1) * room, h = 21;
    put('#weights', `<svg viewBox="0 0 ${W} ${rows.length * h}" width="100%" role="img" aria-label="Left for us in the year: ${rows.map(r => r.n + ' ' + cash(rough(r.ours))).join('. ')}">${rows.map((r, i) => { const a = Math.min(x(0), x(r.ours)), w = Math.max(2, Math.abs(x(r.ours) - x(0))), y = i * h; return `<text x="0" y="${y + 14}">${r.n}</text><rect x="${a}" y="${y + 3}" width="${w}" height="14" rx="4" fill="var(${i ? r.at ? '--mid' : '--ink' : '--accent'})"/><text x="${r.ours < 0 ? a - 6 : a + w + 6}" y="${y + 14}" text-anchor="${r.ours < 0 ? 'end' : 'start'}">${cash(rough(r.ours))}</text>` }).join('')}<line x1="${x(0)}" x2="${x(0)}" y1="0" y2="${rows.length * h}" stroke="var(--soft)"/></svg>`) }

  const held = tests.filter(t => t.mark == 'Holds').length;
  return { tests, pressed: hit.map(({ n, key, by, ours, low }) => ({ n, key, by, ours, low })), held: `${held} of ${tests.length}`, stay12: num(100 * avg(12)), gone1: num(100 * (1 - avg(1))), cashLow: cash(rough(base.low)), cashStart: cash(W0), couldBuy: num(rough(all12)), yearLeft: num(news - end.c), yearStay: num(end.c),
    worst: hit[0].n, worstOurs: cash(rough(hit[0].ours)), bestGroup: best[0].n, worstGroup: best.at(-1).n, threeLow: cash(rough(three.low)) };
}
