"""python -m unittest, in this folder. No internet, nothing is sent."""
import contextlib
import io
import re
import tempfile
import types
import unittest
from pathlib import Path

import work

PATCH = '@@ -1,3 +1,4 @@ top\n one\n-two\n+TWO\n+more\n three\n@@ -10,2 +11,2 @@\n ten\n-old\n+new\n\\ No newline at end of file'


def filled(kind):
    """A template with every place filled in, as an agent would do it."""
    head, text = work.read_draft(work.TEMPLATES[kind])
    text = re.sub(r'(?m) <!-- optional -->$', '', text)
    text = text.replace('[[Closes #12. Without an issue: "No issue:" and why]]', 'Closes #12')
    text = re.sub(r'\[\[.*?\]\]', 'the queue keeps every message after a restart', text)
    if kind == 'reply':
        text = 'Fixed in abc1234. The limit is right now.'
    head.update(repo='someone/thing', number='12', thread='7')
    if kind in work.ISSUES or kind == 'pr':
        word = {'feature': 'feat', 'bug': 'fix', 'task': 'chore', 'research': 'research', 'pr': 'fix'}[kind]
        head['title'] = f'{word}(queue): keep messages after a restart'
        head['labels'] = f'{work.TYPES[word]}, priority: high, status: ready'
        text = text.replace('## Breaking Change\n\nthe queue keeps every message after a restart\n\n', '')
    return head, text


def draft_errors(kind, change=None, **head_changes):
    head, text = filled(kind)
    head.update(head_changes)
    return work.check_draft(head, change(text) if change else text)[0]


def review(**more):
    base = dict(event='COMMENT', summary='Good.', walkthrough=[{'files': ['a.py'], 'change': 'x | y'}],
                criteria=[], checks=[], findings=[])
    return {**base, **more}


def finding(**more):
    return {**dict(path='a.py', line=2, severity='major', category='correctness', title='Two is lost',
                   problem='P.', fix='F.', proof='Ran it.'), **more}


def pull(**more):
    return {**dict(repo='a/b', number=1, head='abcdef123456', mine=False, comments=[],
                   files=[{'filename': 'a.py', 'patch': PATCH, 'changes': 4}]), **more}


class Drafts(unittest.TestCase):
    def test_every_filled_scaffold_passes(self):
        for kind in work.TEMPLATES:
            with self.subTest(kind):
                self.assertEqual(draft_errors(kind), [])

    def test_every_empty_scaffold_is_refused(self):
        for kind in work.TEMPLATES:
            with self.subTest(kind):
                self.assertTrue(work.check_draft(*work.read_draft(work.TEMPLATES[kind]))[0])

    def test_every_open_place_of_a_scaffold_is_noticed(self):
        for kind, path in work.TEMPLATES.items():
            with self.subTest(kind):
                text = path.read_text(encoding='utf-8')
                self.assertNotIn('[[', re.sub(r'\[\[[A-Z][^\]]*\]\]', '', text))

    def test_templates_for_people(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            work.cmd_scaffold(types.SimpleNamespace(dir=folder))
            texts = [p.read_text(encoding='utf-8') for p in Path(folder).rglob('*.md')]
        self.assertEqual(len(texts), 5)
        for text in texts:
            self.assertNotIn('[[', text)
            self.assertNotIn('[x]', text)
            self.assertNotRegex(text, r'#\d')
            self.assertIn('Optional: take it out', text)

    def test_titles(self):
        good = ['feat: add a pause button', 'fix(queue)!: keep messages after a restart', 'docs: embed the first film']
        poor = ['Fix the queue now', 'fix(queue): Keep the messages', 'fix: fixed the queue bug', 'fix: adds a new test',
                'fix: keep all messages.', 'chore: update stuff in queue', 'fix: queue', 'fix: keep ' + 'long ' * 20 + 'x',
                'feature: add a pause button']
        for title in good + poor:
            with self.subTest(title):
                bad = []
                work.check_title(title, bad)
                self.assertEqual(bool(bad), title in poor, bad)

    def test_and_is_asked_about_on_issues_only(self):
        for kind, asked in (('bug', True), ('pr', False)):
            head, text = filled(kind)
            head['title'] = 'fix(queue): keep and sort all messages'
            self.assertEqual(any('says "and"' in v for v in work.check_draft(head, text)[1]), asked)

    def test_labels(self):
        self.assertTrue(draft_errors('bug', labels='type: bug, status: ready'))
        self.assertTrue(draft_errors('bug', labels='type: feature, priority: low, status: ready'))
        self.assertTrue(draft_errors('bug', labels='type: bug, type: docs, priority: low, status: ready'))
        self.assertTrue(draft_errors('pr', labels='type: bug, breaking change'))
        self.assertTrue(draft_errors('pr', title='fix(queue)!: keep messages after a restart', labels='type: bug, breaking change'))

    def test_sections(self):
        self.assertTrue(draft_errors('bug', lambda t: t.replace('### Why It Is Important', '### Reasons')))
        self.assertTrue(draft_errors('bug', lambda t: t.replace('## Environment\n', '## Environment\n## Extra\n')))
        self.assertTrue(draft_errors('bug', lambda t: re.sub(r'## Environment\n\n.*\n', '## Environment\n\n', t)))
        self.assertEqual(draft_errors('bug', lambda t: re.sub(r'## Related\n\n.*\n', '', t)), [])
        self.assertEqual(draft_errors('bug', lambda t: t + '\n```sh\n## not a heading\nif [[ X ]]; then\n```\n'), [])

    def test_implementation_notes(self):
        swap = lambda field, words: lambda t: re.sub(rf'(\*\*{field}:\*\*).*', rf'\1 {words}', t)
        for kind in ('feature', 'bug', 'task'):
            with self.subTest(kind):
                self.assertTrue(draft_errors(kind, swap('Start here', '')))
                self.assertTrue(draft_errors(kind, lambda t: t.replace('**Check with:**', 'Check with:')))
                self.assertTrue(draft_errors(kind, swap('Check with', 'Not known')))
                labels = filled(kind)[0]['labels'].replace('ready', 'triage')
                self.assertEqual(draft_errors(kind, swap('Check with', 'Not known'), labels=labels), [])
        self.assertEqual(draft_errors('bug', swap('Cause', 'Not known')), [])
        self.assertEqual(draft_errors('bug', swap('Check with', '\\n\\n```sh\\npytest\\n```')), [])

    def test_replies(self):
        for text in ('Not changed: the caller checks it, line 4.', 'Follow-up: #45, another part.', 'Answer: yes, on purpose.',
                     'Confirmed: the old mistake makes a test fail.', 'Still open: line 9 does the same.'):
            self.assertEqual(draft_errors('reply', lambda t: text), [])
        for text in ('Fixed.', 'Thanks!', 'Fixed in the last commit'):
            self.assertTrue(draft_errors('reply', lambda t: text))

    def test_criteria(self):
        add = lambda line: lambda t: t.replace('## Acceptance Criteria\n', '## Acceptance Criteria\n\n' + line + '\n')
        self.assertTrue(draft_errors('bug', add('- [ ] The whole queue works as expected')))
        self.assertTrue(draft_errors('bug', add('- [x] The queue keeps every message')))
        self.assertTrue(draft_errors('pr', add('- [x] The queue keeps every message')))
        self.assertTrue(draft_errors('pr', add('- [ ] The queue keeps every message')))
        self.assertEqual(draft_errors('pr', add('- [ ] The queue keeps every message. Open: needs a server')), [])
        self.assertEqual(draft_errors('pr', add('- [ ] The queue keeps every message. Failed: two of ten were lost')), [])

    def test_private_things_are_refused(self):
        for text in ('C:\\Users\\sam\\x', '/home/sam/x', 'ghp_' + 'a' * 36, 'sk-ant-' + 'b' * 30, 'sam@mail.com',
                     'postgres://u:pw@host/db', 'AKIA' + 'A' * 16, '```\nC:/Users/sam/x\n```'):
            with self.subTest(text):
                self.assertTrue(draft_errors('update', lambda t: t + text))
        for text in ('/home/user/x', 'a@example.com', 'src/home/page', 'https://x.org/a:b', 'users/list', '1+me@users.noreply.github.com'):
            with self.subTest(text):
                self.assertEqual(draft_errors('update', lambda t: t + text), [])

    def test_mentions_are_pointed_out(self):
        head, text = filled('update')
        self.assertTrue(work.check_draft(head, text + '@sam')[1])
        self.assertFalse(work.check_draft(head, text + '`@sam` a/@b')[1])

    def test_house_style_keeps_the_safety_checks(self):
        head, _ = filled('bug')
        head.update(style='house', title='Queue broken')
        self.assertEqual(work.check_draft(head, 'Their own form')[0], [])
        self.assertTrue(work.check_draft(head, 'ghp_' + 'a' * 36)[0])


class Reviews(unittest.TestCase):
    def test_lines_of_a_diff(self):
        lines = work.anchors(PATCH)
        self.assertEqual({k: v for k, v in lines.items() if k[0] == 'RIGHT'},
                         {('RIGHT', 1): 1, ('RIGHT', 2): 1, ('RIGHT', 3): 1, ('RIGHT', 4): 1, ('RIGHT', 11): 2, ('RIGHT', 12): 2})
        self.assertEqual({n for side, n in lines if side == 'LEFT'}, {1, 2, 3, 10, 11})
        self.assertIn('R    3 +more', work.numbered(PATCH))
        self.assertIn('L   11 -old', work.numbered(PATCH))

    def test_where_a_finding_goes(self):
        found = [finding(), finding(line=50, title='Far'), finding(severity='trivial', title='Name'),
                 finding(start_line=3, line=11, title='Across'), finding(start_line=2, line=3, title='Range')]
        body, comments = work.render_review(review(findings=found), pull())
        self.assertEqual([(c.get('start_line'), c['line']) for c in comments], [(None, 2), (2, 3)])
        self.assertIn('Findings Outside the Diff', body)
        self.assertIn('Small Suggestions (1)', body)
        self.assertIn('4 major, 1 trivial', body)
        self.assertIn('x \\| y', body)

    def test_earlier_findings(self):
        for first in (work.heading(finding()), '**Major | Functional Correctness: Two is lost**'):
            p = pull(comments=[{'id': 5, 'path': 'a.py', 'body': first + '\r\n\r\nP.'},
                               {'id': 6, 'path': 'a.py', 'body': 'Fixed in abc1234.', 'reply_to': 5},
                               {'id': 7, 'path': 'a.py', 'body': first, 'by': 'somebody'}])
            told = lambda state: [{**v, 'state': state, 'proof': 'Ran it'} for v in work.earlier(p)]
            self.assertEqual([v['id'] for v in work.earlier(p)], [5])
            self.assertTrue(work.check_review(review(), p)[0])
            self.assertEqual(work.check_review(review(earlier=told('fixed'), verdict='No Objections'), p)[0], [])
            self.assertTrue(work.check_review(review(earlier=told('still open'), verdict='No Objections'), p)[0])
            still = review(earlier=told('still open'), verdict='Changes Requested', findings=[finding()])
            self.assertEqual(work.check_review(still, p)[0], [])
            body, comments = work.render_review(still, p)
            self.assertEqual(comments, [])
            self.assertIn('**Blocks merging:** 1 earlier finding(s)', body)
            self.assertIn('| Two is lost | Still open | Ran it |', body)
            # The mistake came back after it was fixed: say it again
            self.assertEqual(len(work.render_review(review(earlier=told('fixed'), findings=[finding()]), p)[1]), 1)

    def test_a_reply_is_not_a_review(self):
        one = lambda commit, body, state='COMMENTED', who='me': {'commit_id': commit, 'body': body, 'state': state, 'user': {'login': who}}
        rows = [one('a', 'Text'), one('b', ''), one('c', 'Text', who='you'), one('d', 'Text', 'PENDING')]
        self.assertEqual(work.last_review(rows, 'me'), 'a')
        self.assertEqual(work.last_review(rows + [one('e', '', 'APPROVED')], 'me'), 'e')
        self.assertIsNone(work.last_review([], 'me'))

    def test_a_suggestion_with_a_fence_inside(self):
        text = work.comment_body(finding(suggestion='```\nx\n```'), True)
        self.assertIn('````suggestion\n```\nx\n```\n````', text)

    def test_every_criterion_needs_a_result(self):
        body = '## Acceptance Criteria\r\n\r\n- [ ] One thing\r\n- [x] Two things. Proof: `t`\r\n\r\n## Next'
        self.assertEqual(work.criteria_of(pull(body=body)), ['One thing', 'Two things'])
        self.assertEqual(work.criteria_of(pull(body=body, issues=[{'body': '## Acceptance Criteria\n- [ ] Mine'}])), ['Mine'])
        done = [{'text': 'One thing', 'state': 'met', 'proof': 'x'}]
        self.assertTrue(work.check_review(review(criteria=done), pull(body=body))[0])
        self.assertEqual(work.check_review(review(criteria=done + [{**done[0], 'text': 'Two things'}]), pull(body=body))[0], [])

    def test_suggestions(self):
        check = lambda *found: work.check_review(review(verdict='Changes Requested', findings=list(found)), pull())
        self.assertEqual(check(finding(suggestion='x')), ([], []))
        self.assertTrue(check(finding(suggestion='  x'))[1])
        self.assertTrue(check(finding(suggestion='x'), finding(title='B', start_line=2, line=3, suggestion='y'))[0])
        self.assertIn('```suggestion\n```', work.comment_body(finding(suggestion=''), True))

    def test_issues_named_in_the_text(self):
        self.assertEqual(work.closing('Closes #3, fixes o/r#4. Part of #5, see #6 `closes #7`', 'a/b'),
                         [('a/b', '3'), ('o/r', '4'), ('a/b', '5')])

    def test_verdict_in_words(self):
        bad = lambda r, **p: work.check_review(r, pull(**p))[0]
        unmet = [{'text': 'x', 'state': 'not met', 'proof': 'y'}]
        self.assertEqual(bad(review(verdict='No Objections')), [])
        self.assertTrue(bad(review(verdict='No Objections', criteria=unmet)))
        self.assertTrue(bad(review(verdict='No Objections', findings=[finding()])))
        self.assertTrue(bad(review(verdict='Changes Requested')))
        self.assertTrue(bad(review(verdict='Looks good')))

    def test_checks_of_github_are_named(self):
        bad = lambda *checks: work.check_review(review(checks=list(checks), verdict='Changes Requested'),
                                                pull(checks=[{'name': 'ci', 'result': 'failure'}]))[0]
        self.assertTrue(bad())
        self.assertTrue(bad({'name': 'ci', 'state': 'passed', 'note': 'x'}))
        self.assertEqual(bad({'name': 'ci', 'state': 'failed', 'note': 'x'}), [])

    def test_what_blocks_is_said(self):
        found = [finding(), finding(severity='minor', title='B'), {**finding(severity='question', title='C'), 'fix': ''}]
        r = review(findings=found, criteria=[{'text': 'x', 'state': 'not met', 'proof': 'y'}], verdict='Changes Requested')
        self.assertEqual(work.check_review(r, pull())[0], [])
        body, comments = work.render_review(r, pull())
        self.assertIn('**Blocks merging:** 1 finding(s), 1 unmet criteria', body)
        self.assertEqual([c['body'].split(' |')[0] for c in comments],
                         ['**Major · Blocking', '**Minor · Non-blocking', '**Question · Non-blocking'])
        self.assertNotIn('**Fix:**', comments[2]['body'])
        self.assertIn('**Blocks merging:** nothing', work.render_review(review(), pull())[0])

    def test_verdict_follows_the_findings(self):
        bad = lambda r, **p: work.check_review(r, pull(**p))[0]
        self.assertEqual(bad(review(event='APPROVE')), [])
        self.assertTrue(bad(review(event='APPROVE', findings=[finding()])))
        self.assertTrue(bad(review(event='APPROVE', criteria=[{'text': 'x', 'state': 'unclear', 'proof': 'y'}])))
        self.assertTrue(bad(review(event='APPROVE', checks=[{'name': 'x', 'state': 'failed', 'note': 'y'}])))
        self.assertTrue(bad(review(event='REQUEST_CHANGES', findings=[finding(severity='minor')])))
        self.assertEqual(bad(review(event='REQUEST_CHANGES', findings=[finding()])), [])
        self.assertTrue(bad(review(findings=[finding()])))
        self.assertEqual(bad(review(findings=[finding()], verdict='Changes Requested')), [])
        self.assertTrue(bad(review(event='APPROVE'), mine=True))

    def test_what_is_missing_is_refused(self):
        bad = lambda r: work.check_review(r, pull())[0]
        self.assertTrue(bad(review(walkthrough=[])))
        self.assertTrue(bad(review(walkthrough=[{'files': ['a.py'], 'change': ''}])))
        self.assertTrue(bad(review(walkthrough=[{'files': ['a.py', 'a.py'], 'change': 'x'}])))
        self.assertTrue(bad(review(findings=[finding(severity='trivial', title=str(n)) for n in range(6)])))
        self.assertTrue(bad(review(findings=[finding(proof='')])))
        self.assertTrue(bad(review(findings=[finding(severity='huge')])))
        self.assertTrue(bad(review(findings=[finding(line=50, suggestion='x')])))
        self.assertTrue(bad(review(findings=[finding(line=2, side='LEFT', suggestion='x')])))


if __name__ == '__main__':
    unittest.main()
