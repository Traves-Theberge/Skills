#!/usr/bin/env python3
"""Writes, checks and posts issues, pull requests, comments and reviews on GitHub.

Needs Python 3.9 and the GitHub CLI (gh), signed in. Nothing is sent without --yes.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = {
    **{k: ROOT / 'opening-issues/templates' / f'{k}.md' for k in ('feature', 'bug', 'task', 'research')},
    'pr': ROOT / 'opening-pull-requests/templates/pr.md',
    **{k: ROOT / 'commenting-on-issues/templates' / f'{k}.md' for k in (
        'update', 'answer', 'question', 'decision', 'triage', 'reproduction', 'blocked', 'duplicate', 'closing', 'reply')},
}
ISSUES = ('feature', 'bug', 'task', 'research')

# Word in the title -> label
TYPES = {
    'feat': 'type: feature', 'fix': 'type: bug', 'perf': 'type: performance', 'refactor': 'type: refactor',
    'docs': 'type: docs', 'test': 'type: test', 'build': 'type: chore', 'ci': 'type: chore',
    'chore': 'type: chore', 'research': 'type: research',
}
LABELS = {
    'type: feature': ('1f6feb', 'Something new that people can do'),
    'type: bug': ('d1242f', 'Something does not work as it should'),
    'type: performance': ('8250df', 'Same result, faster or cheaper'),
    'type: refactor': ('6e7781', 'Same behaviour, better code'),
    'type: docs': ('0969da', 'Words only'),
    'type: test': ('1a7f37', 'Tests only'),
    'type: chore': ('57606a', 'Build, dependencies, upkeep'),
    'type: research': ('bf3989', 'A question to answer before building'),
    'priority: critical': ('82071e', 'Data loss, a security hole, or nobody can work. Now'),
    'priority: high': ('cf222e', 'Next'),
    'priority: medium': ('bf8700', 'Planned'),
    'priority: low': ('d4a72c', 'When there is time'),
    'status: triage': ('eaeef2', 'Nobody has judged it yet'),
    'status: ready': ('2da44e', 'Clear enough to start'),
    'status: needs info': ('d4c5f9', 'Waits for an answer'),
    'status: blocked': ('24292f', 'Waits for other work'),
    'size: XS': ('ddf4ff', 'Under 10 changed lines'),
    'size: S': ('b6e3ff', 'Under 100 changed lines'),
    'size: M': ('80ccff', 'Under 400 changed lines'),
    'size: L': ('54aeff', 'Under 1000 changed lines'),
    'size: XL': ('218bff', '1000 changed lines or more. Split it'),
    'breaking change': ('b35900', 'People have to change something when they update'),
    'security': ('a40e26', 'Touches sign-in, permissions, secrets or untrusted input'),
}
AREA_COLOUR = 'c5def5'
RENAMES = {'bug': 'type: bug', 'enhancement': 'type: feature', 'documentation': 'type: docs'}

SEVERITIES = ('critical', 'major', 'minor', 'question', 'trivial')
BLOCKING = ('critical', 'major')
CATEGORIES = {
    'security': 'Security and Privacy', 'correctness': 'Functional Correctness',
    'data': 'Data Integrity', 'stability': 'Stability and Availability',
    'performance': 'Performance', 'maintainability': 'Maintainability', 'tests': 'Test Coverage',
}
VERDICTS = {'APPROVE': 'Approved', 'REQUEST_CHANGES': 'Changes Requested', 'COMMENT': 'Comments Only'}

SECRETS = [
    ('a private key', r'-----BEGIN [A-Z ]*PRIVATE KEY'),
    ('a GitHub token', r'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})'),
    ('an API key', r'\bsk[-_](?:ant-|live_|test_|proj-)?[A-Za-z0-9_-]{16,}'),
    ('an AWS key', r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
    ('a Slack token', r'\bxox[abprs]-[A-Za-z0-9-]{10,}'),
    ('a signed token', r'\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}'),
    ('a password in an address', r'\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]+@'),
    ("a person's folder", r'(?i)(?:\b[a-z]:[\\/]+users[\\/]+|(?<![\w.])/(?:home|users)/)(?!name\b|user\b|you\b|runner\b|<)[\w.-]+'),
    ('an email address', r'\b[\w.+-]+@(?!example\.|users\.noreply\.)(?:[\w-]+\.)+[a-z]{2,}\b'),
]
VAGUE_TITLE = r'(?i)\b(stuff|things|misc|various|wip|some (?:bugs?|fixes|changes)|update code|fix bugs?|improvements?)\b'
VAGUE_CRITERION = r'(?i)\b(works? (?:correctly|properly|well|fine|as expected)|as expected|user[- ]friendly|intuitive|robust|etc)\b'
NOT_ORDERS = {'adds', 'fixes', 'updates', 'removes', 'changes', 'makes', 'improves', 'creates', 'allows', 'shows'}
ED_ING_OK = {'embed', 'feed', 'speed', 'seed', 'shed', 'bring', 'ping', 'string', 'need', 'exceed', 'proceed'}


class Refused(Exception):
    pass


def gh(*args, stdin=None, ok=False):
    done = subprocess.run(['gh', *args], input=stdin, capture_output=True, text=True, encoding='utf-8')
    if done.returncode and not ok:
        raise Refused(f"gh {' '.join(args[:3])}: {(done.stderr or done.stdout).strip()}")
    return None if done.returncode else done.stdout


def api(path, *more, body=None, ok=False):
    args = ['api', path, *more]
    if body is not None:
        args += ['--input', '-']
    out = gh(*args, stdin=None if body is None else json.dumps(body), ok=ok)
    return None if out is None else (json.loads(out) if out.strip() else {})


def pages(path):
    return [item for page in api(path, '--paginate', '--slurp') for item in page]


def together(*calls):
    """Runs reading calls side by side and keeps their order."""
    with ThreadPoolExecutor(8) as pool:
        return [job.result() for job in [pool.submit(call) for call in calls]]


# --- Drafts -----------------------------------------------------------------

def read_draft(path):
    text = Path(path).read_text(encoding='utf-8').replace('\r\n', '\n')
    found = re.match(r'---\n(.*?)\n---\n(.*)', text, re.S)
    if not found:
        raise Refused(f'{path} has no head between two --- lines')
    head = {}
    for line in found[1].split('\n'):
        if line.strip():
            key, colon, value = line.partition(':')
            if not colon:
                raise Refused(f'This line of the head has no colon: {line}')
            head[key.strip()] = value.strip()
    return head, found[2].strip() + '\n'


def listed(value):
    return [v.strip() for v in (value or '').split(',') if v.strip()]


def without_code(text):
    text = re.sub(r'^(`{3,}|~{3,}).*?^\1`*[ \t]*$', '', text, flags=re.S | re.M)
    return re.sub(r'`[^`\n]*`', '', text)


def sections(text):
    """[(heading, optional, content)]. Headings inside code don't count."""
    out, fence = [], None
    for line in text.split('\n'):
        mark = re.match(r'(`{3,}|~{3,})', line)
        if mark and (fence is None or line.startswith(fence)):
            fence = None if fence else mark[1]
        head = None if fence else re.match(r'(#{2,3}) (.+)', line)
        if head:
            name = re.sub(r'<!--.*?-->', '', head[2]).strip()
            out.append([f'{head[1]} {name}', 'optional' in head[2], ''])
        elif out:
            out[-1][2] += line + '\n'
    return out


def check_title(title, bad):
    found = re.fullmatch(r'([a-z]+)(\([a-z0-9][a-z0-9-]*\))?(!)?: (.+)', title)
    if not found or found[1] not in TYPES:
        bad.append(f'Title: write "type(area): do something". Types: {", ".join(TYPES)}')
        return None, False
    words = found[4]
    first = words.split()[0]
    if len(title) > 72:
        bad.append(f'Title: {len(title)} characters, at most 72')
    if words.endswith(('.', '!', '?')):
        bad.append('Title: no mark at the end')
    if first[0].isupper() and first[1:].islower():
        bad.append(f'Title: start with a small letter: {first.lower()}')
    low = first.lower()
    if low in NOT_ORDERS or (re.search(r'(ed|ing)$', low) and low not in ED_ING_OK):
        bad.append(f'Title: say it as an order ("add", not "{low}")')
    if re.search(VAGUE_TITLE, words) or len(words.split()) < 3:
        bad.append('Title: too vague. Say what will be true when it is done')
    return TYPES[found[1]], bool(found[3])


def check_text(text, bad, look):
    plain = without_code(text)
    for place in re.findall(r'\[\[[A-Z][^\]]*\]\]', plain):
        bad.append(f'Not filled in: {place}')
    for what, pattern in SECRETS:
        if re.search(pattern, text):
            bad.append(f'The text holds {what}. Take it out')
    names = sorted(set(re.findall(r'(?<![\w/.`])@[A-Za-z0-9][\w-]*(?:/[\w.-]+)?', plain)))
    if names:
        look.append(f'These people or teams get a message: {", ".join(names)}. Use backticks if you don\'t mean them')


def check_sections(kind, text, bad):
    want = sections(TEMPLATES[kind].read_text(encoding='utf-8'))
    have = {name: body for name, _, body in sections(text)}
    parents = {name for i, (name, _, _) in enumerate(want)
               if name.startswith('## ') and i + 1 < len(want) and want[i + 1][0].startswith('### ')}
    for name, optional, _ in want:
        if name not in have:
            if not optional:
                bad.append(f'Section missing: {name}')
        elif name not in parents and not re.sub(r'<!--.*?-->', '', have[name], flags=re.S).strip():
            bad.append(f'Section empty: {name}' + ('. Take it out' if optional else ''))
    for name, _, body in want:
        for field in re.findall(r'(?m)^\*\*([^*\n]+:)\*\*', body):
            found = re.search(r'(?ms)^\*\*' + re.escape(field) + r'\*\*(.*?)(?=^\*\*[^*\n]+:\*\*|\Z)', have.get(name, ''))
            if name in have and not (found and found[1].strip()):
                bad.append(f'Line missing or empty in {name}: **{field}**')
    known = [name for name, _, _ in want]
    for name in have:
        if name not in known:
            bad.append(f'Section not in the scaffold: {name}')
    order = [name for name in have if name in known]
    if order != [name for name in known if name in have]:
        bad.append('The sections are in another order than in the scaffold')
    return have


def check_criteria(kind, text, draft, bad, look):
    boxes = re.findall(r'^- \[([ xX])\] (.+(?:\n  .+)*)', text, re.M)
    if not boxes:
        bad.append('Acceptance Criteria: none written as "- [ ] ..."')
    for mark, words in boxes:
        short = words.split('\n')[0][:60]
        if re.search(VAGUE_CRITERION, words) or len(words.split()) < 4:
            bad.append(f'Criterion that nobody can test: {short}')
        if kind == 'pr':
            if mark != ' ' and 'Proof:' not in words:
                bad.append(f'Criterion ticked without "Proof:": {short}')
            if mark == ' ' and not re.search(r'(Open|Failed):', words):
                bad.append(f'Criterion not met, and no "Open:" or "Failed:" with the reason: {short}')
            if mark == ' ' and not draft:
                look.append(f'Not a draft, but a criterion is still open: {short}')
        elif mark != ' ':
            bad.append(f'Criterion of a new issue already ticked: {short}')


def check_draft(head, text):
    bad, look = [], []
    kind = head.get('kind')
    if kind not in TEMPLATES:
        raise Refused(f'kind is "{kind}". It can be: {", ".join(TEMPLATES)}')
    if not re.fullmatch(r'[\w.-]+/[\w.-]+', head.get('repo', '')):
        bad.append('repo: write owner/name')
    house = head.get('style') == 'house'
    check_text(head.get('title', '') + '\n' + text, bad, look)
    if kind in ISSUES or kind == 'pr':
        if not head.get('title'):
            bad.append('Title missing')
        elif not house:
            label, breaking = check_title(head['title'], bad)
            labels = listed(head.get('labels'))
            groups = ('type', 'priority', 'status') if kind in ISSUES else ('type',)
            for group in groups:
                if sum(v.startswith(group + ': ') for v in labels) != 1:
                    bad.append(f'Labels: exactly one "{group}: ..."')
            if label and any(v.startswith('type: ') for v in labels) and label not in labels:
                bad.append(f'The title says "{label}", the labels say something else')
            if breaking != ('breaking change' in labels):
                bad.append('"!" in the title and the label "breaking change" belong together')
            if kind in ISSUES and ' and ' in head['title']:
                look.append('The title says "and": are these two results? Then split it, unless the owner wants one')
            have = check_sections(kind, text, bad)
            if breaking and kind == 'pr' and '## Breaking Change' not in have:
                bad.append('Section missing: ## Breaking Change')
            notes = have.get('## Implementation Notes', '')
            if 'status: ready' in labels and re.search(r'(?i)\*\*(?:Start here|Check with):\*\* *not known', notes):
                bad.append('"status: ready", but where to start or how to check is not known: find out, or "status: triage"')
            if '## Acceptance Criteria' in have:
                check_criteria(kind, have['## Acceptance Criteria'], head.get('draft') == 'yes', bad, look)
            if kind == 'pr' and not re.search(r'(?i)\b(clos|fix|resolv)e[sd]? (?:[\w.-]+/[\w.-]+)?#\d+|No issue:', text):
                bad.append('Related: write "Closes #12", or "No issue:" and why')
    else:
        if not head.get('number', '').isdigit():
            bad.append('number: which issue or pull request?')
        if kind == 'reply':
            if not head.get('thread', '').isdigit():
                bad.append('thread: the ID of the first comment in the thread')
            if not re.match(r'(Fixed in [0-9a-f]{7,40}\b|Not changed: \S|Follow-up: \S*#\d+|Answer: \S|Confirmed: \S|Still open: \S)', text):
                bad.append('Begin with "Fixed in COMMIT.", "Not changed: ...", "Follow-up: #45", "Answer: ...", or as the reviewer "Confirmed: ..." or "Still open: ..."')
        elif not house:
            check_sections(kind, text, bad)
        if head.get('close') and head['close'] not in ('completed', 'not planned', 'duplicate'):
            bad.append('close: completed, not planned or duplicate')
    return bad, look


# --- Review -----------------------------------------------------------------

def anchors(patch):
    """Lines that can carry a comment: {(side, line): hunk}."""
    out, hunk, old, new = {}, 0, 0, 0
    for line in patch.split('\n'):
        start = re.match(r'@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
        if start:
            hunk, old, new = hunk + 1, int(start[1]), int(start[2])
        elif line.startswith('+'):
            out['RIGHT', new] = hunk
            new += 1
        elif line.startswith('-'):
            out['LEFT', old] = hunk
            old += 1
        elif line.startswith(' '):
            out['RIGHT', new] = out['LEFT', old] = hunk
            old, new = old + 1, new + 1
    return out


def new_lines(patch):
    return {int(line[1:6]): line[8:] for line in numbered(patch).split('\n') if re.match(r'R[ \d]{5} ', line)}


def criteria_of(pull):
    """The criteria of the linked issues, or else of the pull request."""
    texts = [v['body'] or '' for v in pull.get('issues', [])] or [pull.get('body') or '']
    found = []
    for text in texts:
        part = dict((name, body) for name, _, body in sections(text.replace('\r', ''))).get('## Acceptance Criteria', '')
        found += [re.split(r'\.? (?:Proof|Failed|Open):', v.replace('\n  ', ' '))[0].strip()
                  for v in re.findall(r'^- \[[ xX]\] (.+(?:\n  .+)*)', part, re.M)]
    return found


def last_review(reviews, me):
    """The commit of my last real review. GitHub also stores each reply in a thread as a review, without a text."""
    mine = [v['commit_id'] for v in reviews if (v['user'] or {}).get('login') == me
            and (v['state'] in ('APPROVED', 'CHANGES_REQUESTED') or v['state'] != 'PENDING' and v['body'])]
    return mine[-1] if mine else None


def earlier(pull):
    """My findings from earlier reviews, read from their first line."""
    out = []
    for c in pull['comments']:
        found = re.match(r'\*\*(Critical|Major|Minor|Question)(?: · [\w-]+)? \| [^:]+: (.+)\*\*$', c['body'].replace('\r', '').split('\n')[0])
        if found and not c.get('reply_to') and c.get('by') == pull.get('me'):
            out.append({'id': c.get('id'), 'path': c['path'], 'severity': found[1].lower(), 'title': found[2]})
    return out


def numbered(patch):
    out, old, new = [], 0, 0
    for line in patch.split('\n'):
        start = re.match(r'@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
        if start:
            old, new = int(start[1]), int(start[2])
            out.append(line)
        elif line.startswith('-'):
            out.append(f'L{old:>5} {line}')
            old += 1
        elif line.startswith(('+', ' ')):
            out.append(f'R{new:>5} {line}')
            old, new = old + line.startswith(' '), new + 1
        else:
            out.append(line)
    return '\n'.join(out)


def heading(finding):
    blocks = 'Blocking' if finding['severity'] in BLOCKING else 'Non-blocking'
    return f"**{finding['severity'].capitalize()} · {blocks} | {CATEGORIES[finding['category']]}: {finding['title']}**"


def place(finding):
    first, last = finding.get('start_line'), finding.get('line')
    return f"`{finding['path']}" + (f":{first}-{last}`" if first else f':{last}`' if last else '`')


def fenced(info, text):
    longest = max([2, *map(len, re.findall(r'`+', text))])
    return f"{'`' * (longest + 1)}{info}\n{text}\n{'`' * (longest + 1)}"


def comment_body(finding, inline):
    if finding['severity'] == 'question':
        return f"{heading(finding)}\n\n{finding['problem']}\n\n**Why I ask:** {finding['proof']}"
    parts = [heading(finding), finding['problem'], f"**Proof:** {finding['proof']}", f"**Fix:** {finding['fix']}"]
    if inline and finding.get('suggestion') is not None:
        # An empty suggestion deletes the lines
        parts.append(fenced('suggestion', finding['suggestion']) if finding['suggestion'] else '```suggestion\n```')
    prompt = (f"Check this against the current code first, and change only what is needed.\n"
              f"Where: {place(finding).strip('`')}\nProblem: {finding['problem']}\nFix: {finding['fix']}")
    parts.append(f"<details>\n<summary>Prompt for Coding Agents</summary>\n\n{fenced('text', prompt)}\n\n</details>")
    return '\n\n'.join(parts)


def is_inline(finding, lines):
    side, last, first = finding.get('side', 'RIGHT'), finding.get('line'), finding.get('start_line')
    mine = lines.get(finding['path'], {})
    if finding['severity'] == 'trivial' or (side, last) not in mine:
        return False
    return not first or (first < last and mine.get((side, first)) == mine[side, last])


def check_state(result):
    return {'success': 'passed', 'failure': 'failed', 'timed_out': 'failed', 'startup_failure': 'failed'}.get(result, 'not run')


def check_review(review, pull):
    bad, look = [], []
    lines = {f['filename']: anchors(f.get('patch') or '') for f in pull['files']}
    event, taken = review.get('event'), set()
    if event not in VERDICTS:
        bad.append(f'event: {", ".join(VERDICTS)}')
    if not review.get('summary'):
        bad.append('summary is empty')
    for n, f in enumerate(review['findings'], 1):
        missing = [k for k in ('path', 'severity', 'category', 'title', 'problem', 'fix', 'proof') if not f.get(k)
                   and not (k == 'fix' and f.get('severity') == 'question')]
        if missing:
            bad.append(f'Finding {n}: missing {", ".join(missing)}')
            continue
        if f['severity'] not in SEVERITIES or f['category'] not in CATEGORIES:
            bad.append(f'Finding {n}: severity is one of {", ".join(SEVERITIES)}; category one of {", ".join(CATEGORIES)}')
            continue
        if f['severity'] != 'trivial' and not is_inline(f, lines):
            look.append(f'Finding {n} is not on a line of the diff: it goes into the summary ({place(f)})')
        if f.get('suggestion') is not None and (f.get('side', 'RIGHT') != 'RIGHT' or not is_inline(f, lines)):
            bad.append(f'Finding {n}: a suggestion needs a new line of the diff')
        elif f.get('suggestion'):
            first = f.get('start_line') or f['line']
            was = next(new_lines(p['patch'])[first] for p in pull['files'] if p['filename'] == f['path'])
            indent = lambda text: re.match(r'\s*', text)[0]
            if was.strip() and indent(was) != indent(f['suggestion'].split('\n')[0]):
                look.append(f'Finding {n}: the suggestion starts with another indentation than line {first}')
        if f.get('suggestion') is not None and f.get('line'):
            span = {(f['path'], v) for v in range(f.get('start_line') or f['line'], f['line'] + 1)}
            if span & taken:
                bad.append(f'Finding {n}: its suggestion covers a line of another suggestion')
            taken |= span
    if bad:
        return bad, look
    serious = [f for f in review['findings'] if f['severity'] in BLOCKING]
    told = {v.get('id'): v for v in review.get('earlier', [])}
    for v in earlier(pull):
        now = told.get(v['id'], {})
        if now.get('state') not in ('fixed', 'still open', 'withdrawn') or not now.get('proof'):
            bad.append(f"Earlier finding needs a state (fixed, still open, withdrawn) and a proof: {v['title']}")
    left = [v for v in earlier(pull) if told.get(v['id'], {}).get('state') == 'still open' and v['severity'] in BLOCKING]
    serious = serious or left
    stops = (serious or any(c.get('state') == 'not met' for c in review['criteria'])
             or any(c.get('state') == 'failed' for c in review['checks']))
    verdict = review.get('verdict') or VERDICTS[event]
    if verdict not in (VERDICTS[event], *(('Changes Requested', 'No Objections') if event == 'COMMENT' else ())):
        bad.append('verdict: empty, or with COMMENT "Changes Requested" or "No Objections"')
    elif event == 'COMMENT' and bool(stops) != (verdict == 'Changes Requested'):
        bad.append('Something blocks merging: the verdict has to be "Changes Requested"' if stops else
                   'The verdict is "Changes Requested", but no finding, criterion or check blocks')
    if sum(f['severity'] == 'trivial' for f in review['findings']) > 5:
        bad.append('More than five trivial findings: keep the best five')
    said = {c.get('name'): c.get('state') for c in review['checks']}
    for c in pull.get('checks', []):
        if said.get(c['name']) != check_state(c['result']):
            bad.append(f"Check of GitHub missing or with another result: {c['name']} is \"{check_state(c['result'])}\"")
    listed_now = {' '.join(c.get('text', '').split()) for c in review['criteria']}
    for text in criteria_of(pull):
        if ' '.join(text.split()) not in listed_now:
            bad.append(f'Criterion without a result: {text[:70]}')
    unmet = [c for c in review['criteria'] if c.get('state') != 'met']
    for c in review['criteria']:
        if c.get('state') not in ('met', 'not met', 'unclear') or not c.get('proof'):
            bad.append(f"Criterion needs a state (met, not met, unclear) and a proof: {c.get('text')}")
    for c in review['checks']:
        if c.get('state') not in ('passed', 'failed', 'not run') or not c.get('note'):
            bad.append(f"Check needs a state (passed, failed, not run) and a note: {c.get('name')}")
    if event == 'APPROVE' and (serious or unmet or any(c['state'] == 'failed' for c in review['checks'])):
        bad.append('APPROVE, but there is a critical or major finding, an unmet criterion or a failed check')
    if event == 'REQUEST_CHANGES' and not serious and not any(c.get('state') == 'not met' for c in review['criteria']):
        bad.append('REQUEST_CHANGES without a critical or major finding or an unmet criterion')
    if event != 'COMMENT' and pull['mine']:
        bad.append('GitHub takes no approval and no change request on your own pull request: use COMMENT')
    seen = [name for row in review['walkthrough'] for name in row['files']]
    forgotten = sorted(set(lines) - set(seen))
    twice = sorted({name for name in seen if seen.count(name) > 1})
    if twice or not all(row.get('change') for row in review['walkthrough']):
        bad.append(f"Walkthrough: each file once, and each row says what changed {', '.join(twice)}".strip())
    if forgotten:
        bad.append(f'Not in the walkthrough: {", ".join(forgotten[:8])}')
    for f in pull['files']:
        if not f.get('patch') and f.get('changes'):
            look.append(f"GitHub shows no diff for {f['filename']}: read it in the checkout")
    check_text(json.dumps(review, ensure_ascii=False), bad, look)
    return bad, look


def cell(text):
    return str(text).replace('|', '\\|').replace('\n', ' ')


def render_review(review, pull):
    lines = {f['filename']: anchors(f.get('patch') or '') for f in pull['files']}
    before = review.get('earlier', [])
    still = [v for v in before if v['state'] == 'still open']
    known = lambda f: any((v['path'], v['title']) == (f['path'], f['title']) for v in still)
    ranked = sorted(review['findings'], key=lambda f: SEVERITIES.index(f['severity']))
    fresh = ranked = [f for f in ranked if not known(f)]
    inline = [f for f in fresh if is_inline(f, lines)]
    rest = [f for f in fresh if f not in inline and f['severity'] != 'trivial']
    small = [f for f in fresh if f not in inline and f['severity'] == 'trivial']
    counts = [f"{sum(f['severity'] == s for f in ranked)} {s}" for s in SEVERITIES
              if any(f['severity'] == s for f in ranked)]
    stops = [f'{n} {what}' for n, what in (
        (sum(f['severity'] in BLOCKING for f in ranked), 'finding(s)'),
        (sum(v['severity'] in BLOCKING for v in still), 'earlier finding(s)'),
        (sum(c['state'] == 'not met' for c in review['criteria']), 'unmet criteria'),
        (sum(c['state'] == 'failed' for c in review['checks']), 'failed check(s)')) if n]
    out = ['## Review Summary', f"**Verdict:** {review.get('verdict') or VERDICTS[review['event']]}  \n"
           f"**Findings:** {', '.join(counts) or 'none'}  \n**Blocks merging:** {', '.join(stops) or 'nothing'}  \n**Reviewed commit:** {pull['head'][:7]}", review['summary']]
    out.append('### Walkthrough\n\n| Files | Change |\n|---|---|\n' + '\n'.join(
        f"| {', '.join(f'`{n}`' for n in row['files'])} | {cell(row['change'])} |" for row in review['walkthrough']))
    if review['criteria']:
        out.append('### Acceptance Criteria\n\n| Criterion | Result | Proof |\n|---|---|---|\n' + '\n'.join(
            f"| {cell(c['text'])} | {c['state'].capitalize()} | {cell(c['proof'])} |" for c in review['criteria']))
    if review['checks']:
        out.append('### Checks\n\n| Check | Result | Note |\n|---|---|---|\n' + '\n'.join(
            f"| {cell(c['name'])} | {c['state'].capitalize()} | {cell(c['note'])} |" for c in review['checks']))
    if before:
        out.append('### Earlier Findings\n\n| Finding | Result | Proof |\n|---|---|---|\n' + '\n'.join(
            f"| {cell(v['title'])} | {v['state'].capitalize()} | {cell(v['proof'])} |" for v in before))
    if rest:
        out.append('### Findings Outside the Diff\n\n' + '\n\n'.join(
            f'{place(f)}\n\n{comment_body(f, False)}' for f in rest))
    if small:
        out.append(f'<details>\n<summary>Small Suggestions ({len(small)})</summary>\n\n' + '\n'.join(
            f"- {place(f)} **{f['title']}.** {f['problem']} {f['fix']} *Proof: {f['proof']}*" for f in small) + '\n\n</details>')
    comments = []
    for f in inline:
        side = f.get('side', 'RIGHT')
        one = {'path': f['path'], 'line': f['line'], 'side': side, 'body': comment_body(f, True)}
        if f.get('start_line'):
            one.update(start_line=f['start_line'], start_side=side)
        comments.append(one)
    return '\n\n'.join(out) + '\n', comments


# --- Commands ---------------------------------------------------------------

def say(bad, look):
    for line in look:
        print('LOOK', line)
    for line in bad:
        print('NOT READY', line)
    return not bad


def cmd_repo(a):
    r = api(f'repos/{a.repo}')
    print(f"{r['full_name']}  {r['visibility']}  default branch: {r['default_branch']}  "
          f"you may push: {r.get('permissions', {}).get('push', False)}")
    tree = api(f"repos/{a.repo}/git/trees/{r['default_branch']}?recursive=1", ok=True) or {'tree': []}
    wanted = r'(?i)(^|/)(contributing|agents|claude|code_of_conduct|codeowners|pull_request_template|issue_template)'
    print('Rules and templates:', ', '.join(t['path'] for t in tree['tree']
                                            if t['type'] == 'blob' and re.search(wanted, t['path'])) or 'none')
    names = [v['name'] for v in pages(f'repos/{a.repo}/labels?per_page=100')]
    print('Labels:', ', '.join(names) or 'none')
    for what in ('issue', 'pr'):
        rows = json.loads(gh(what, 'list', '-R', a.repo, '--state', 'all', '--limit', '10', '--json', 'number,title') or '[]')
        print(f'Last {what} titles:', ''.join(f"\n  #{v['number']} {v['title']}" for v in rows) or 'none')


def cmd_labels(a):
    have = {v['name']: v for v in pages(f'repos/{a.repo}/labels?per_page=100')}
    want = {**LABELS, **{f'area: {n}': (AREA_COLOUR, f'Part of the project: {n}') for n in listed(a.areas)}}
    renames = {o: n for o, n in RENAMES.items() if a.rename and o in have and n not in have}
    missing = [n for n in want if n not in have and n not in renames.values()]
    for old, new in RENAMES.items():
        if old in renames:
            print('rename', old, '->', new)
        elif old in have:
            print(f'LOOK "{old}" is there too. ' + (f'Both exist, so it can\'t become "{new}": move its issues, then delete it by hand'
                                                    if new in have else f'--rename turns it into "{new}"'))
    for name in missing:
        print('make  ', name)
    if not renames and not missing:
        print('OK all labels are there')
        return
    if not a.yes:
        print('Nothing changed. Add --yes to do it')
        return
    for old, new in renames.items():
        gh('label', 'edit', old, '-R', a.repo, '--name', new, '--color', want[new][0], '--description', want[new][1])
    for name in missing:
        gh('label', 'create', name, '-R', a.repo, '--color', want[name][0], '--description', want[name][1])
    left = set(want) - {v['name'] for v in pages(f'repos/{a.repo}/labels?per_page=100')}
    if left:
        raise Refused(f'Still missing: {", ".join(sorted(left))}')
    print('OK labels made')


def cmd_new(a):
    path = Path(a.file)
    if path.exists():
        raise Refused(f'{path} is already there')
    text = TEMPLATES[a.kind].read_text(encoding='utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace('repo:\n', f'repo: {a.repo}\n', 1), encoding='utf-8', newline='\n')
    print('OK', path)


def cmd_load(a):
    path = Path(a.file)
    if path.exists():
        raise Refused(f'{path} is already there')
    now = api(f'repos/{a.repo}/issues/{a.number}')
    labels = [v['name'] for v in now['labels'] if not v['name'].startswith('size: ')]
    word = re.match(r'[a-z]*', now['title'])[0]
    kind = 'pr' if 'pull_request' in now else {'feat': 'feature', 'fix': 'bug', 'research': 'research'}.get(word, 'task')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\nkind: {kind}\nrepo: {a.repo}\nnumber: {a.number}\ntitle: {now['title']}\nlabels: {', '.join(labels)}\n---\n"
                    + (now['body'] or '').replace('\r', ''), encoding='utf-8', newline='\n')
    print('OK', path)


def cmd_scaffold(a):
    folder = Path(a.dir) / '.github'
    about = {'feature': 'Something new that people can do', 'bug': 'Something does not work as it should',
             'task': 'Upkeep, docs, tests or cleaner code', 'research': 'A question to answer before building'}
    files = {}
    for kind in (*ISSUES, 'pr'):
        head, text = read_draft(TEMPLATES[kind])
        text = re.sub(r'\[\[([A-Z][^\]]*)\]\]', r'<!-- \1 -->', text)
        text = re.sub(r'(?m)^(##+ .+?) <!-- optional -->$', r'\1\n\n<!-- Optional: take it out if there is nothing to say -->', text)
        # Nothing is ticked beforehand, and no example closes a real issue
        text = text.replace('- [x]', '- [ ]').replace('#12', '#NUMBER')
        if kind == 'pr':
            files[folder / 'pull_request_template.md'] = text
        else:
            title = head['title'].split(':')[0] + ': '
            labels = [v for v in listed(head['labels']) if '[[' not in v and not v.startswith(('priority', 'status'))]
            files[folder / 'ISSUE_TEMPLATE' / f'{kind}.md'] = (
                f"---\nname: {kind.capitalize()}\nabout: {about[kind]}\ntitle: \"{re.sub(r'[(].*[)]', '', title)}\"\n"
                f"labels: {json.dumps(labels + ['status: triage'])}\n---\n\n{text}")
    there = [str(p) for p in files if p.exists()]
    if there:
        raise Refused(f'Already there: {", ".join(there)}')
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8', newline='\n')
        print('OK', path)


def similar(repo, title, skip=None):
    words = [w for w in re.findall(r'[\w-]{4,}', title.split(': ', 1)[-1]) if w.lower() not in ('with', 'when', 'from', 'that', 'after')]
    found = {}
    ask = [lambda what=what, word=word: gh(what, 'list', '-R', repo, '--state', 'all', '--search', f'{word} in:title',
                                           '--limit', '10', '--json', 'number,title,state', ok=True)
           for word in words[:5] for what in ('issue', 'pr')]
    for rows in together(*ask):
        for v in json.loads(rows or '[]'):
            if str(v['number']) != str(skip):
                found.setdefault(v['number'], [v, 0])[1] += 1
    return [v for v, n in sorted(found.values(), key=lambda x: -x[1]) if n >= min(2, len(words))][:5]


def cmd_similar(a):
    rows = similar(a.repo, a.words)
    for v in rows:
        print(f"#{v['number']} {v['state']} {v['title']}")
    print('OK', len(rows), 'similar')


def closing(text, repo):
    """GitHub links issues only for the default branch, so the text is read too."""
    found = re.findall(r'(?i)\b(?:(?:clos|fix|resolv)e[sd]?|part of):? ([\w.-]+/[\w.-]+)?#(\d+)', without_code(text))
    return [(where or repo, n) for where, n in found]


def cmd_pull(a):
    folder = Path(a.dir)
    if (folder / 'review.json').exists():
        raise Refused(f'{folder} already holds a review')
    base = f'repos/{a.repo}/pulls/{a.number}'
    pr, me, files, comments, reviews, talk, linked = together(
        lambda: api(base), lambda: api('user')['login'],
        lambda: pages(f'{base}/files?per_page=100'), lambda: pages(f'{base}/comments?per_page=100'),
        lambda: pages(f'{base}/reviews?per_page=100'),
        lambda: pages(f'repos/{a.repo}/issues/{a.number}/comments?per_page=100'),
        lambda: json.loads(gh('pr', 'view', str(a.number), '-R', a.repo, '--json', 'closingIssuesReferences')))
    wanted = [(f"{v['repository']['owner']['login']}/{v['repository']['name']}", str(v['number']))
              for v in linked['closingIssuesReferences']]
    wanted = list(dict.fromkeys(wanted + closing(pr['body'] or '', a.repo)))
    issues = [{'number': f'{where}#{n}', 'title': issue['title'], 'body': issue['body']} for (where, n), issue in
              zip(wanted, together(*(lambda w=w, n=n: api(f'repos/{w}/issues/{n}', ok=True) for w, n in wanted))) if issue]
    runs = api(f"repos/{a.repo}/commits/{pr['head']['sha']}/check-runs?per_page=100", ok=True) or {'check_runs': []}
    pull = {
        'repo': a.repo, 'number': a.number, 'title': pr['title'], 'body': pr['body'], 'state': pr['state'],
        'draft': pr['draft'], 'author': pr['user']['login'], 'mine': pr['user']['login'] == me,
        'source': (pr['head']['repo'] or {}).get('full_name'), 'fork': (pr['head']['repo'] or {}).get('full_name') != a.repo,
        'base': pr['base']['ref'], 'base_sha': pr['base']['sha'], 'branch': pr['head']['ref'], 'head': pr['head']['sha'],
        'labels': [v['name'] for v in pr['labels']], 'last_review': last_review(reviews, me), 'me': me, 'issues': issues,
        'checks': [{'name': c['name'], 'result': c['conclusion'] or c['status']} for c in runs['check_runs']],
        'talk': [{'by': (c['user'] or {}).get('login'), 'body': c['body']} for c in talk + reviews if c['body']],
        'comments': [{'id': c['id'], 'by': (c['user'] or {}).get('login'), 'path': c['path'], 'line': c.get('line'),
                      'body': c['body'], 'reply_to': c.get('in_reply_to_id')} for c in comments],
        'files': [{k: f.get(k) for k in ('filename', 'status', 'additions', 'deletions', 'changes', 'patch', 'previous_filename')}
                  for f in files],
    }
    folder.mkdir(parents=True, exist_ok=True)

    def write(name, text):
        (folder / name).write_text(text, encoding='utf-8', newline='\n')
    show = lambda rows: '\n\n'.join(f"=== {f['filename']} ({f['status']}, +{f['additions']} -{f['deletions']})\n"
                                    + (numbered(f['patch']) if f.get('patch') else 'No diff shown by GitHub') for f in rows)
    write('pull.json', json.dumps(pull, indent=1, ensure_ascii=False))
    write('diff.txt', show(pull['files']) + '\n')
    if pull['last_review'] and pull['last_review'] != pull['head']:
        since = api(f"repos/{a.repo}/compare/{pull['last_review']}...{pull['head']}", ok=True)
        if since and since['status'] == 'ahead':
            write('since.txt', show(since['files']) + '\n')
            print('Reviewed before: since.txt has what changed after that')
        else:
            print('Reviewed before, but the branch was rewritten: read the whole diff again')
    elif pull['last_review']:
        print('Reviewed before, and no commit came in since then')
    write('review.json', json.dumps({
        'event': 'COMMENT', 'verdict': '', 'summary': '', 'walkthrough': [{'files': [], 'change': ''}],
        'criteria': [{'text': t, 'state': '', 'proof': ''} for t in criteria_of(pull)],
        'checks': [{'name': c['name'], 'state': check_state(c['result']), 'note': f"GitHub: {c['result']}"} for c in pull['checks']],
        'earlier': [{**v, 'state': '', 'proof': ''} for v in earlier(pull)], 'findings': []}, indent=1, ensure_ascii=False))
    print(f"#{a.number} {pr['title']}\nby {pull['author']}{' (you)' if pull['mine'] else ''}, "
          f"{'from a fork, ' if pull['fork'] else ''}{pr['state']}{', draft' if pr['draft'] else ''}, "
          f"{len(files)} files, +{pr['additions']} -{pr['deletions']}, {len(issues)} linked issue(s), {len(comments)} line comment(s)")
    if len(files) < pr['changed_files']:
        print(f"LOOK GitHub gave {len(files)} of {pr['changed_files']} files. Read the rest in a checkout")
    print('OK', folder)


def load(path):
    path = Path(path)
    if path.is_dir():
        path = path / 'review.json'
    if path.suffix == '.json':
        return 'review', json.loads(path.read_text(encoding='utf-8')), json.loads((path.parent / 'pull.json').read_text(encoding='utf-8'))
    return ('draft', *read_draft(path))


def online(head, text, bad, look):
    repo, kind = head['repo'], head['kind']
    names = {v['name'] for v in pages(f'repos/{repo}/labels?per_page=100')}
    for key in ('labels', 'add-labels', 'remove-labels'):
        missing = [v for v in listed(head.get(key)) if v not in names]
        if missing:
            bad.append(f'{repo} has no label {", ".join(missing)}: run labels first')
    if kind in ISSUES:
        for v in similar(repo, head['title'], head.get('number')):
            look.append(f"Similar: #{v['number']} {v['state']} {v['title']}. Read it: is this the same?")
    if kind == 'pr':
        default = api(f'repos/{repo}')['default_branch']
        base = head.get('base') or (api(f"repos/{repo}/pulls/{head['number']}")['base']['ref'] if head.get('number') else default)
        if base != default and re.search(r'(?i)\b(clos|fix|resolv)e[sd]? #\d', text):
            look.append(f'Closes ... only works for the default branch ({default}), and this goes into {base}')
    if kind == 'pr' and not head.get('number'):
        branch = head.get('head', '')
        owner, _, name = branch.rpartition(':')
        source = f"{owner}/{repo.split('/')[1]}" if owner else repo
        there = api(f'repos/{source}/branches/{name}', ok=True) if name else None
        if not there:
            bad.append(f'head: the branch "{branch}" is not on GitHub. Push it first')
            return
        local = subprocess.run(['git', 'rev-parse', '--verify', '-q', name], capture_output=True, text=True).stdout.strip()
        if local and local != there['commit']['sha']:
            look.append('Your local branch and the one on GitHub differ. Did you push everything?')
        rows = json.loads(gh('pr', 'list', '-R', repo, '--head', name, '--json', 'number,headRepositoryOwner'))
        want = owner or repo.split('/')[0]
        for v in rows:
            if v['headRepositoryOwner']['login'].lower() == want.lower():
                bad.append(f"#{v['number']} is already open for this branch: put number: {v['number']} in the head to change it")


def cmd_check(a):
    what, first, second = load(a.file)
    if what == 'review':
        bad, look = check_review(first, second)
        far = sorted({f['path'] for f in first['findings'] if f.get('path')} - {f['filename'] for f in second['files']})
        if far and not a.offline:
            there = together(*(lambda n=n: api(f"repos/{second['repo']}/contents/{n}?ref={second['head']}", ok=True) for n in far))
            bad += [f'There is no file {n}' for n, found in zip(far, there) if found is None]
        if not bad:
            body, comments = render_review(first, second)
            for c in comments:
                body += f"\n---\n{c['path']}:{c['line']}\n\n{c['body']}\n"
            out = Path(a.file) if Path(a.file).is_dir() else Path(a.file).parent
            (out / 'preview.md').write_text(body, encoding='utf-8', newline='\n')
            print('Preview:', out / 'preview.md')
    else:
        bad, look = check_draft(first, second)
        if not bad and not a.offline:
            online(first, second, bad, look)
    if not say(bad, look):
        raise Refused('Not ready')
    print('OK ready')


def same(a, b):
    return a.replace('\r', '').strip() == b.replace('\r', '').strip()


def post_review(review, pull, yes):
    body, comments = render_review(review, pull)
    print(f"Review for {pull['repo']}#{pull['number']}: {review['event']}, {len(comments)} line comment(s)")
    if not yes:
        print(body + '\nNothing sent. Add --yes to post it')
        return
    base = f"repos/{pull['repo']}/pulls/{pull['number']}"
    # The branch knows a push at once, the pull request some seconds later
    now, branch = together(lambda: api(base), lambda: pull['source'] and api(
        f"repos/{pull['source']}/git/ref/heads/{pull['branch']}", ok=True))
    if now['head']['sha'] != pull['head'] or (branch and branch['object']['sha'] != pull['head']):
        raise Refused('New commits came in since you read it. Run pull again in a new folder')
    if now['state'] != 'open':
        raise Refused('The pull request is not open any more')
    sent = api(f'{base}/reviews', '-X', 'POST', body={
        'commit_id': pull['head'], 'event': review['event'], 'body': body, 'comments': comments})
    there = pages(f"{base}/reviews/{sent['id']}/comments?per_page=100")
    if len(there) != len(comments):
        raise Refused(f"{sent['html_url']}: {len(there)} of {len(comments)} line comments are there")
    print('OK', sent['html_url'])


def cmd_post(a):
    what, head, text = load(a.file)
    bad, look = check_review(head, text) if what == 'review' else check_draft(head, text)
    if what == 'draft' and not bad:
        online(head, text, bad, look)
    if not say(bad, look):
        raise Refused('Not ready')
    if what == 'review':
        return post_review(head, text, a.yes)
    repo, kind, number = head['repo'], head['kind'], head.get('number')
    seen = api(f'repos/{repo}')['visibility']
    thing = 'pull request' if kind == 'pr' else 'issue' if kind in ISSUES else f'{kind} comment on #{number}'
    print(f"{'Change' if number and (kind == 'pr' or kind in ISSUES) else 'New'} {thing} in {repo} ({seen})")
    if not a.yes:
        for key, value in head.items():
            if value and key not in ('kind', 'repo'):
                print(f'{key}: {value}')
        print(f'\n{text}\nNothing sent. Add --yes to post it')
        return
    if kind == 'pr' or kind in ISSUES:
        post_item(a.file, repo, kind, number, head, text)
    else:
        post_comment(repo, number, head, text)


def post_item(file, repo, kind, number, head, text):
    what = 'pr' if kind == 'pr' else 'issue'
    args = ['-R', repo, '--title', head['title'], '--body-file', '-']
    if number:
        before = api(f'repos/{repo}/issues/{number}')
        kept = Path(f'{file}.before.md')
        kept.write_text(f"{before['title']}\n\n{before['body'] or ''}", encoding='utf-8', newline='\n')
        print('Old text kept in', kept)
        groups = tuple(v.split(': ')[0] + ': ' for v in listed(head.get('labels')) if ': ' in v and not v.startswith('area'))
        old = [v['name'] for v in before['labels'] if groups and v['name'].startswith(groups)
               and v['name'] not in listed(head.get('labels'))]
        for name in listed(head.get('labels')):
            args += ['--add-label', name]
        for name in old:
            args += ['--remove-label', name]
        for key, flag in (('assignee', '--add-assignee'), ('milestone', '--milestone'), ('reviewer', '--add-reviewer'),
                          ('base', '--base'), ('parent', '--parent'), ('blocked-by', '--add-blocked-by')):
            if head.get(key):
                args += [flag, head[key]]
        gh(what, 'edit', number, *args, stdin=text)
        if what == 'pr' and head.get('draft') in ('yes', 'no'):
            gh('pr', 'ready', number, '-R', repo, *(['--undo'] if head['draft'] == 'yes' else []))
    else:
        for name in listed(head.get('labels')):
            args += ['--label', name]
        for key in ('assignee', 'milestone', 'parent', 'blocked-by', 'reviewer', 'base', 'head'):
            if head.get(key):
                args += [f'--{key}', head[key]]
        if head.get('draft') == 'yes':
            args.append('--draft')
        number = gh(what, 'create', *args, stdin=text).strip().split('/')[-1]
    if what == 'pr':
        lines = api(f'repos/{repo}/pulls/{number}')
        count = lines['additions'] + lines['deletions']
        size = 'size: ' + next((n for top, n in ((10, 'XS'), (100, 'S'), (400, 'M'), (1000, 'L')) if count < top), 'XL')
        old = [v['name'] for v in lines['labels'] if v['name'].startswith('size: ') and v['name'] != size]
        more = [x for name in old for x in ('--remove-label', name)]
        if gh('pr', 'edit', number, '-R', repo, '--add-label', size, *more, ok=True) is None:
            print(f'LOOK {repo} has no label "{size}": run labels')
    now = api(f'repos/{repo}/issues/{number}')
    missing = set(listed(head.get('labels'))) - {v['name'] for v in now['labels']}
    if now['title'] != head['title'] or not same(now['body'] or '', text) or missing:
        raise Refused(f"{now['html_url']} is there, but differs from the draft (labels missing: {missing or 'none'})")
    print('OK', now['html_url'])


def post_comment(repo, number, head, text):
    base = f'repos/{repo}/issues'
    if head['kind'] == 'reply':
        first = api(f"repos/{repo}/pulls/comments/{head['thread']}")
        if not first['pull_request_url'].endswith(f'/{number}') or first.get('in_reply_to_id'):
            raise Refused('thread: not the first comment of a thread on this pull request')
        for old in pages(f'repos/{repo}/pulls/{number}/comments?per_page=100'):
            if old.get('in_reply_to_id') == first['id'] and same(old['body'], text):
                raise Refused(f"The same reply is already there: {old['html_url']}")
        sent = api(f"repos/{repo}/pulls/{number}/comments/{head['thread']}/replies", '-X', 'POST', body={'body': text})
    elif head.get('replace'):
        old = api(f"{base}/comments/{head['replace']}")
        if old['user']['login'] != api('user')['login'] or not old['issue_url'].endswith(f'/{number}'):
            raise Refused('replace: that comment is somebody else\'s, or on another issue')
        sent = api(f"{base}/comments/{head['replace']}", '-X', 'PATCH', body={'body': text})
    else:
        for old in pages(f'{base}/{number}/comments?per_page=100'):
            if same(old['body'] or '', text):
                raise Refused(f"The same comment is already there: {old['html_url']}")
        sent = api(f'{base}/{number}/comments', '-X', 'POST', body={'body': text})
    if not same(sent['body'], text):
        raise Refused(f"{sent['html_url']} differs from the draft")
    if listed(head.get('add-labels')):
        api(f'{base}/{number}/labels', '-X', 'POST', body={'labels': listed(head['add-labels'])})
    have = {v['name'] for v in api(f'{base}/{number}')['labels']}
    for name in listed(head.get('remove-labels')):
        if name in have:
            gh('api', '-X', 'DELETE', f"{base}/{number}/labels/{name.replace(' ', '%20')}")
    now = sorted(v['name'] for v in api(f'{base}/{number}')['labels'])
    if listed(head.get('add-labels')) or listed(head.get('remove-labels')):
        print('Labels now:', ', '.join(now))
    if head.get('close'):
        done = api(f'{base}/{number}', '-X', 'PATCH', body={'state': 'closed', 'state_reason': head['close'].replace(' ', '_')})
        if done['state'] != 'closed':
            raise Refused(f'#{number} is still open')
        print(f"Closed #{number} as {head['close']}")
    print('OK', sent['html_url'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)

    def add(name, run, *args):
        s = sub.add_parser(name)
        for flags, more in args:
            s.add_argument(*flags, **more)
        s.set_defaults(run=run)
    yes = (['--yes'], {'action': 'store_true'})
    add('repo', cmd_repo, (['repo'], {}))
    add('labels', cmd_labels, (['repo'], {}), (['--areas'], {}), (['--rename'], {'action': 'store_true'}), yes)
    add('scaffold', cmd_scaffold, (['dir'], {}))
    add('similar', cmd_similar, (['repo'], {}), (['words'], {}))
    add('new', cmd_new, (['kind'], {'choices': list(TEMPLATES)}), (['repo'], {}), (['file'], {}))
    add('load', cmd_load, (['repo'], {}), (['number'], {'type': int}), (['file'], {}))
    add('pull', cmd_pull, (['repo'], {}), (['number'], {'type': int}), (['dir'], {}))
    add('check', cmd_check, (['file'], {}), (['--offline'], {'action': 'store_true'}))
    add('post', cmd_post, (['file'], {}), yes)
    a = p.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        a.run(a)
    except (Refused, FileNotFoundError, json.JSONDecodeError, KeyError) as e:
        print('REFUSED', e if not isinstance(e, KeyError) else f'missing field {e}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
