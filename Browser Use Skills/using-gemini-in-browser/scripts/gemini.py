#!/usr/bin/env python3
"""Operates gemini.google.com in the owner's own Chrome, in a background tab. It never uses the mouse, the keyboard or the screen.

tab      open PAGE | state [all] | goto PAGE | close
         PAGE: app image library documents style scheduled customize connectors skills agent usage personal instructions
               avatar tasks browser developer import links
menu     tree NAME              every entry of a dropdown, with all dropdowns inside it (chooses nothing)
         choose NAME ENTRY...   presses an entry; name each level: choose "Settings" Theme Dark
compose  new | temporary on|off | mode chat|task | tool NAME [off] | model NAME | thinking LEVEL
         attach FILE... | detach NAME | prompt FILE | clear | send [--acts]
result   wait [SECONDS] | text | report FILE | stop | download [ENTRY] [--to FILE]
mark     file IN OUT.jpg MARK...    draws on a copy of a file: "ring X,Y W,H [COLOR]" "line X,Y X,Y [COLOR]" "note X,Y WORDS [COLOR]"
                                Always possible. Then: compose attach OUT.jpg, compose prompt, compose send. A colour at the end of a note is the mark's colour
         compare BEFORE AFTER            where two pictures differ
         open | show FILE.png | undo | close     draw and write on the newest picture. Points are X,Y from 0,0 (top left) to 1,1
         ring X,Y W,H [COLOR] | line X,Y X,Y... [COLOR] | note X,Y WORDS [COLOR]
         COLOR: black red yellow green blue purple white
         send FILE               sends the picture, its marks and your text ONCE. Then: result wait, result download
         animate                 opens the picture as the start of a video
edit     open | objects | close          the picture editor, on the newest picture. Each line below applies ONE edit and waits for it
         object NAME delete | object NAME recolor RRGGBB | object NAME say FILE
         erase X,Y X,Y... [--size 12-64]      paints from point to point (0,0 is top left, 1,1 bottom right), then applies
         resize landscape|4:3|square|3:4|portrait | restyle STYLE | say FILE
         undo | redo | save                   save prints the path of the file
canvas   read | select WORDS | do Shorten|Elaborate|Formalize | ask FILE      a document in the canvas; select first
ui       press LABEL [--public] | switch LABEL on|off | fill LABEL FILE | upload LABEL FILE      for everything else on a page

LABEL is the start of the name that `tab state` shows. Every command prints OK (exit 0) or NOT PROVEN (exit 1).
`send` needs --acts where it makes a task or works in the owner's accounts: Task, Agent and Scheduled.
Several tabs at once: set GEMINI_TAB to a different word for each.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
SITE, SESSION, TMP = "https://gemini.google.com/", "b0b0", Path(tempfile.gettempdir())
MINE = TMP / f"gemini-tab-{re.sub(r'[^A-Za-z0-9-]', '', os.environ.get('GEMINI_TAB', 'main'))}.json"
PAGES = {"app": "app", "image": "image", "library": "library", "documents": "library/documents", "style": "library/styles/create", "scheduled": "scheduled", "customize": "customize",
         "connectors": "customize/connectors", "skills": "customize/skills", "agent": "agent", "usage": "usage", "personal": "personalization-settings", "instructions": "saved-info",
         "avatar": "avatar", "tasks": "gemini-spark", "browser": "browser-settings", "developer": "devmode", "import": "import", "links": "sharing", "business": "business", "labs": "labs", "notebooks": "notebooks/view"}
MODIFIERS = r" (?:focusable|focused|expandable|expanded|selectable|multiline|disableable|haspopup=\"\w+\"|orientation=\"\w+\"|keyshortcuts=\"[^\"]*\")"
page = None


def cdt(*args, seconds=40):
    exe = shutil.which("chrome-devtools") or sys.exit("NOT PROVEN chrome-devtools is installed: npm i -g chrome-devtools-mcp")
    r = subprocess.run([exe, *map(str, args), "--sessionId", SESSION, *([] if args[0] in ("start", "status") else ["--rpc-timeout", f"{seconds}s"])], capture_output=True, text=True, encoding="utf-8")
    out = r.stdout + r.stderr
    if "Could not connect to Chrome" in out: sys.exit("NOT PROVEN Chrome is connected. The owner turns on chrome://inspect/#remote-debugging and presses Allow")
    return out


def js(body, *values):
    """Runs our own script in our own tab. Values go in as JSON, never as code."""
    f = TMP / f"gemini-step-{os.getpid()}.js"; f.write_text(f"async () => {{ const V = {json.dumps(values)}; const nap = ms => new Promise(r => setTimeout(r, ms)); {body} }}", encoding="utf-8")
    try: m = re.search(r"```json\n(.*?)\n```", cdt("evaluate_script", "--pageId", page, "--waitForStableDom=false", "--sourcePath", f), re.S); return json.loads(m[1]) if m and m[1] != "undefined" else None
    finally: f.unlink(missing_ok=True)


def ok(yes, what): print(("OK " if yes else "NOT PROVEN ") + what); return bool(yes)
def snap(): return cdt("take_snapshot", page)
def address(t): return (re.search(r'RootWebArea[^\n]*? url="([^"]*)"', t) or ["", ""])[1]


def body(t):
    """The page without the sidebar. That comes first and holds the owner's chats, each with its own "More options" and Delete."""
    i = t.find('button "Settings & help"'); return t[t.find("\n", i):] if i > 0 else t


def find(t, name, roles=r"button|link|tab|switch|textbox|radio|checkbox|combobox|menuitem\w*|option", exact=False, last=False):
    """(uid, the rest of its line) of a control whose name starts with `name`: on the page if it is there, else in the sidebar's own buttons."""
    whole = rf'uid=(\S+) (?:{roles}) "{re.escape(name)}"([^\n]*)'; start = rf'uid=(\S+) (?:{roles}) "{re.escape(name)}([^\n]*)'
    for part in (body(t), t if not name.startswith("More options") else ""):
        for rx in (whole,) if exact else (whole, start):  # "Select" is not "Selected model"
            hits = re.findall(rx, part)
            if hits: return hits[-1 if last else 0]
    return None, ""


def has(t, name, roles="button"): return bool(find(t, name, roles)[0])
def entries(t): return re.findall(r'uid=(\S+) (menuitem\w*|option) "([^"]*)"([^\n]*)', t)


def until(test, seconds=10):
    end = time.time() + seconds
    while True:
        t = snap()
        if test(t): return t
        if time.time() > end: return ""
        time.sleep(.3)


def click(u):
    """Presses ONCE, from inside the page: a real click takes 5 s or more in a hidden tab, and can fail there. An unclear answer is never followed by a second press."""
    r = cdt("evaluate_script", "(el) => { el.scrollIntoView({block: 'nearest'}); setTimeout(() => el.click(), 0); return 'pressed' }", "--pageId", page, "--waitForStableDom=false", "--args", u)
    time.sleep(.15); return "" if "pressed" in r else (r.strip()[:200] or "no answer") + ". It may have been pressed all the same: look first"


def press(t, name, roles="button", exact=False, last=False):
    u, _ = find(t, name, roles, exact, last)
    if not u: u, _ = find(until(lambda t: find(t, name, roles, exact, last)[0], 6), name, roles, exact, last)
    if not u and has(snap(), "Open sidebar"):  # some buttons exist only while the sidebar is open
        click(find(snap(), "Open sidebar")[0]); u, _ = find(until(lambda t: find(t, name, roles, exact, last)[0], 4), name, roles, exact, last)
    if not u: return ok(False, f'there is a "{name}" here')
    wrong = click(u); return not wrong or ok(False, f'"{name}" was pressed: {wrong}')


# --- tab ----------------------------------------------------------------------------------------------------------

def tab_open(name="app"):
    global page
    if name not in PAGES: return ok(False, f"a page named {name}: {' '.join(PAGES)}")
    if "is running" not in cdt("status"): cdt("start", "--autoConnect", "--usageStatistics=false", "--performanceCrux=false")
    r = cdt("new_page", SITE + PAGES[name], "--background", seconds=90); m = re.search(r"^(\d+): .*\[selected\]", r, re.M)
    if not m: return ok(False, "a new tab: " + r.strip()[:300])
    page = m[1]; MINE.write_text(json.dumps({"page": page})); return arrived(name)


def arrived(name):
    t = until(lambda t: address(t).startswith(SITE + PAGES[name]) and re.search(r"uid=\S+ (heading|textbox|tab) ", t), 20)
    if not t and "accounts.google" in address(snap()): return ok(False, "signed in: the owner signs in by hand")
    return ok(t, f"own background tab, on {SITE + PAGES[name]}")


def tab_goto(name):
    if name not in PAGES: return ok(False, f"a page named {name}: {' '.join(PAGES)}")
    cdt("navigate_page", page, "--type", "url", "--url", SITE + PAGES[name]); return arrived(name)


PRIVATE = re.compile(r"More options for|Google Account|/notebook/|/app/[0-9a-f]{6}")


def tab_state(scope=""):
    t = snap(); print("page:", address(t))
    if scope != "all": t = body(t)
    for l in t.split("\n"):
        x = re.sub(MODIFIERS, "", re.sub(r"^\s*uid=\S+ ", "", l)).strip()
        if re.match(r"(button|link|tab|switch|textbox|radio|checkbox|combobox|slider|heading|menuitem\w*|option|dialog|StaticText|\") ?", x) and not PRIVATE.search(x): print("  " + x[:200])
    return True


def tab_close(): r = cdt("close_page", page); MINE.unlink(missing_ok=True); return ok("rror" not in r, "the tab is closed")


# --- menu ---------------------------------------------------------------------------------------------------------

def public(name, flag=""):
    """Share makes a public link in ONE press, without asking. The canvas's button did."""
    return name.startswith(("Share", "Create public")) and flag != "--public" and not ok(False, f"{name} can make a public link in one press. If that is what was asked for, add: --public")


def menu_open(name, last=False, flag=""):
    if public(name, flag): return ""
    t = snap()
    if entries(t): menu_shut(); t = snap()
    if name == "Open input menu" and has(t, "Upload & tools"): name = "Upload & tools"  # its name in a notebook
    if not press(t, name, "button|combobox", last=last): return ""
    t, before = until(entries, 5), -1
    while t and len(entries(t)) != before: before = len(entries(t)); time.sleep(.25); t = snap()  # some entries come late
    return t if entries(t) else ""  # a menu can shut itself: an empty one isn't proof


def menu_shut():
    for _ in range(4):
        if not entries(snap()): return True
        cdt("press_key", page, "Escape")
    return not entries(snap())


def into(name, known):
    """Points at an entry with an arrow, and waits for what is inside."""
    u = next((e[0] for e in entries(snap()) if e[2].startswith(name)), None)
    if u: cdt("hover", page, u)
    return until(lambda t: any((e[1], e[2]) not in known for e in entries(t)), 3) if u else ""


def menu_tree(name):
    t = menu_open(name)
    if not t: return ok(False, f"the menu {name} opened")
    shut = []

    def level(t, known, depth):
        now = known | {(e[1], e[2]) for e in entries(t)}
        for _, role, label, rest in [e for e in entries(t) if (e[1], e[2]) not in known]:
            print("  " * depth + label + (" (chosen)" if re.search(r" checked| selected", rest) else "") + (" (disabled)" if re.search(r" disabled(?!=)", rest) else "") + (" >" if "haspopup" in rest else ""))
            if "haspopup" in rest:
                inside = into(label, now)
                if inside: level(inside, now, depth + 1)
                else: shut.append(label)
    level(t, set(), 1); closed = menu_shut()
    return ok(closed, f"the whole menu {name}" + (f". These stayed shut: {', '.join(shut)}" if shut else ""))


def menu_choose(name, *path):
    share = "--public" if "--public" in path else ""; path = [x for x in path if x != "--public"]
    t = menu_open(name, flag=share)
    if not t: return ok(False, f"the menu {name} opened")
    known = set()
    for step in path[:-1]: known |= {(e[1], e[2]) for e in entries(t)}; t = into(step, known) or t
    if public(path[-1], share): menu_shut(); return False
    u = next((e[0] for e in entries(t) if e[2].startswith(path[-1])), None)
    if not u: menu_shut(); return ok(False, f"{path[-1]} is in {name}")
    click(u); time.sleep(.5); return ok(True, f"pressed {' > '.join((name, *path))}. Look with: tab state")


# --- compose ------------------------------------------------------------------------------------------------------

BOX = r'uid=(\S+) textbox "((?:Ask|Describe|What do you want|Enter a prompt|Message|Let.s write)[^"]*)"([^\n]*)'
SENT = MINE.with_name(MINE.name.replace("gemini-tab-", "gemini-prompt-")).with_suffix(".txt")  # one for each tab
flat = lambda s: re.sub(r"\s+", " ", s).strip()
letters = lambda s: re.sub(r"\W", "", s)


def box(t): return re.search(BOX, t)


EDITOR = "const b = [...document.querySelectorAll('[contenteditable=true][role=textbox]')].filter(e => !/^Canvas editor/.test(e.getAttribute('aria-label') || '')).pop();"  # a document in the canvas is a text box too


def held(t=None): return flat(js(EDITOR + " return b ? b.innerText : ''") or "")


def put(words):
    """Replaces the whole box. `fill` reports success, but loses long texts and leaves old ones: the editor must see the selection first."""
    return js(EDITOR + " if (!b) return false; b.focus(); await nap(100); document.execCommand('selectAll'); await nap(150); document.execCommand('insertText', false, V[0]); await nap(300); return true", words)


def compose_new():
    if not tab_goto("app"): return False
    return compose_clear()


def compose_clear():
    if held(): put(" ")
    return ok(not held(), "the box is empty")


def compose_temporary(want="on"):
    is_on = lambda t: has(t, "Turn off temporary chat"); t = snap()
    if is_on(t) != (want == "on") and not press(t, "Turn o"): return False
    return ok(until(lambda t: is_on(t) == (want == "on")), f"temporary chat is {want}")


def compose_mode(name):
    chosen = lambda t: " selected" in find(t, name.capitalize(), "tab", True)[1]
    return (chosen(snap()) or press(snap(), name.capitalize(), "tab", True)) and ok(until(chosen), f"mode {name}")


def compose_tool(name, want="on"):
    chip = "Deselect " + name; t = snap()
    if has(t, chip) == (want == "on"): return ok(True, f"{name} is {want}")
    if want == "off": return press(t, chip) and ok(until(lambda t: not has(t, chip)), f"{name} is off")
    if has(t, "Upload & tools") and name in ("Create images", "Create videos"): name = name[:-1]; chip = chip[:-1]  # a notebook says "Create image"
    path = ["More tools", name] if name.lower() in ("deep research", "personal intelligence") else [name]
    return menu_choose("Open input menu", *path) and ok(until(lambda t: has(t, chip)), f"{name} is on")


def compose_model(name):
    if find(snap(), "Selected model")[1].startswith(f": {name}"): return ok(True, f"model {name}")
    t = menu_open("Selected model"); u = next((e[0] for e in entries(t) if name in e[2] and "Locked" not in e[3]), None) if t else None
    if not u: menu_shut(); return ok(False, f"{name} can be chosen here (locked by the plan, or this page has no model menu)")
    click(u); return ok(until(lambda t: name in find(t, "Selected model")[1] or name == "Auto"), f"model {name}")


def compose_thinking(level): return menu_choose("Selected model", "Thinking level", level.capitalize())


def compose_attach(*files):
    copies = TMP / f"gemini-upload-{os.getpid()}"; copies.mkdir(exist_ok=True)  # the tool may only read the temp folder
    for f in files:
        if not Path(f).is_file(): return ok(False, f"{f} exists")
        p = shutil.copy(f, copies); t = menu_open("Open input menu"); u = next((e[0] for e in entries(t) if e[2].startswith("Upload files")), None)
        if not u: return ok(False, "Upload files is in the menu")
        r = cdt("upload_file", page, u, p); name = Path(f).name
        if "Failed to upload" in r:  # the menu shut itself in between: nothing was attached
            menu_shut(); t = menu_open("Open input menu"); u = next((e[0] for e in entries(t) if e[2].startswith("Upload files")), None) if t else None; r = cdt("upload_file", page, u, p) if u else r
        menu_shut()
        if not ok(until(lambda t: has(t, f"Remove {name}"), 40), f"{name} is attached" + ("" if "uccess" in r or "ploaded" in r else ": " + r.strip()[:200])): return False
    return True


def compose_detach(name): return press(snap(), f"Remove {name}") and ok(until(lambda t: not has(t, f"Remove {name}")), f"{name} is off")


def compose_prompt(path):
    words = flat(Path(path).read_text(encoding="utf-8"))
    if not put(words): return ok(False, "there is a prompt box here")
    SENT.write_text(words, encoding="utf-8")
    return ok(held() == words, f"the box holds exactly the text ({len(words)} characters)")


def compose_send(flag=""):
    t = snap(); where = address(t); m = box(t)
    acts = where.startswith((SITE + "agent", SITE + "scheduled")) or " selected" in find(t, "Task", "tab", True)[1]
    if acts and flag != "--acts": return ok(False, "sending here makes a task or works in the owner's accounts. If that is what was asked for: send --acts")
    if not m or not SENT.exists() or held() != SENT.read_text(encoding="utf-8"): return ok(False, "the box holds exactly the text of `compose prompt`. Run it again")
    remember()
    if not press(t, "Send message"): return False
    SENT.unlink(); return ok(until(lambda t: not held(), 15), "it was sent. Don't send again")


# --- result -------------------------------------------------------------------------------------------------------

BUSY = r'button "Stop (?:response|responding|generating)|button "Stop"'
DONE = r'button "(?:Good response|Bad response|Redo|Copy|Download|Share)'


def answers(t): return len(re.findall(r'button "Show more options"', t))


def remember():
    """How many answers there were before sending: an older answer has the same buttons, and must not pass for the new one."""
    MINE.write_text(json.dumps({"page": page, "answers": answers(snap())}))


def result_wait(seconds=50):
    before = json.loads(MINE.read_text()).get("answers", 0)
    t = until(lambda t: not re.search(BUSY, t) and re.search(DONE, t) and answers(t) > before, float(seconds))
    for _ in range(8 if t else 0):  # the buttons can come before the words
        time.sleep(1); now = snap(); same = words_of(now) == words_of(t); t = now
        if same: break
    if t and answers(t) <= before: return ok(False, "the answer is still on the page. The page changed: look with tab state, and don't send again before you have looked for the chat")
    if t and re.search(FAILED, " ".join(words_of(t))[-600:]): return ok(False, "Gemini gave an answer. It reports an error of its own: read it with result text, then the prompt may be sent once more")
    return ok(t, "the answer is finished" + ("" if t else ". Run wait again; don't send again"))


FAILED = r"encountering an error|hard time fulfilling|can.t generate the|unable to generate|no tool calls|omething went wrong|try again later"


def words_of(t):
    """The words between the newest prompt's own buttons and the box."""
    t = body(t); i = max(t.rfind('button "Edit prompt"'), t.rfind('button "Copy prompt"')); m = box(t[i:]) if i > 0 else None
    return re.findall(r'uid=\S+ (?:(?:StaticText|heading|link) )?"([^\n]*?)"(?: |$)', t[i:i + m.start()] if m else "", re.M)


def result_text(): words = words_of(snap()); print("\n".join(words)); return ok(words, "the newest answer")


def result_report(path):
    """Saves a finished Deep research report: its text, then the addresses of its sources."""
    t = snap(); u = [x for x, name in re.findall(r'uid=(\S+) button "(Open [^"]* in Canvas)"', body(t))]
    if not u and not has(t, "Contents"): return ok(False, "there is a finished report here")
    if not has(t, "Contents"): click(u[-1]); until(lambda t: has(t, "Contents"), 10); time.sleep(1)
    r = js("const p = [...document.querySelectorAll('aside')].find(e => e.querySelector('h1')); const w = p?.innerText || '', h = p?.querySelector('h1').innerText, i = w.indexOf(h, w.indexOf(h) + 1); return p ? [w.slice(Math.max(i, 0)), [...new Set([...p.querySelectorAll('a[href^=http]')].map(a => a.href))]] : null")
    if not r or len(r[0]) < 200: return ok(False, "the report can be read")
    Path(path).write_text(r[0].strip() + "\n\n# Addresses\n\n" + "\n".join("* " + x for x in r[1]) + "\n", encoding="utf-8")
    return ok(r[1], f"{path} holds the report ({len(r[0])} characters) and {len(r[1])} addresses")


def result_stop(): m = re.search(r"uid=(\S+) (?:" + BUSY + ")", snap()); return ok(m and not click(m[1]) and until(lambda t: not re.search(BUSY, t)), "it stopped")


def result_download(*args):
    """The newest answer's own menu has Download image, Download video or the like. A song's button opens a menu of its own: Audio only, or Video."""
    global KEEP; args = list(args)
    if "--to" in args:
        i = args.index("--to"); KEEP = args[i + 1] if len(args) > i + 1 else ""; del args[i:i + 2]
        if not KEEP or Path(KEEP).exists(): return ok(False, "--to names a new file")
    kind = args[0] if args else ""
    t = menu_open("Show more options", last=True); u = next((e[0] for e in entries(t) if e[2].startswith("Download")), None) if t else None
    if not u:
        menu_shut(); u, _ = find(snap(), "Download", "button", last=True)
        if not u and has(snap(), "Export"):  # a canvas
            u = next((e[0] for e in entries(menu_open("Export", last=True)) if e[2].startswith(kind or "Download")), None)  # code, or a document as .md
            return saved(u) if u else ok(False, "a download is in Export")
        if not u: return ok(False, "the newest answer has a download")
        if find(snap(), "Download music", "button")[0]:
            t = menu_open("Download music", last=True); u = next((e[0] for e in entries(t) if e[2].startswith(kind or "Audio")), None)
            if not u: menu_shut(); return ok(False, f"{kind or 'Audio'} is in Download music")
    return saved(u)


KEEP = ""


def saved(u):
    """Presses a download, and proves which new file is ours: the owner may be downloading at the same moment. The page tells the size of what it hands over."""
    folder = Path.home() / "Downloads"; before = {f.name for f in folder.iterdir()}
    js("if (!window.__sizes) { const make = URL.createObjectURL.bind(URL); window.__sizes = []; URL.createObjectURL = b => { if (b && b.size) window.__sizes.push(b.size); return make(b) } } window.__sizes.length = 0; return true")
    start = time.time(); click(u); seen = {}
    while time.time() < start + 60:
        time.sleep(.7); new = {f: f.stat().st_size for f in folder.iterdir() if f.name not in before and f.is_file() and f.suffix not in (".crdownload", ".tmp")}
        still = {f for f, size in new.items() if seen.get(f) == size and size}; seen = new
        if not still: continue
        sizes = js("return window.__sizes") or []; ours = [f for f in still if new[f] in sizes]
        if not ours and not sizes and len(new) == 1 and time.time() > start + 3: ours = list(still)  # nothing to compare with, but only one file came
        if ours:
            f = ours[0]; size = new[f]
            if KEEP: f = Path(shutil.copy(f, KEEP))
            return ok(True, f"{f} ({size // 1024} KB)")
    return ok(False, f"which new file in {folder} is ours: " + (", ".join(f.name for f in seen) or "none came"))


# --- mark ---------------------------------------------------------------------------------------------------------

marking = lambda t: has(t, "Sketch tool")
STROKE = """const c = [...document.querySelectorAll('[role=dialog] canvas, mat-dialog-container canvas')].map(c => c.getBoundingClientRect()).filter(r => r.width > 200)[0]; if (!c) return false;
  const at = p => [c.x + c.width * p[0], c.y + c.height * p[1]]; const el = document.elementFromPoint(...at(V[0][0])); el.setPointerCapture = () => {}; el.releasePointerCapture = () => {}; el.hasPointerCapture = () => true;
  const go = (k, [x, y]) => { const o = {bubbles: true, cancelable: true, composed: true, view: window, pointerId: 1, pointerType: 'mouse', isPrimary: true, button: 0, buttons: k === 'up' ? 0 : 1, clientX: x, clientY: y}; el.dispatchEvent(new PointerEvent('pointer' + k, o)); el.dispatchEvent(new MouseEvent('mouse' + k, o)) };
  go('down', at(V[0][0])); for (let i = 1; i < V[0].length; i++) for (let s = 1; s <= 8; s++) { await nap(12); const a = V[0][i - 1], b = V[0][i]; go('move', at([a[0] + (b[0] - a[0]) * s / 8, a[1] + (b[1] - a[1]) * s / 8])) }
  go('up', at(V[0][V[0].length - 1])); await nap(400); return true"""


def points(*texts):
    way = [[float(n) for n in t.split(",")] for t in texts]
    if not way or not all(len(p) == 2 and 0 <= min(p) and max(p) <= 1 for p in way): sys.exit("NOT PROVEN the points are X,Y between 0 and 1, such as 0.4,0.25")
    return way


def pen(tool, color):
    t = snap()
    if not marking(t): return ok(False, "the marking editor is open. Run: mark open")
    if color.capitalize() not in "Black Red Yellow Green Blue Purple White".split(): return ok(False, f"a colour named {color}")
    return press(t, tool) and press(snap(), f"Select {color.capitalize()} color")


def can_undo(t): u, rest = find(t, "Undo", "button", True); return u and " disabled" not in rest


def mark_open():
    t = snap()
    if marking(t): return ok(True, "the marking editor is open")
    if inside(t): edit_close(); t = snap()
    if not press(t, "Edit image", last=True): return False
    t = until(lambda t: marking(t) or (inside(t) and has(t, "Restyle")), 20)
    return ok(marking(t), "the marking editor is open" + ("" if marking(t) else ". Gemini opened the other editor: use `edit`"))


def mark_line(*args):
    color = args[-1] if "," not in args[-1] else "yellow"; way = points(*[a for a in args if "," in a])
    return pen("Sketch tool", color) and js(STROKE, way * 2 if len(way) == 1 else way) and ok(until(can_undo, 4), f"a {color} line is drawn")


def mark_ring(middle, size, color="yellow"):
    import math
    (x, y), (w, h) = points(middle, size); way = [[min(max(x + w / 2 * math.cos(k * math.pi / 12), 0), 1), min(max(y + h / 2 * math.sin(k * math.pi / 12), 0), 1)] for k in range(25)]
    return pen("Sketch tool", color) and js(STROKE, way) and ok(until(can_undo, 4), f"a {color} ring is drawn")


def mark_note(at, words, color="yellow"):
    if not pen("Text tool", color) or not js(STROKE, points(at) * 2): return False
    u, _ = find(until(lambda t: has(t, "Canvas text annotation", "textbox"), 5), "Canvas text annotation", "textbox")
    if not u: return ok(False, "a text field is on the picture")
    cdt("fill", page, u, words); good = until(lambda t: words in find(t, "Canvas text annotation", "textbox")[1], 4); press(snap(), "Sketch tool")  # leaving the tool sets the note
    return ok(good, f'the note "{words}" is on the picture')


def mark_show(path):
    """A picture of our own tab, to check the marks before they are sent."""
    f = TMP / f"gemini-show-{os.getpid()}.png"; cdt("take_screenshot", page, "--filePath", f)
    if f.exists(): shutil.move(f, path)
    return ok(Path(path).exists(), f"{path}. Look at it before mark send")


COLORS = {"black": "#000000", "red": "#ff5252", "yellow": "#ffc400", "green": "#00e676", "blue": "#00b8d4", "purple": "#e040fb", "white": "#ffffff"}


def mark_file(source, target, *marks):
    """Draws the marks on a copy. Gemini reads them like marks made in its own editor."""
    try: from PIL import Image, ImageDraw, ImageFont
    except ImportError: return ok(False, "Pillow is installed: python -m pip install pillow")
    if not marks or Path(source).resolve() == Path(target).resolve(): return ok(False, "there is a mark, and OUT is another file than IN")
    im = Image.open(source).convert("RGB"); draw = ImageDraw.Draw(im); w, h = im.size; thick = max(4, round(max(w, h) / 200))
    for m in marks:
        kind, *rest = m.split(); color = COLORS[rest.pop()] if rest and rest[-1] in COLORS else COLORS["yellow"]
        if kind == "note": (x, y), = points(rest[0]); draw.text((x * w, y * h), " ".join(rest[1:]), fill=color, font=ImageFont.load_default(size=thick * 6), stroke_width=max(1, thick // 4), stroke_fill="#000000")
        elif kind == "ring" and len(rest) == 2: (x, y), (a, b) = points(*rest); draw.ellipse([(x - a / 2) * w, (y - b / 2) * h, (x + a / 2) * w, (y + b / 2) * h], outline=color, width=thick)
        elif kind == "line" and len(rest) > 1: draw.line([(x * w, y * h) for x, y in points(*rest)], fill=color, width=thick, joint="curve")
        else: return ok(False, f"a mark can be read from: {m}")
    im.save(target, quality=95); return ok(True, f"{len(marks)} marks are on {target}. Look at it before you attach it")


def mark_compare(before, after):
    """Where two pictures differ, after scaling and blurring away what every new drawing changes a little."""
    try: from PIL import Image, ImageChops, ImageFilter
    except ImportError: return ok(False, "Pillow is installed: python -m pip install pillow")
    a, b = (Image.open(f).convert("RGB") for f in (before, after)); print(f"  sizes: {a.size[0]}x{a.size[1]}, {b.size[0]}x{b.size[1]}"); s = (512, max(1, round(512 * a.height / a.width)))
    d = ImageChops.difference(*(x.resize(s).filter(ImageFilter.GaussianBlur(2)) for x in (a, b))); r, g, c = d.split()
    big = ImageChops.lighter(ImageChops.lighter(r, g), c).point(lambda v: 255 if v > 45 else 0); where = big.getbbox()
    if not where: return ok(True, "no place differs clearly")
    x, y, x2, y2 = where; part = big.histogram()[255] / (s[0] * s[1])
    return ok(True, f"{part:.1%} differs clearly, all of it between {x / s[0]:.2f},{y / s[1]:.2f} and {x2 / s[0]:.2f},{y2 / s[1]:.2f}. Look at both pictures too")


def mark_undo(): return (marking(snap()) or ok(False, "the marking editor is open")) and press(snap(), "Undo", "button", True) and ok(True, "one mark back. Look with: mark show")
def mark_close(): return (not marking(snap()) or press(snap(), "Close")) and ok(until(lambda t: not marking(t)), "the marking editor is closed")
def mark_animate(): return press(snap(), "Animate image") and ok(True, "pressed Animate image. Look with: tab state")


def mark_send(path):
    words = flat(Path(path).read_text(encoding="utf-8"))
    if not marking(snap()) or not type_edit("Describe your edit", words): return ok(False, "the marking editor holds the text")
    remember(); return press(snap(), "Send edit prompt") and ok(until(lambda t: not marking(t), 15), "it was sent. Don't send again. Next: result wait")


# --- edit ---------------------------------------------------------------------------------------------------------

inside = lambda t: 'dialog "Lightbox' in t
picture = lambda: js("const i = [...document.querySelectorAll('[role=dialog] img, mat-dialog-container img')].sort((a, b) => b.naturalWidth - a.naturalWidth)[0]; return i ? i.src : ''") or ""


def edit_open():
    t = snap()
    if not inside(t) and not press(t, "Edit image", last=True): return False
    return ok(until(lambda t: inside(t) and has(t, "Restyle") and has(t, "Select"), 20), "the picture editor is open")


def edit_close():
    t = snap()
    return (not inside(t) or press(t, "Close")) and ok(until(lambda t: not inside(t)), "the picture editor is closed")


def panel(name, ready):
    """Opens one tool of the editor, from wherever it stands."""
    for _ in range(3):
        t = snap()
        if ready(t): return t
        back = next((b for b in ("Back to options", f"Cancel {name}", "Cancel Select", "Cancel Erase", "Cancel Resize", "Cancel Restyle") if has(t, b)), None)
        if back: press(t, back); time.sleep(.5); t = snap()
        if press(t, name, "button", True):
            t = until(ready, 25)
            if t: return t
    return ""


def applied(before, what, seconds=120):
    """An edit is done when the editor shows another picture and is quiet again."""
    end = time.time() + seconds
    while time.time() < end:
        now = picture()
        if now and now != before and not re.search(r'"(?:Editing|Erasing|Resizing|Loading|Analyzing|Generating)', snap()): return ok(True, f"{what}. Next: edit save, or edit undo")
        time.sleep(1)
    return ok(False, f"{what}. Look with tab state; don't apply it again")


def submit():
    """The editor's send button has no name."""
    t = until(lambda t: re.search(r"uid=\S+ button(?: focusable| focused)*\s*$", t, re.M), 6); m = re.findall(r"uid=(\S+) button(?: focusable| focused)*\s*$", t, re.M)
    return (m and not click(m[-1])) or ok(False, "the editor's send button is ready")


def objects():
    t = panel("Select", lambda t: re.search(r'button "[^"]+: [^"]+"', t) and "Analyzing" not in t); part = t[t.find('region "Select"'):]
    return re.findall(r'button "([^":]+): ([^"]*)"', part)


def edit_objects():
    names = objects(); print("\n".join(f"  {a}: {b}" for a, b in names)); return ok(names, f"{len(names)} objects")


def edit_object(name, do, value=""):
    if do not in ("delete", "recolor", "say"): return ok(False, "delete, recolor RRGGBB or say FILE")
    names = objects(); hits = [a for a, b in names if a == name] or [a for a, b in names if name.lower() in a.lower()] or [a for a, b in names if name.lower() in b.lower()]  # Gemini names them anew for each picture
    if len(set(hits)) != 1: return ok(False, f"one object is meant by {name}: {', '.join(hits or [a for a, _ in names])}")
    name = hits[0]
    if not press(snap(), name + ": "): return False
    if not until(lambda t: has(t, f"Delete {name}"), 8): return ok(False, f"{name} is chosen")
    before = picture()
    if do == "delete": return press(snap(), f"Delete {name}") and applied(before, f"{name} is deleted")
    if do == "recolor":
        words = f"Change the main colour of this to #{value.lstrip('#')}. Keep its shape, light and texture."
    else: words = flat(Path(value).read_text(encoding="utf-8"))
    return type_edit(f"Edit {name}", words) and submit() and applied(before, f"{name}: {words[:60]}")


def type_edit(label, words):
    u, _ = find(snap(), label, "textbox")
    if not u: return ok(False, f"there is a field {label}")
    cdt("fill", page, u, words); return bool(until(lambda t: letters(words)[:60] in letters(find(t, label, "textbox")[1]), 6)) or ok(False, f"{label} holds the text")


def edit_say(path):
    t = snap()
    if not has(t, "Describe your edit", "textbox"): edit_close(); edit_open()
    before = picture(); words = flat(Path(path).read_text(encoding="utf-8")); return type_edit("Describe your edit", words) and submit() and applied(before, words[:60])


def edit_resize(shape):
    label = {"landscape": "Landscape", "square": "Square", "portrait": "Portrait"}.get(shape.lower(), shape) + " aspect ratio"
    t = panel("Resize", lambda t: ' aspect ratio"' in t); before = picture()
    return t and press(t, label) and finish(before, f"the shape is {shape}")


def edit_restyle(style):
    t = panel("Restyle", lambda t: 'region "Restyle"' in t and "Loading" not in t); before = picture()
    return t and press(t, style) and finish(before, f"the style is {style}")


def finish(before, what):
    """Some tools start at once, others wait for an Apply button."""
    t = until(lambda t: re.search(r'button "Apply[^"]*"(?![^\n]*disabled)', t) or re.search(r'"(?:Editing|Resizing|Generating)', t), 5)
    m = re.search(r'uid=(\S+) button "Apply[^"]*"(?![^\n]*disabled)', t); m and click(m[1]); return applied(before, what)


def edit_erase(*points):
    size = None
    if "--size" in points: i = points.index("--size"); size = points[i + 1]; points = points[:i] + points[i + 2:]
    way = [[float(n) for n in p.split(",")] for p in points]
    if len(way) == 1: way *= 2
    if not way or not all(len(p) == 2 and 0 <= min(p) and max(p) <= 1 for p in way): return ok(False, "points such as 0.4,0.4 between 0 and 1")
    t = panel("Erase", lambda t: "Brush size" in t)
    if not t: return ok(False, "the Erase tool is open")
    if size: js("const s = document.querySelector('[role=dialog] input[type=range], mat-dialog-container input[type=range]'); if (s) { s.value = V[0]; s.dispatchEvent(new Event('input', {bubbles: true})); s.dispatchEvent(new Event('change', {bubbles: true})) }", size)
    js("""const r = [...document.querySelectorAll('canvas')].map(c => c.getBoundingClientRect()).filter(r => r.width > 300)[0]; const at = p => [r.x + r.width * p[0], r.y + r.height * p[1]];
      const el = document.elementFromPoint(...at(V[0][0])); el.setPointerCapture = () => {};
      const go = (k, [x, y]) => { const o = {bubbles: true, cancelable: true, composed: true, view: window, pointerId: 1, pointerType: 'mouse', isPrimary: true, button: 0, buttons: k === 'up' ? 0 : 1, clientX: x, clientY: y}; el.dispatchEvent(new PointerEvent('pointer' + k, o)); el.dispatchEvent(new MouseEvent('mouse' + k, o)) };
      go('down', at(V[0][0])); for (let i = 1; i < V[0].length; i++) for (let s = 1; s <= 12; s++) { await nap(12); const a = V[0][i - 1], b = V[0][i]; go('move', at([a[0] + (b[0] - a[0]) * s / 12, a[1] + (b[1] - a[1]) * s / 12])) }
      go('up', at(V[0][V[0].length - 1])); await nap(500); return true""", way)
    before = picture(); return press(snap(), "Apply Erase") and applied(before, "the painted area is erased")


def edit_undo(): b = picture(); return press(snap(), "Undo", "button", True) and ok(any(picture() != b or time.sleep(.5) for _ in range(12)), "one step back")
def edit_redo(): b = picture(); return press(snap(), "Redo", "button", True) and ok(any(picture() != b or time.sleep(.5) for _ in range(12)), "one step forward")


def edit_save():
    t = menu_open("More options"); u = next((e[0] for e in entries(t) if e[2].startswith("Download")), None) if t else None
    return saved(u) if u else ok(False, "the editor's menu has Download")


# --- canvas -------------------------------------------------------------------------------------------------------

DOC = "const e = document.querySelector('[contenteditable=true][aria-label^=\"Canvas editor\"]');"


def canvas_read(): w = js(DOC + " return e ? e.innerText : ''"); print(w or ""); return ok(w, "the document in the canvas")


def canvas_select(*words):
    """Selects the paragraph, heading or list entry that holds these words. The text tools appear only then."""
    if has(snap(), "Dismiss selection"): press(snap(), "Dismiss selection"); until(lambda t: not has(t, "Shorten"), 5)  # else the old tools pass for the new ones
    got = js(DOC + " if (!e) return ''; const p = [...e.querySelectorAll('p,h1,h2,h3,h4,li,td')].filter(x => x.innerText.includes(V[0])).pop(); if (!p) return ''; p.scrollIntoView({block: 'center'}); e.focus();"
             " const r = document.createRange(); r.selectNodeContents(p); const s = getSelection(); s.removeAllRanges(); s.addRange(r); p.dispatchEvent(new MouseEvent('mouseup', {bubbles: true})); await nap(300); return s.toString()", " ".join(words))
    if not got: return ok(False, "the document has a paragraph with these words")
    return ok(until(lambda t: has(t, "Shorten"), 6), f"selected {len(got)} characters. Now: canvas do Shorten|Elaborate|Formalize, or canvas ask FILE")


def canvas_changed(act, what):
    before = js(DOC + " return e ? e.innerText : ''")
    if not before or not act(): return ok(False, "text is selected in the canvas")
    for _ in range(60):
        time.sleep(1); now = js(DOC + " return e ? e.innerText : ''")
        if now and now != before and now == (time.sleep(1.5) or js(DOC + " return e ? e.innerText : ''")): return ok(True, f"{what}: the document went from {len(before)} to {len(now)} characters. Read it: canvas read")
    return ok(False, f"{what} changed the document")


def canvas_do(tool): return canvas_changed(lambda: press(snap(), tool.capitalize()), tool)


def canvas_ask(path):
    def act():
        u, _ = find(snap(), "Ask Gemini about selection", "textbox")
        return u and "rror" not in cdt("fill", page, u, flat(Path(path).read_text(encoding="utf-8"))) and press(snap(), "Ask Gemini", "button", True)
    return canvas_changed(act, "the request")


# --- everything else ----------------------------------------------------------------------------------------------

def ui_press(label, role=r"button|link|tab|radio|checkbox|menuitem\w*|option", flag=""):
    if public(label, "--public" if "--public" in (role, flag) else ""): return False
    if role == "--public": role = r"button|link|tab|menuitem\w*"
    return press(snap(), label, role) and ok(True, f"pressed {label}. Look with: tab state")


def ui_switch(label, want):
    state = lambda t: " checked" in find(t, label, "switch|checkbox")[1]; t = snap()
    if not find(t, label, "switch|checkbox")[0]: return ok(False, f"there is a switch {label}")
    if state(t) != (want == "on"): press(t, label, "switch|checkbox")
    return ok(until(lambda t: state(t) == (want == "on"), 5), f"{label} is {want}")


def ui_fill(label, path):
    words = Path(path).read_text(encoding="utf-8").strip(); u, _ = find(snap(), label, "textbox|combobox|searchbox")
    if not u: return ok(False, f"there is a field {label}")
    cdt("fill", page, u, words); return ok(until(lambda t: letters(words)[:80] in letters(find(t, label, "textbox|combobox|searchbox")[1]), 5), f"{label} is filled in")


def ui_upload(label, file):
    """For a button whose menu has Upload files, such as a notebook's Add sources."""
    if not Path(file).is_file(): return ok(False, f"{file} exists")
    copies = TMP / f"gemini-upload-{os.getpid()}"; copies.mkdir(exist_ok=True); p = shutil.copy(file, copies); t = snap(); name = Path(file).stem
    if not any(e[2].startswith("Upload files") for e in entries(t)): t = menu_open(label)
    u = next((e[0] for e in entries(t) if e[2].startswith("Upload files")), None)
    if not u: return ok(False, f"Upload files is in {label}")
    cdt("upload_file", page, u, p); return ok(until(lambda t: name in body(t), 40), f"{name} is on the page. Check that it was read")


if __name__ == "__main__":
    do = globals().get("_".join(sys.argv[1:3])) if len(sys.argv) > 2 and sys.argv[1] in ("tab", "menu", "compose", "result", "mark", "edit", "canvas", "ui") else None
    if len(sys.argv) < 3: sys.exit(__doc__)
    if not callable(do) or sys.argv[1:3] in (["menu", "open"], ["menu", "shut"]): sys.exit(f"NOT PROVEN there is a command {' '.join(sys.argv[1:3])}. Without arguments, this prints all of them")
    if do not in (tab_open, mark_file, mark_compare):  # these need no tab
        try: page = json.loads(MINE.read_text())["page"]
        except (OSError, ValueError): sys.exit("NOT PROVEN this skill has a tab. Run: tab open PAGE")
    sys.exit(0 if do(*sys.argv[3:]) else 1)
