/* Fills the pages with the numbers of numbers.js. A report rarely needs a change here. */
const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)], put = (s, h) => { const e = $(s); if (e) e.innerHTML = h };
const sum = (a, f) => a.reduce((s, x, i) => s + f(x, i), 0), num = n => Math.round(n).toLocaleString('en'), pct = n => +(n * 100).toFixed(1) + '%';
const cash = (n, d = 0) => (Math.round(n * 10 ** d) < 0 ? '−' : '') + REPORT.money + Math.abs(n).toLocaleString('en', { minimumFractionDigits: d, maximumFractionDigits: d });
/* Two digits are enough for a guess: 1,834 becomes 1,800. */
const rough = n => { if (Math.abs(n) < 10) return Math.round(n); const p = 10 ** (Math.floor(Math.log10(Math.abs(n))) - 1); return Math.round(n / p) * p };
/* A date is kept as 2027-01-01 and shown written out, so that nobody takes the day for the month. */
const day = d => /^\d{4}-\d\d-\d\d$/.test(d) ? new Date(d + 'T12:00:00').toLocaleDateString(REPORT.paper == 'a4' ? 'en-GB' : 'en-US', { year: 'numeric', month: 'long', day: 'numeric' }) : d;
const price = o => cash(o.price, o.price % 1 ? 2 : 0), costs = (o, use = 1) => sum(o.costs, c => c.v * (c.use ? use : 1)), left = (o, use) => o.price - costs(o, use);
const mean = (f, mix = GUESS.mix) => sum(OFFERS, (o, i) => f(o) * mix[i]);

/* Which part of the customers is still there after `age` months. With GROUPS (a stress test) each group leaves in its own way, most of them in the first month. */
const crowd = typeof GROUPS == 'undefined' ? null : (all => all.map(g => ({ ...g, part: buyers(g) / sum(all, buyers) })))(GROUPS);
function buyers(g) { return g.people * g.reach * g.tries * g.buys }
const stays = (age, g = {}, start = 1) => sum(g.leave == null && crowd || [{ part: 1, leave: g.leave ?? GUESS.leave }], p => p.part * remain(p, age, g.leaveBy, start));
/* The part of one group that is left `age` months after it began in month `start`. */
function remain(p, age, by = 1, start = 1) { let left = 1; for (let a = 1; a <= age; a++) left *= 1 - Math.min(1, (a == 1 ? p.first ?? p.leave : p.leave) * by * (GUESS.season ? GUESS.season[(start + a - 1) % 12] : 1)); return left }

/* Twelve months. `share` is the partner's part of payments, for `months` months of each customer. add, price, cost, fixedBy, winningBy and leaveBy make one thing better or worse; `wait` opens later. */
function year(add, change = {}) {
  const g = { ...GUESS, use: 1, add: 1, price: 1, cost: 1, fixedBy: 1, winningBy: 1, wait: 0, share: PARTNER && PARTNER.chosen == 'share' ? PARTNER.share : 0, months: PARTNER ? PARTNER.months : 0, ...change };
  const pays = mean(o => o.price, g.mix) * g.price, keeps = pays - mean(o => costs(o, g.use), g.mix) * g.cost - pays * g.lost, news = [];
  return Array.from({ length: 12 }, (_, i) => {
    const m = i + 1, n = m > g.wait ? add(GUESS.season ? m : m - g.wait) * g.add : 0; news.push(n);
    const here = news.map((x, k) => x * stays(i - k, { leave: change.leave, leaveBy: g.leaveBy }, k + 1)), c = sum(here, x => x), sales = c * pays, before = c * keeps - g.fixed * g.fixedBy - n * (g.winning || 0) * g.winningBy;
    let partner = sum(g.months ? here.slice(-g.months) : [], x => x) * pays * g.share;
    if (PARTNER && !('share' in change)) { if (PARTNER.chosen == 'left') partner = Math.max(0, before) * PARTNER.left; if (PARTNER.chosen == 'once') partner = n * PARTNER.once }
    return { m, add: n, c, sales, partner, ours: before - partner };
  });
}
const total = (y, k) => sum(y, r => r[k]), pays = mean(o => o.price), keeps = mean(o => left(o)) - pays * GUESS.lost;
const main = OFFERS.find(o => o.main) || OFFERS[0], runs = CASES.map(c => ({ ...c, y: year(c.add) })), mid = runs.find(c => c.middle) || runs[0], news = total(mid.y, 'add');
/* What is left of a customer in a month after the partner's part. */
const mine = keeps - (PARTNER && PARTNER.chosen == 'share' ? PARTNER.share * pays : 0);
const low = Math.min(...OFFERS.map(o => o.price)), high = Math.max(...OFFERS.map(o => o.price));
const X = {
  name: REPORT.name, title: REPORT.title, about: REPORT.about, date: day(REPORT.date), state: REPORT.state, secret: REPORT.secret,
  prices: cash(low) + (high > low ? '–' + num(high) : ''), main: main.n, mainPrice: price(main), mainLeft: cash(left(main), 2), average: cash(pays), keeps: cash(keeps),
  fixed: cash(GUESS.fixed), mine: cash(mine), even: mine > 0 ? num(Math.ceil(GUESS.fixed / mine)) : 'No number of', win: cash(rough(Math.max(0, mine * GUESS.back))),
  endCustomers: 'about ' + num(rough(mid.y[11].c)), endSales: cash(rough(mid.y[11].sales)), yearSales: cash(rough(total(mid.y, 'sales'))), yearOurs: cash(rough(total(mid.y, 'ours'))),
  yearNew: num(news), yearTries: num(rough(news / GUESS.pays)), monthVisits: num(rough(news / 12 / GUESS.pays / GUESS.tries)),
  share: PARTNER ? pct(PARTNER.share) : 'nothing', shareMonths: PARTNER ? PARTNER.months : 0,
};
document.title = REPORT.name + ' | ' + REPORT.title;

/* Page numbers. <span data-page="prices"></span> becomes the number of the page with that id. An element with data-if="prices" stays only if there is such a page. */
const pages = all('.page');
all('[data-if]').forEach(e => { if (!pages.some(p => p.id == e.dataset.if)) e.remove() });
pages.forEach((p, i) => { if (!p.matches('.cover')) p.insertAdjacentHTML('beforeend', `<div class="foot"><span>${REPORT.name} | ${REPORT.title} | ${REPORT.state}</span><span>Page ${i + 1} of ${pages.length}</span></div>`) });
all('[data-page]').forEach(e => e.textContent = pages.findIndex(p => p.id == e.dataset.page) + 1 || 'undefined');
if (REPORT.paper == 'a4') document.head.insertAdjacentHTML('beforeend', '<style>:root{--w:210mm;--h:297mm}@page{size:210mm 297mm}</style>');

/* Sources. [id] in a reason, or data-s="id other" on an element of a page, becomes the number of the source in the list. */
const seen = [], sup = ids => { const n = ids.map(id => { const s = SOURCES.find(s => s.id == id); if (!s) return 'undefined'; if (!seen.includes(s)) seen.push(s); return SOURCES.indexOf(s) + 1 }); return `<sup>${n.join(', ')}</sup>` };
const cite = t => String(t).replace(/\s*\[([\w-]+(?:[ ,]+[\w-]+)*)\]/g, (_, ids) => sup(ids.split(/[ ,]+/)));
all('[data-s]').forEach(e => (e.matches('tr') ? e.cells[0] : e).insertAdjacentHTML('beforeend', sup(e.dataset.s.split(/[ ,]+/))));

/* Tables */
const row = (a, ...b) => `<tr><td>${a}</td>${b.map(x => `<td class="n">${x}</td>`).join('')}</tr>`, head = (...h) => `<tr>${h.map((x, i) => `<th${i ? ' class="n"' : ''}>${x}</th>`).join('')}</tr>`;
const facts = [...new Set(OFFERS.flatMap(o => Object.keys(o.facts || {})))], kinds = [...new Set(OFFERS.flatMap(o => o.costs.map(c => c.n)))], each = f => OFFERS.map(f);
put('#offers', head('', ...each(o => o.n)) + row('<b>Price</b>', ...each(o => `<b>${price(o)}</b>`)) + facts.map(k => row(k, ...each(o => { const v = o.facts?.[k]; return typeof v == 'number' ? num(v) : v ?? '–' }))).join('')
  + `<tr><th colspan="${OFFERS.length + 1}">What one customer costs us</th></tr>` + kinds.map(k => row(k, ...each(o => cash(sum(o.costs.filter(c => c.n == k), c => c.v), 2)))).join('') + row('<b>Left for us</b>', ...each(o => `<b>${cash(left(o), 2)}</b>`)));
put('#cases', head('After a year', ...runs.map(c => c.n)) + row('New customers, first and last month', ...runs.map(c => num(c.add(1)) + ' and ' + num(c.add(12)))) + row('Customers', ...runs.map(c => num(c.y[11].c))) + row('Sales in month 12', ...runs.map(c => cash(rough(c.y[11].sales))))
  + row('Sales in the whole year', ...runs.map(c => cash(rough(total(c.y, 'sales'))))) + (PARTNER ? row("Partner's part in the whole year", ...runs.map(c => cash(rough(total(c.y, 'partner'))))) : '') + row('<b>Left for us in the whole year</b>', ...runs.map(c => `<b>${cash(rough(total(c.y, 'ours')))}</b>`)));
put('#assumed', '<tr><th>Assumption</th><th>Value</th><th>How sure</th></tr>' + [['What they choose', OFFERS.map((o, i) => pct(GUESS.mix[i]) + ' ' + o.n).join(', ') + `, so ${cash(pays)} on average`, 'mix'], ['Customers who leave each month', crowd ? crowd.map(g => `${g.n}: ${pct(g.first ?? g.leave)}, then ${pct(g.leave)}`).join('. ') : pct(GUESS.leave), 'leave'],
  ...(GUESS.winning ? [['Winning one customer', cash(GUESS.winning), 'winning']] : []),
  ['What a customer costs us', kinds.join(', '), 'costs'], ['Refunds and failed payments', pct(GUESS.lost) + ' of sales', 'lost'], ['Fixed costs', cash(GUESS.fixed) + ' a month', 'fixed']].map(([a, b, k]) => `<tr><td>${a}</td><td>${b}</td><td>${cite(SURE[k])}</td></tr>`).join(''));
if (PARTNER) {
  const p = PARTNER, s = p.at * pays, k = p.at * keeps - GUESS.fixed, a = n => cash(rough(n)) + ' a month';
  put('#deals', `<tr><th style="width:36%">Way</th><th class="n">You, at ${p.at} customers</th><th class="n">Left for us</th><th>Good and bad</th></tr>` + [
    [`<b>A. ${pct(p.share)} of each payment</b> from customers you bring, for ${p.months} months each`, a(s * p.share), a(k - s * p.share), 'Simple, easy to check'],
    [`<b>B. ${pct(p.left)} of what is left</b> after all costs`, a(Math.max(0, k * p.left)), a(k - Math.max(0, k * p.left)), 'Shares the risk. Costs have to be open, and early months bring little'],
    [`<b>C. ${cash(p.once)} once</b> for each customer who stays`, cash(p.at * p.once) + ' once', a(k), 'Money sooner, but no reason to care whether they stay'],
  ].map(([w, x, y, z]) => `<tr><td>${w}</td><td class="n">${x}</td><td class="n">${y}</td><td>${z}</td></tr>`).join(''));
}

/* Charts: one bar for where the price goes, and lines for the cases. What matters has the accent colour, the rest is grey. */
{ const W = 676, sorted = [...main.costs].sort((a, b) => b.v - a.v), few = sorted.length > 3 ? [...sorted.slice(0, 2), { n: 'Other', v: sum(sorted.slice(2), c => c.v) }] : sorted;
  const parts = [{ n: 'Left for us', v: Math.max(0, left(main)) }, ...few].map((p, i) => ({ ...p, c: ['--accent', '--mid', '--pale', '--soft'][i] })), size = sum(parts, p => p.v); let x = 0;
  put('#split', `<svg viewBox="0 0 ${W} 26" width="100%" style="display:block" role="img" aria-label="${parts.map(p => p.n + ' ' + cash(p.v, 2)).join(', ')}">${parts.map(p => { const w = p.v / size * W, s = `<rect x="${x}" width="${Math.max(1, w - 2)}" height="26" rx="4" fill="var(${p.c})"/>`; x += w; return s }).join('')}</svg><div class="names">${parts.map(p => `<div><i style="background:var(${p.c})"></i>${p.n} <span>${cash(p.v, 2)}</span></div>`).join('')}</div>`) }
function lines(el, sets, H = 176) {
  if (!el) return;
  const from = sets[0].y[0].m, W = 676, l = 40, r = 116, b = 24, t = 8, top = Math.max(5, ...sets.flatMap(s => s.y.map(q => q.c))), unit = 10 ** Math.floor(Math.log10(top / 4)), step = Math.max(1, [1, 2, 5, 10].map(q => q * unit).find(q => top / q <= 5)), max = Math.ceil(top / step) * step;
  const px = m => l + (m - from) / (12 - from) * (W - l - r), py = v => t + (1 - v / max) * (H - t - b); let s = '';
  for (let v = 0; v <= max; v += step) s += `<line x1="${l}" x2="${W - r}" y1="${py(v)}" y2="${py(v)}" stroke="var(--hair)"/><text class="q" x="${l - 7}" y="${py(v) + 4}" text-anchor="end">${num(v)}</text>`;
  for (const m of [from, 3, 6, 9, 12]) s += `<text class="q" x="${px(m)}" y="${H - 5}" text-anchor="middle">${m == 1 ? 'Month 1' : m || 'Start'}</text>`;
  /* Names at the ends of the lines keep 15 px apart. */
  const names = sets.map(q => ({ q, at: py(q.y.at(-1).c) })).sort((a, b) => b.at - a.at); names.forEach((n, i) => { if (i) n.at = Math.min(n.at, names[i - 1].at - 15) });
  names.forEach(({ q, at }) => { const e = q.y.at(-1); s += `<polyline fill="none" stroke="var(${q.color})" stroke-width="2" stroke-linejoin="round" points="${q.y.map(a => px(a.m) + ',' + py(a.c)).join(' ')}"/><circle cx="${px(12)}" cy="${py(e.c)}" r="4" fill="var(${q.color})" stroke="var(--paper)" stroke-width="2"/><text x="${px(12) + 10}" y="${at + 4}"><tspan font-weight="700">${num(e.c)}</tspan> ${q.n}</text>`
    + q.y.map(a => `<circle cx="${px(a.m)}" cy="${py(a.c)}" r="11" fill="transparent"><title>${q.n}, month ${a.m}: ${num(a.c)}${a.sales == null ? ' of 100 are still there' : ` customers, ${cash(a.sales)} of sales, ${cash(a.ours)} left`}</title></circle>`).join('') });
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="${sets.map(q => q.n + ': ' + num(q.y.at(-1).c) + ' after 12 months').join('. ')}">${s}</svg>`;
}
{ const greys = ['--mid', '--ink', '--soft', '--pale']; lines($('#lines'), runs.map(c => ({ ...c, color: c == mid ? '--accent' : greys.shift() }))) }
{ const n = news / 12, f = [['Hear of it', n / GUESS.pays / GUESS.tries, 'each month'], ['Try it or ask', n / GUESS.pays, pct(GUESS.tries) + ' of those'], ['Buy', n, pct(GUESS.pays) + ' of those']]; put('#funnel', `<div class="three">${f.map(([a, b, c]) => `<div class="tile"><b>${num(rough(b))}</b><span>${a}, ${c}</span></div>`).join('')}</div>`) }

/* The list of sources, and how the search was done. */
{ const s = RESEARCH.searches, n = s.filter(q => q.side == 'against').length, two = RESEARCH.second, one = new Set(SOURCES.map(q => q.read)).size == 1; // one day for all of them: said once, below the list
  put('#sources', SOURCES.map(q => `<li>${q.what}. ${q.where ? q.where.replace(/^https?:\/\/(www\.)?/, '') : 'Internal document'}${one ? '' : '. Accessed ' + day(q.read)}</li>`).join(''));
  put('#research', (one ? `All sources accessed ${day(SOURCES[0].read)}. ` : '') + (RESEARCH.skipped ? `<b>Not researched:</b> ${RESEARCH.skipped} ` : `${s.length} searches, ${n} of them for signs against the idea. `) + (two.by ? `Checked a second time by ${two.fresh ? 'somebody who did not write it' : 'the one who wrote it'} (${two.by}), ${day(two.date)}: ${two.checked} claims, ${two.wrong} corrected.` : 'Nobody has checked it a second time yet.')) }

/* A stress test adds its own tables and values: stress.js. */
if (typeof stress == 'function') Object.assign(X, stress());
Object.assign(X, Object.fromEntries(Object.entries(SAY).map(([k, f]) => [k, typeof f == 'function' ? f() : f])));
all('[data-x]').forEach(e => e.textContent = X[e.dataset.x]);

/* The calculator: only on the screen */
if ($('#inputs')) {
  /* It opens with the middle case: 100% is our guess. */
  const part = n => Math.round(n) + '%', sl = [['add', 'New customers, against our guess', 100, 0, 300, 5, part], ['leaveBy', 'How many leave, against our guess', 100, 0, 400, 5, part], ['price', 'Prices, against today', 100, 50, 150, 5, part],
    ...OFFERS.slice(1).map((o, i) => ['mix' + (i + 1), 'Take ' + o.n, GUESS.mix[i + 1] * 100, 0, 100, 'any', part]), ['use', 'Part of it that they use', 100, 10, 100, 10, part], ...(PARTNER && PARTNER.chosen == 'share' ? [['share', "Partner's part of payments", PARTNER.share * 100, 0, 50, 'any', part]] : []), ['fixed', 'Fixed costs a month', GUESS.fixed, 0, Math.max(100, GUESS.fixed * 5), 'any', n => cash(n)]];
  put('#inputs', sl.map(([k, n, v, a, b, s]) => `<label>${n}<input type="range" id="i-${k}" min="${a}" max="${b}" step="${s}" value="${v}"><output id="o-${k}"></output></label>`).join(''));
  const calc = () => {
    const v = {}; sl.forEach(([k, , , , , , show]) => { v[k] = +$('#i-' + k).value; $('#o-' + k).textContent = show(v[k]) });
    let rest = 1; const mix = OFFERS.slice(1).map((o, i) => { const p = Math.min(rest, v['mix' + (i + 1)] / 100); rest -= p; $('#o-mix' + (i + 1)).textContent = part(p * 100); return p });
    const y = year(mid.add, { add: v.add / 100, leaveBy: v.leaveBy / 100, price: v.price / 100, mix: [rest, ...mix], use: v.use / 100, fixed: v.fixed, ...('share' in v ? { share: v.share / 100 } : {}) });
    window.opened ??= total(y, 'ours');
    put('#out', [[num(y[11].c), 'customers after a year'], [cash(y[11].sales), 'sales in month 12'], ...(PARTNER ? [[cash(total(y, 'partner')), 'partner in the year']] : []), [cash(total(y, 'ours')), 'left for us in the year']].map(([a, b]) => `<div class="tile"><b>${a}</b><span>${b}</span></div>`).join(''));
    lines($('#calcline'), [{ n: 'customers', color: '--accent', y }]);
  };
  $('#inputs').addEventListener('input', calc); calc();
}

/* For report.py: #only=3 shows one page, #check measures all of them. */
{ const only = /^#only=(\d+|calc)$/.exec(location.hash); if (only) { all('.page,.calc').forEach(e => e.hidden = only[1] == 'calc' ? !e.matches('.calc') : e != pages[only[1] - 1]); document.body.classList.add('only') } }
if (location.hash == '#check') document.fonts.ready.then(() => {
  const box = e => e.getBoundingClientRect(), out = { sample: REPORT.sample, pages: [], mix: sum(GUESS.mix, x => x), offers: OFFERS.length == GUESS.mix.length, middle: CASES.filter(c => c.middle).length, tests: X.tests, research: RESEARCH, sources: SOURCES, state: REPORT.state, calc: window.opened ?? null,
    model: { offers: OFFERS, guess: GUESS, partner: PARTNER, sure: SURE, groups: crowd && GROUPS, start: crowd && START, pressed: X.pressed ?? null, cases: runs.map(c => ({ n: c.n, middle: c == mid, adds: c.y.map(r => r.add), end: c.y[11].c, sales: total(c.y, 'sales'), ours: total(c.y, 'ours') })) } };
  pages.forEach((p, i) => {
    const foot = p.querySelector('.foot'), inside = [...p.children].filter(e => e != foot), body = p.cloneNode(true); body.querySelectorAll('[data-x],[data-s],[data-page],.foot,table[id],[id=weights],[id=staylines],[id=split],[id=lines],[id=funnel]').forEach(e => e.remove());
    const edge = box(p).right - parseFloat(getComputedStyle(p).paddingRight) + 1;
    out.pages.push({ n: i + 1, id: p.id, free: foot && Math.round(box(foot).top - Math.max(...inside.map(e => box(e).bottom))), wide: foot ? [...p.querySelectorAll('*')].filter(e => box(e).right > edge && !e.closest('svg')).map(e => e.textContent.trim().slice(0, 40))[0] : undefined,
      todo: (p.textContent.match(/\[\[/g) || []).length, bad: [...p.querySelectorAll('[data-x],[data-page]')].filter(e => !e.textContent || /undefined|NaN|Infinity/.test(e.textContent)).map(e => e.dataset.x || e.dataset.page).concat([...p.querySelectorAll('sup')].some(e => /undefined/.test(e.textContent)) ? ['a source that research.js does not have'] : []).concat([...p.querySelectorAll('table,svg,.tile,.names')].some(e => !e.querySelector('[data-x],[data-page]') && /undefined|NaN|Infinity/.test(e.textContent)) ? ['a table or chart'] : []),
      cut: [...p.querySelectorAll('svg text')].filter(e => box(e).right > box(e.closest('svg')).right + 1 || box(e).left < box(e.closest('svg')).left - 1).map(e => e.textContent)[0],
      images: [...p.querySelectorAll('img')].filter(e => !e.naturalWidth).map(e => e.getAttribute('src')), far: [...p.querySelectorAll('[src]')].map(e => e.getAttribute('src')).filter(s => /^(https?:)?\/\//.test(s)),
      typed: [...new Set(body.textContent.match(/(?:[A-Z]{0,3}[$€£]|CHF |USD |EUR )\s?\d[\d.,]*(?<![.,])/g) || [])] });
  });
  /* Every point that compares: each line of the SWOT, each rival, each "better" and "worse". */
  out.compared = [...['Strength', 'Weakness', 'Opportunity', 'Threat'].flatMap((kind, i) => [...(all('#swot .swot .box')[i]?.querySelectorAll('li') || [])].map(e => [kind, e])), ...all('#rivals tr:not(.us)').filter(e => e.querySelector('td')).map(e => ['Rival', e]), ...all('#rivals .box li').map(e => ['Comparison', e])]
    .map(([kind, e]) => { const c = e.cloneNode(true); c.querySelectorAll('sup').forEach(s => s.remove()); return { kind, text: (c.querySelector('td') || c).textContent.trim().slice(0, 50), ids: [e, ...e.querySelectorAll('[data-s]')].flatMap(x => (x.dataset.s || '').split(/[ ,]+/)).filter(Boolean) } });
  /* Amounts beside a source, to compare with the words of that source. */
  const amounts = /(?:[A-Z]{0,3}[$€£]|CHF |USD |EUR )\s?\d[\d.,]*(?<![.,])/g;
  out.beside = all('.page [data-s]').map(e => { const c = e.cloneNode(true); c.querySelectorAll('[data-x]').forEach(x => x.remove()); return { ids: e.dataset.s.split(/[ ,]+/), amounts: c.textContent.match(amounts) || [] } }).filter(q => q.amounts.length);
  out.title = REPORT.title; out.date = REPORT.date; out.file = [REPORT.name, REPORT.title, REPORT.date].join(' ').replace(/[^\p{L}\p{N}]+/gu, '-');
  out.text = document.title + '\n' + pages.map(p => p.innerText).join('\n');
  document.body.innerHTML = '<pre id="checked"></pre>'; $('#checked').textContent = 'CHECKED' + btoa(unescape(encodeURIComponent(JSON.stringify(out)))) + 'END';
});
