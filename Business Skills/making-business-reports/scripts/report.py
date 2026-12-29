#!/usr/bin/env python3
"""Makes a business report: pages in HTML, one file of numbers, and a PDF from Chrome.

new    DIR KIND              a new report from the templates. KIND: plan partner market prices money status one stress
pages                        every page there is, and the pages of each kind
add    DIR PAGE [AFTER]      puts one more page in, after the page AFTER, or at its usual place
drop   DIR PAGE              takes a page out
check  DIR                   pages: unfinished, empty, broken, too full. Research: sources, both sides. Numbers: counted a second time
sources DIR                  opens every address in research.js and looks for the words that it should say. Reads public pages, sends nothing of yours
build  DIR                   checks, then writes DIR/Name-Title-Date.pdf and counts its pages
look   DIR [N...|calc]       a picture of each page, or of pages N, or of the calculator, to look at. Prints the paths
scan   DIR WORD...           is any of these words in the text? Run it before a report leaves the house

Every command prints OK (exit 0) or NOT PROVEN (exit 1). It never overwrites a report. Only `sources` uses the internet.
Chrome or Edge is found by itself; the variable CHROME names another one.
"""
import base64, datetime, html, json, os, re, shutil, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
import recount
import urllib.error

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
HERE = Path(__file__).resolve().parent.parent / "templates"
PAGES = ["cover", "summary", "verdict", "progress", "offer", "market", "audience", "buyers", "rivals", "prices", "year", "viability", "staying", "pressure", "marketing", "partner", "swot", "steps", "proof", "risks", "decisions"]
STRESS = {"verdict", "market", "viability", "staying", "pressure"}  # these need the groups and pressures of stress-numbers.js
KINDS = {"plan": ["cover", "summary", "offer", "buyers", "rivals", "prices", "year", "marketing", "partner", "steps", "risks", "decisions"], "partner": ["cover", "summary", "offer", "buyers", "prices", "year", "marketing", "partner", "steps", "decisions"], "market": ["cover", "summary", "buyers", "rivals", "risks", "decisions"],
         "prices": ["cover", "summary", "rivals", "prices", "year", "decisions"], "money": ["cover", "summary", "prices", "year", "risks", "decisions"], "status": ["cover", "progress", "year", "steps", "risks", "decisions"], "one": ["summary"],
         "stress": ["cover", "verdict", "market", "audience", "rivals", "prices", "year", "viability", "staying", "pressure", "swot", "proof", "decisions"]}
MARKET = {"buyers", "rivals", "market", "audience", "staying"}  # pages that say something about other people: they need research
TITLES = {"plan": "Business Plan", "partner": "Partnership Proposal", "market": "Market Analysis", "prices": "Pricing Review", "money": "Financial Overview", "status": "Status Report", "one": "Executive Summary", "stress": "Business Viability Assessment"}
CALC = {"plan", "partner", "prices", "money", "status", "stress"}


def stop(what): sys.exit("NOT PROVEN " + what)
def ok(yes, what): print(("OK " if yes else "NOT PROVEN ") + what); return bool(yes)
def part(name): return (HERE / "pages" / f"{name}.html").read_text("utf-8").strip() + "\n"


def report(folder):
    f = Path(folder).resolve() / "report.html"
    return f if f.is_file() else stop(f"there is a report in {folder}. Make one: new {folder} KIND")


def chrome(*args, seconds=60):
    """Runs a hidden Chrome with a profile of its own: never the owner's."""
    exe = next((c for c in [os.environ.get("CHROME"), *(shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge")), *(str(Path(os.environ.get(v, "")) / p) for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA") for p in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")),
                            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"] if c and Path(c).is_file()), None) or stop("Chrome or Edge is installed. Name it in the variable CHROME")
    profile = tempfile.mkdtemp(prefix="report-chrome-")
    try: return subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}", "--virtual-time-budget=5000", "--enable-logging=stderr", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=seconds)
    except subprocess.TimeoutExpired: stop(f"Chrome finished within {seconds} seconds. Run it once more")
    finally: shutil.rmtree(profile, ignore_errors=True)


def measure(f):
    r = chrome("--dump-dom", f.as_uri() + "#check"); m = re.search(r"CHECKED([A-Za-z0-9+/=]+)END", r.stdout)
    if m: return json.loads(base64.b64decode(m[1]))
    said = re.findall(r'CONSOLE[^"]*"(.*?)", source: \S*?([\w.-]+) \((\d+)\)', r.stderr); stop("the numbers and scripts run. Chrome says: " + ("; ".join(f"{a} ({b}, line {c})" for a, b, c in said) or "nothing"))


def stress(d, text):
    """Gives a report the groups and pressures, if one of its pages needs them."""
    n = d / "numbers.js"
    if not any(find(text, p) for p in STRESS) or 'src="stress.js"' in text: return text
    shutil.copy(HERE / "stress.js", d / "stress.js")
    if "const GROUPS" not in (old := n.read_text("utf-8")): n.write_text(old.rstrip() + "\n\n" + (HERE / "stress-numbers.js").read_text("utf-8"), "utf-8", newline="\n")
    return text.replace('<script src="report.js">', '<script src="stress.js"></script><script src="report.js">')


def new(folder, kind):
    if kind not in KINDS: stop(f"{kind} is a kind of report: " + " ".join(KINDS))
    d = Path(folder).resolve()
    if d.exists() and any(d.iterdir()): stop(f"{d} is empty. Choose a new folder")
    d.mkdir(parents=True, exist_ok=True); shutil.copytree(HERE / "assets", d / "assets")
    for n in ("numbers.js", "research.js", "report.js", "report.css"): shutil.copy(HERE / n, d / n)
    n = d / "numbers.js"; n.write_text(n.read_text("utf-8").replace("title: 'Business Plan'", f"title: '{TITLES[kind]}'"), "utf-8", newline="\n")
    body = "\n".join(part(p) for p in KINDS[kind]) + ("\n" + part("calculator") if kind in CALC else "")
    (d / "report.html").write_text(stress(d, f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Report</title><link rel="stylesheet" href="report.css"></head><body>\n\n{body}\n<script src="numbers.js"></script><script src="research.js"></script><script src="report.js"></script></body></html>\n'), "utf-8", newline="\n")
    return ok(True, f"{kind}: {', '.join(KINDS[kind])}. In {d}. Start with numbers.js")


def pages():
    print("pages: " + " ".join(PAGES)); [print(f"{k}: {' '.join(v)}") for k, v in KINDS.items()]; return ok(True, f"{len(PAGES)} pages")


def find(text, name): return re.search(rf'<section class="page[^"]*" id="{re.escape(name)}">.*?</section>\n*', text, re.S)


def add(folder, name, after=None):
    f = report(folder); t = f.read_text("utf-8")
    if name not in PAGES: stop(f"{name} is a page: " + " ".join(PAGES))
    if find(t, name): stop(f"the page {name} isn't there yet")
    at = find(t, after) if after else next((m for p in PAGES[PAGES.index(name) + 1:] if (m := find(t, p))), None)
    if after and not at: stop(f"the page {after} is in the report")
    i = at.end() if after else at.start() if at else min(x for x in (t.find('<section class="calc"'), t.find("<script")) if x > 0)
    f.write_text(stress(f.parent, t[:i] + part(name) + "\n" + t[i:]), "utf-8", newline="\n"); return ok(find(f.read_text("utf-8"), name), f"page {name} added")


def drop(folder, name):
    f = report(folder); t = f.read_text("utf-8"); m = find(t, name) or stop(f"the page {name} is in the report")
    todo = m[0].count("[["); old = part(name).count("[[")
    if todo < old and "--written" not in sys.argv: stop(f"the page {name} is still empty: somebody wrote on it. To drop it all the same: --written")
    f.write_text(t[:m.start()] + t[m.end():], "utf-8", newline="\n"); return ok(not find(f.read_text("utf-8"), name), f"page {name} dropped")


def check(folder):
    f = report(folder); r = measure(f); good = True
    for p in r["pages"]:
        wrong = [w for w in (p["todo"] and f"{p['todo']} places [[..]] to fill", p["bad"] and "no value for " + ", ".join(p["bad"]), p["images"] and "missing picture " + ", ".join(p["images"]), p["far"] and "loads from the internet: " + ", ".join(p["far"]),
                             p.get("wide") and f"too wide at “{p['wide']}”", p.get("cut") and f"a name in a chart is cut off: “{p['cut']}”. Use a shorter one", p["free"] is not None and p["free"] < 0 and f"too full by {-p['free']} px") if w]
        room = "" if p["free"] is None else f", {p['free']} px free" + (" (nearly full)" if 0 <= p["free"] < 12 else " (a third is empty)" if p["free"] > 320 else "")
        good &= ok(not wrong, f"page {p['n']} {p['id']}{room}" + (": " + "; ".join(wrong) if wrong else ""))
    if not r["pages"]: good = ok(False, "there are pages")
    if r["sample"]: good = ok(False, "the numbers are yours: numbers.js still has `sample: true`")
    if not r["offers"] or abs(r["mix"] - 1) > .001: good = ok(False, f"`mix` has one part for each offer and adds up to 1 (it is {r['mix']:.3f})")
    if r["middle"] != 1: good = ok(False, "exactly one case has `middle: true`")
    typed = [f"page {p['n']}: {', '.join(p['typed'])}" for p in r["pages"] if p["typed"]]
    if typed: good = ok(False, "every amount has a source. Put data-s=\"id\" on it or its row, or move it to numbers.js. Without: " + "; ".join(typed))
    good &= formal(r) & research(f, r) & compared(r) & numbers(r)
    weak = [f"{t['n']} ({t['mark']})" for t in r.get("tests") or [] if t["mark"] != "Holds"]
    if weak: print("LOOK tests that don't hold. The verdict has to name them: " + "; ".join(weak))
    return good


def formal(r):
    """Title and dates as in any business paper."""
    bad = []; small = [w for w in re.findall(r"[^\W\d_]+", r["title"]) if len(w) > 3 and w[0].islower()]
    if not r["title"].strip() or small: bad.append("`title` has capitals, such as Business Plan" + (f" (not: {', '.join(small)})" if small else ""))
    try: datetime.date.fromisoformat(r["date"])
    except ValueError: bad.append(f"`date` is a real day as 2027-01-31 (it is {r['date']})")
    raw = re.findall(r"(?<![\w/.-])(?:\d{4}-\d\d-\d\d|\d{1,2}/\d{1,2}/\d{2,4})(?![\w/-])", r["text"])
    if raw: bad.append("dates on the pages are written out, such as January 31, 2027. Not: " + ", ".join(dict.fromkeys(raw)))
    return ok(not bad, "title and dates" + (": " + "; ".join(bad) if bad else ""))


def key(s): return f"{s.get('where')}|{s.get('says')}"


def research(f, r):
    """Is there a source for what is called a fact, and did somebody look at the other side?"""
    R, S, good, today = r["research"], r["sources"], True, datetime.date.today(); ids = {s.get("id"): s for s in S}; bad = []
    for s in S:
        w = [k for k in ("id", "what", "says", "read", "side") if not s.get(k)]
        try: age = (today - datetime.date.fromisoformat(s.get("read") or "")).days
        except ValueError: age = None
        if age is None: w.append("read as 2027-01-31")
        elif age < 0: w.append("a date that has been")
        if not re.match(r"https?://", s.get("where") or "") and not s.get("file"): w.append("where or file")
        if re.search(r"//([\w-]+\.)?example\.", s.get("where") or ""): w.append("a real address")
        if s.get("side") not in ("for", "against", "open"): w.append("side: for, against or open")
        if w: bad.append(f"{s.get('id') or s.get('what') or '?'} needs {', '.join(w)}")
        elif age > 90: print(f"LOOK {s['id']} was read {age} days ago. Read it again")
    if len(ids) != len(S): bad.append("two have the same id")
    if bad: good = ok(False, "sources are complete: " + "; ".join(bad))
    web = [s for s in S if re.match(r"https?://", s.get("where") or "")]; note = f.with_name("sources.json"); seen = json.loads(note.read_text("utf-8")) if note.is_file() else {}
    new = [s["id"] for s in web if seen.get(s["id"], {}).get("key") != key(s)]; lost = [s["id"] for s in web if s["id"] not in new and not seen[s["id"]]["found"] and not s.get("byHand")]
    if web and new: good = ok(False, "each address was opened and holds the words. Run `sources` for: " + ", ".join(new))
    if lost: good = ok(False, "each address holds the words. Correct them, or say in `byHand` how you read it: " + ", ".join(lost))
    if hand := [f"{s['id']} ({s['byHand']})" for s in web if s.get("byHand")]: print("LOOK read by hand, the tool couldn't: " + ", ".join(hand))
    figures = lambda t: {x.replace(",", "").rstrip(".") for x in re.findall(r"\d[\d.,]*", t)}
    other = [f"{a.strip()} ({', '.join(q['ids'])})" for q in r["beside"] for a in q["amounts"] if not figures(a) <= set().union(*[figures(ids[i].get("says") or "") for i in q["ids"] if i in ids])]
    if other: print("LOOK amounts that their source doesn't say word for word. Check the unit, the currency and the sum: " + "; ".join(dict.fromkeys(other)))
    claims = {f"SURE.{k}": v for k, v in r["model"]["sure"].items()} | {f"group {g['n']}": g.get("sure", "") for g in r["model"]["groups"] or []}; bad = []
    for k, v in claims.items():
        cited = [i for m in re.findall(r"\[([^\]]+)\]", v) for i in re.split(r"[ ,]+", m)]; word = v.lower()
        if not re.search(r"\b(known|fair|cautious|guess)\b", word): bad.append(f"{k} says Known, Fair, Cautious or Guess")
        elif [i for i in cited if i not in ids]: bad.append(f"{k} names a source that isn't there")
        elif re.search(r"\b(known|fair)\b", word) and not cited: bad.append(f"{k} is called a fact and has no source [id]")
        elif re.search(r"\bknown\b", word) and not any(ids[i].get("first") for i in cited): bad.append(f"{k} is Known, but its source isn't first-hand: call it Fair")
    if bad: good = ok(False, "every number says how sure it is: " + "; ".join(bad))
    if not MARKET & {p["id"] for p in r["pages"]}: return ok(good, "research: sources fit the numbers") if good else good
    q, web = R["searches"], [s for s in S if s.get("where")]; against = [s for s in q if s.get("side") == "against"]
    if R["skipped"]: print("LOOK nothing was researched. The report says so: " + R["skipped"]); return good
    bad = [w for w in (not R["questions"] and "the questions, written before the search", [x for x in R["questions"] if not x.get("against")] and "for each question the finding that would speak against the idea", len(q) < 6 and f"6 searches or more (there are {len(q)})",
                       len(against) * 3 < len(q) and f"a third of the searches against the idea ({len(against)} of {len(q)})", len({re.sub(r'^www\.', '', s['where'].split('/')[2]) for s in web if s['where'].count('/') > 1}) < 3 and "sources from 3 places or more") if w]
    if bad: good = ok(False, "the research looks at both sides. Missing: " + "; ".join(bad) + ". If it can't be done, say why in `skipped`")
    if web and not [s for s in S if s.get("side") == "against"]: print("LOOK no source speaks against the idea. Say in the report where you looked for one")
    two = R["second"]
    if not (two.get("by") and two.get("checked")):
        if r["state"].lower().startswith("draft"): print("LOOK nobody has checked the claims a second time. A draft may go out like this: it says so")
    elif not two.get("fresh"):
        if r["state"].lower().startswith("draft"): print("LOOK only its writer has checked the claims. The report says so")
        else: good = ok(False, "a final report was checked by somebody who didn't write it: `fresh` in research.js")
    if not (two.get("by") and two.get("checked")) and not r["state"].lower().startswith("draft"):
        good = ok(False, "a report that isn't a draft was checked a second time: fill `second` in research.js")
    return ok(good, f"research: {len(q)} searches, {len(against)} against, {len(S)} sources") if good else good


def compared(r):
    """Does every comparison name what it rests on? A strength needs both sides: our own proof, and the page of the one we beat."""
    S = {s.get("id"): s for s in r["sources"]}; bad = []
    for c in r["compared"]:
        have = [S[i] for i in c["ids"] if i in S]; web = any(s.get("where") for s in have); own = any(s.get("file") for s in have)
        need = "a source" if not have else "our own proof (a source with `file`)" if c["kind"] == "Strength" and not own else "the page of the rival that it beats" if c["kind"] == "Strength" and not web else "a source from outside" if c["kind"] in ("Opportunity", "Threat") and not web else ""
        if need: bad.append(f"{c['kind']} “{c['text']}” needs {need}") if "[[" not in c["text"] else None
    if not r["compared"]: return True
    if bad and r["research"]["skipped"]: print("LOOK comparisons without a source, because nothing was researched: " + "; ".join(bad)); return True
    return ok(not bad, f"comparisons: {len(r['compared'])} points name their sources" + (". Put data-s on the line: " + "; ".join(bad) if bad else ""))


def numbers(r):
    """Counts everything again with recount.py, and says which guesses carry the result."""
    d, g = {**r["model"], "calc": r["calc"]}, r["model"]["guess"]; good = True
    out = [k for k in ("leave", "lost", "tries", "pays") if not 0 <= g[k] <= 1] + [f"{q['n']}: {k}" for q in d["groups"] or [] for k in ("reach", "tries", "buys", "first", "leave") if k in q and not 0 <= q[k] <= 1]
    if out: return ok(False, "shares are written as .06 for 6%: " + ", ".join(out))
    if r["middle"] != 1 or not r["offers"]: return False
    pairs = recount.compare(d); wrong = [f"{n}: the report says {a:,.0f}, the second count {b:,.0f}" for n, a, b in pairs if a is None or abs(a - b) > max(.5, abs(b) * .001)]
    good = ok(not wrong, f"numbers: {len(pairs)} results counted a second time" + (": " + "; ".join(wrong) if wrong else ""))
    free = [o["n"] for o in d["offers"] if not o["costs"]]
    if free: print("LOOK an offer without any cost: " + ", ".join(free))
    weak = recount.hangs(d)
    if weak: print("LOOK the profit of the middle case is gone if one of these guesses is wrong. Say so in the report: " + "; ".join(weak))
    if weak is None: print("LOOK the middle case makes no profit in the first year. The first page has to say so")
    hope = [n for n, yes in (("fewer than 2% leave in a month", 0 < g["leave"] < .02 and not d["groups"]), ("more than 1 in 5 who hear of it try it", g["tries"] > .2), ("more than half of those who try it buy", g["pays"] > .5), ("no refunds and failures", not g["lost"]), ("winning a customer is free", not g.get("winning"))) if yes]
    hope += [f"{q['n']}: fewer than 2% leave in a month" for q in d["groups"] or [] if q["leave"] < .02]
    if hope: print("LOOK hopeful guesses. Give a source, or be more careful: " + "; ".join(hope))
    return good


def sources(folder):
    S = measure(report(folder))["sources"]; web = [s for s in S if re.match(r"https?://", s.get("where") or "")]
    flat = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", t)))).replace("\u2019", "'").lower().strip()
    def one(s):
        want = flat(s.get("says") or ""); why = ""
        try:
            with urllib.request.urlopen(urllib.request.Request(s["where"], headers={"User-Agent": "Mozilla/5.0 (compatible; source-check)"}), timeout=20) as a:
                kind = a.headers.get_content_type(); text = flat(a.read(5_000_000).decode(a.headers.get_content_charset() or "utf-8", "replace")) if "html" in kind or "text" in kind or "json" in kind else None
            if text is None: return s, None, f"it is a {kind}: read it yourself"
        except urllib.error.HTTPError as e: return s, None if e.code in (401, 403, 429) or e.code >= 500 else False, f"it answers {e.code}" + (": it refuses programs, or is down. Look yourself, don't work around it" if e.code in (401, 403, 429) or e.code >= 500 else "")
        except Exception as e: return s, False, f"it can't be opened ({type(e).__name__})"
        if want in text: return s, True, ""
        try: text = flat(chrome("--dump-dom", s["where"], seconds=45).stdout)  # some pages write their text by script
        except SystemExit: text = ""
        return s, want in text, "the words aren't there"
    with ThreadPoolExecutor(4) as pool: found = list(pool.map(one, web))
    for s, yes, why in found:
        if yes is None: print(f"LOOK {s['id']}: {why}. {s['where']}")
        else: ok(yes, f"{s['id']}: “{s['says']}”" + ("" if yes else f": {why}. {s['where']}"))
    report(folder).with_name("sources.json").write_text(json.dumps({s["id"]: {"key": key(s), "found": yes is True, "on": str(datetime.date.today())} for s, yes, _ in found}, indent=1), "utf-8")
    own = [s for s in S if s.get("file")]
    if own: print("LOOK own papers, to read yourself: " + ", ".join(f"{s['id']} ({s['file']})" for s in own))
    return ok(bool(web or own) and all(y is not False for _, y, _ in found), f"{sum(y is True for _, y, _ in found)} of {len(web)} addresses hold the words")


def build(folder):
    f = report(folder)
    if not check(folder): stop("the report is ready for a PDF. The lines above say what is missing")
    r = measure(f); n = len(r["pages"]); pdf = f.with_name(r["file"] + ".pdf"); tmp = Path(tempfile.mkdtemp(prefix="report-pdf-")) / "report.pdf"
    try:
        chrome("--no-pdf-header-footer", f"--print-to-pdf={tmp}", f.as_uri())
        got = len(re.findall(rb"/Type\s*/Page\b(?!s)", tmp.read_bytes())) if tmp.is_file() else 0
        if got != n: stop(f"the PDF has {n} pages (it has {got})")
        try: shutil.copy(tmp, pdf)
        except PermissionError: stop(f"{pdf} can be written. Close it in the program that shows it")
    finally: shutil.rmtree(tmp.parent, ignore_errors=True)
    return ok(True, f"{pdf}: {n} pages, {pdf.stat().st_size // 1024} KB. Now look at them: look {folder}")


def look(folder, *which):
    f = report(folder); r = measure(f); n = len(r["pages"]); out = Path(tempfile.mkdtemp(prefix="report-look-"))
    a4 = re.search(r"paper:\s*['\"]a4", f.with_name("numbers.js").read_text("utf-8")); size = "794,1123" if a4 else "816,1056"
    want = [int(w) if w.isdigit() else w for w in which if w == "calc" or w.isdigit() and 1 <= int(w) <= n] if which else list(range(1, n + 1))
    if not want: stop(f"there is a page {' '.join(which)}: the report has {n}")
    def one(i): p = out / (f"page-{i:02}.png" if i != "calc" else "calculator.png"); chrome(f"--screenshot={p}", f"--window-size={size}", "--hide-scrollbars", f"{f.as_uri()}#only={i}"); return p
    with ThreadPoolExecutor(3) as pool: files = list(pool.map(one, want))
    for p in files: print(p if p.is_file() else f"missing: {p.name}")
    return ok(all(p.is_file() for p in files), f"{len(files)} pictures. Read each one, then delete {out}")


def scan(folder, *words):
    f = report(folder); text = measure(f)["text"].lower(); hits = [w for w in words if w.lower() in text]
    if not words: stop("there are words to look for")
    return ok(not hits, "the text holds none of the words" + (". It holds: " + ", ".join(hits) if hits else ""))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--written"]; todo = {"new": new, "pages": pages, "add": add, "drop": drop, "check": check, "build": build, "sources": sources, "look": look, "scan": scan}
    if not args or args[0] not in todo: sys.exit(__doc__)
    try: sys.exit(0 if todo[args[0]](*args[1:]) else 1)
    except TypeError as e:
        if "positional argument" in str(e): sys.exit(__doc__)
        raise
