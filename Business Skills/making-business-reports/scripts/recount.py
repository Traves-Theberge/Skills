"""Counts a report again, in another way than report.js: it walks each group of customers through the months. report.py calls it on every check.

It shares no code with the report. If the two differ, one of them is wrong."""


def year(d, adds, leave=1, add=1, price=1, cost=1, fixed=1, winning=1, wait=0, guess=None):
    g = {**d["guess"], **(guess or {})}; p = d["partner"]; mix = g["mix"]
    pays = price * sum(o["price"] * x for o, x in zip(d["offers"], mix))
    keep = pays - pays * g["lost"] - cost * sum(sum(c["v"] for c in o["costs"]) * x for o, x in zip(d["offers"], mix))
    groups = [(q["people"] * q["reach"] * q["tries"] * q["buys"], q.get("first", q["leave"]), q["leave"]) for q in d["groups"]] if d["groups"] and "leave" not in (guess or {}) else [(1, g["leave"], g["leave"])]
    whole = sum(q[0] for q in groups); walkers = []; rows = []  # a walker: [how many, age in months, first, later]
    for m in range(1, 13):
        for w in walkers: w[0] *= 1 - min(1, (w[2] if w[1] == 0 else w[3]) * leave * (g["season"][m - 1] if g.get("season") else 1)); w[1] += 1
        new = adds[m - 1 if g.get("season") else m - 1 - wait] * add if m > wait else 0
        walkers += [[new * q[0] / whole, 0, q[1], q[2]] for q in groups]
        here = sum(w[0] for w in walkers); sales = here * pays; ours = here * keep - g["fixed"] * fixed - new * g.get("winning", 0) * winning; theirs = 0
        if p and p["chosen"] == "share": theirs = p["share"] * pays * sum(w[0] for w in walkers if w[1] < p["months"])
        if p and p["chosen"] == "left": theirs = max(0, ours) * p["left"]
        if p and p["chosen"] == "once": theirs = new * p["once"]
        rows.append((here, sales, theirs, ours - theirs))
    return rows


def low(d, rows):
    cash = least = d["start"]["cash"]
    for r in rows: cash += r[3]; least = min(least, cash)
    return least


KEY = {"add": "add", "leaveBy": "leave", "price": "price", "cost": "cost", "fixedBy": "fixed", "winningBy": "winning", "wait": "wait"}


def compare(d):
    """Pairs of (what, the report's number, ours)."""
    out = []; middle = next(c for c in d["cases"] if c["middle"])
    for c in d["cases"]:
        r = year(d, c["adds"])
        out += [(f"{c['n']}: customers in month 12", c["end"], r[-1][0]), (f"{c['n']}: sales in the year", c["sales"], sum(x[1] for x in r)), (f"{c['n']}: left in the year", c["ours"], sum(x[3] for x in r))]
    if d["calc"] is not None: out.append(("the calculator as it opens", d["calc"], sum(x[3] for x in year(d, middle["adds"]))))
    for p in d["pressed"] or []:
        r = year(d, middle["adds"], **{KEY[p["key"]]: p["by"]}); out += [(f"{p['n']}: left in the year", p["ours"], sum(x[3] for x in r)), (f"{p['n']}: lowest point of the money", p["low"], low(d, r))]
    return out


def hangs(d):
    """Guesses that turn the middle case from plus to minus when they are half as good. This is where a wish hides."""
    middle = next(c for c in d["cases"] if c["middle"])["adds"]; ours = lambda **k: sum(x[3] for x in year(d, middle, **k))
    if ours() <= 0: return None
    sure = d["sure"]; is_guess = lambda k: "guess" in str(sure.get(k, "guess")).lower(); bad = []
    if ours(add=.5) <= 0: bad.append("new customers")
    if ours(leave=2) <= 0 and (d["groups"] or is_guess("leave")): bad.append("how many leave")
    if ours(fixed=1.5) <= 0 and is_guess("fixed"): bad.append("fixed costs")
    if ours(cost=1.5) <= 0 and is_guess("costs"): bad.append("costs of a customer")
    if ours(winning=2) <= 0 and is_guess("winning"): bad.append("cost of winning a customer")
    m = d["guess"]["mix"]
    if len(m) > 1 and is_guess("mix"):
        cheap = min(range(len(m)), key=lambda i: d["offers"][i]["price"])
        if ours(guess={"mix": [1 if i == cheap else 0 for i in range(len(m))], **({} if d["groups"] else {})}) <= 0: bad.append("what they choose (all take the cheapest)")
    return bad
