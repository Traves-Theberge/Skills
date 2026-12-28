#!/usr/bin/env python3
"""Operates gemini.google.com in the owner's own Chrome, in a background tab. It never uses the mouse, the keyboard or the screen.

tab      open PAGE | state [all] | goto PAGE | close
         PAGE: app image library documents style scheduled customize connectors skills agent usage personal instructions
               avatar tasks browser developer import links
menu     tree NAME              every entry of a dropdown, with all dropdowns inside it (chooses nothing)
         choose NAME ENTRY...   presses an entry; name each level: choose "Settings" Theme Dark
compose  new | temporary on|off | mode chat|task | tool NAME [off] | model NAME | thinking LEVEL
         attach FILE... | detach NAME | prompt FILE | clear | send [--acts]
result   wait [SECONDS] | text | stop | download
ui       press LABEL [ROLE] | switch LABEL on|off | fill LABEL FILE      for everything else on a page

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
         "avatar": "avatar", "tasks": "gemini-spark", "browser": "browser-settings", "developer": "devmode", "import": "import", "links": "sharing"}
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
    try: m = re.search(r"```json\n(.*?)\n```", cdt("evaluate_script", "--pageId", page, "--sourcePath", f), re.S); return json.loads(m[1]) if m and m[1] != "undefined" else None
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
    """A hidden tab can be too slow for a real click: then the control is pressed from inside the page."""
    r = cdt("click", page, u)
    if "Successfully" in r: return ""
    r = cdt("evaluate_script", "(el) => { el.click(); return 'pressed' }", "--pageId", page, "--args", u)
    return "" if "pressed" in r else r.strip()[:200] or "no answer"


def press(t, name, roles="button", exact=False, last=False):
    u, _ = find(t, name, roles, exact, last)
    if not u: u, _ = find(until(lambda t: find(t, name, roles, exact, last)[0], 6), name, roles, exact, last)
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
        if re.match(r"(button|link|tab|switch|textbox|radio|checkbox|combobox|heading|menuitem\w*|option|dialog|StaticText|\") ?", x) and not PRIVATE.search(x): print("  " + x[:200])
    return True


def tab_close(): r = cdt("close_page", page); MINE.unlink(missing_ok=True); return ok("rror" not in r, "the tab is closed")


# --- menu ---------------------------------------------------------------------------------------------------------

def menu_open(name, last=False):
    t = snap()
    if entries(t): menu_shut(); t = snap()
    if not press(t, name, "button|combobox", last=last): return ""
    t, before = until(entries, 5), -1
    while t and len(entries(t)) != before: before = len(entries(t)); time.sleep(.25); t = snap()  # some entries come late
    return t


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
    t = menu_open(name)
    if not t: return ok(False, f"the menu {name} opened")
    known = set()
    for step in path[:-1]: known |= {(e[1], e[2]) for e in entries(t)}; t = into(step, known) or t
    u = next((e[0] for e in entries(t) if e[2].startswith(path[-1])), None)
    if not u: menu_shut(); return ok(False, f"{path[-1]} is in {name}")
    click(u); time.sleep(.5); return ok(True, f"pressed {' > '.join((name, *path))}. Look with: tab state")


# --- compose ------------------------------------------------------------------------------------------------------

BOX = r'uid=(\S+) textbox "((?:Ask|Describe|What do you want|Enter a prompt|Message)[^"]*)"([^\n]*)'
SENT = TMP / "gemini-prompt.txt"
flat = lambda s: re.sub(r"\s+", " ", s).strip()
letters = lambda s: re.sub(r"\W", "", s)


def box(t): return re.search(BOX, t)


EDITOR = "const b = document.querySelector('[contenteditable=true][role=textbox]');"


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
        r = cdt("upload_file", page, u, p); name = Path(f).name; menu_shut()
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
    if not press(t, "Send message"): return False
    SENT.unlink(); return ok(until(lambda t: not held(), 15), "it was sent. Don't send again")


# --- result -------------------------------------------------------------------------------------------------------

BUSY = r'button "Stop (?:response|responding|generating)|button "Stop"'
DONE = r'button "(?:Good response|Bad response|Redo|Copy|Download|Share)'


def result_wait(seconds=50):
    t = until(lambda t: not re.search(BUSY, t) and re.search(DONE, t), float(seconds))
    return ok(t, "the answer is finished" + ("" if t else ". Run wait again; don't send again"))


def result_text():
    t = snap(); parts = re.split(r'heading "(?:Gemini said|You said)[^\n]*', t)
    print("\n".join(m[1] for m in re.finditer(r'uid=\S+ (?:StaticText|heading) "([^\n]*)"', parts[-1]))); return ok(len(parts) > 1, "the newest answer")


def result_stop(): m = re.search(r"uid=(\S+) (?:" + BUSY + ")", snap()); return ok(m and not click(m[1]) and until(lambda t: not re.search(BUSY, t)), "it stopped")


def result_download():
    """The newest answer's own menu has Download image, Download video or the like."""
    t = menu_open("Show more options", last=True); u = next((e[0] for e in entries(t) if e[2].startswith("Download")), None) if t else None
    if not u:
        menu_shut(); u, _ = find(snap(), "Download", "button", last=True)
        if not u: return ok(False, "the newest answer has a download")
    folder = Path.home() / "Downloads"; start = time.time(); click(u)
    while time.time() < start + 60:
        new = [f for f in folder.iterdir() if f.is_file() and f.stat().st_mtime >= start - 1 and f.suffix not in (".crdownload", ".tmp")]
        if new: f = max(new, key=lambda f: f.stat().st_mtime); return ok(True, f"{f} ({f.stat().st_size // 1024} KB)")
        time.sleep(.5)
    return ok(False, f"a new file is in {folder}")


# --- everything else ----------------------------------------------------------------------------------------------

def ui_press(label, role=r"button|link|tab|radio|checkbox|menuitem\w*|option"): return press(snap(), label, role) and ok(True, f"pressed {label}. Look with: tab state")


def ui_switch(label, want):
    state = lambda t: " checked" in find(t, label, "switch|checkbox")[1]; t = snap()
    if not find(t, label, "switch|checkbox")[0]: return ok(False, f"there is a switch {label}")
    if state(t) != (want == "on"): press(t, label, "switch|checkbox")
    return ok(until(lambda t: state(t) == (want == "on"), 5), f"{label} is {want}")


def ui_fill(label, path):
    words = Path(path).read_text(encoding="utf-8").strip(); u, _ = find(snap(), label, "textbox|combobox|searchbox")
    if not u: return ok(False, f"there is a field {label}")
    cdt("fill", page, u, words); return ok(until(lambda t: letters(words)[:80] in letters(find(t, label, "textbox|combobox|searchbox")[1]), 5), f"{label} is filled in")


if __name__ == "__main__":
    do = globals().get("_".join(sys.argv[1:3])) if len(sys.argv) > 2 and sys.argv[1] in ("tab", "menu", "compose", "result", "ui") else None
    if not callable(do) or sys.argv[1:3] in (["menu", "open"], ["menu", "shut"]): sys.exit(__doc__)
    if do is not tab_open:
        try: page = json.loads(MINE.read_text())["page"]
        except (OSError, ValueError): sys.exit("NOT PROVEN this skill has a tab. Run: tab open PAGE")
    sys.exit(0 if do(*sys.argv[3:]) else 1)
