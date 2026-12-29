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
    head.update(repo='someone/thing', number='12')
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
        self.assertEqual(draft_errors('bug', lambda t: re.sub(r'## Technical Notes\n\n.*\n', '', t)), [])
        self.assertEqual(draft_errors('bug', lambda t: t + '\n```sh\n## not a heading\nif [[ X ]]; then\n```\n'), [])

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
        self.assertIn('Minor Suggestions (1)', body)
        self.assertIn('4 major, 1 trivial', body)
        self.assertIn('x \\| y', body)

    def test_an_old_finding_is_not_repeated(self):
        old = [{'path': 'a.py', 'body': work.heading(finding()) + '\n\nP.'}]
        body, comments = work.render_review(review(findings=[finding()]), pull(comments=old))
        self.assertEqual(comments, [])
        self.assertIn('not repeated', body)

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
        self.assertTrue(bad(review(findings=[finding(proof='')])))
        self.assertTrue(bad(review(findings=[finding(severity='huge')])))
        self.assertTrue(bad(review(findings=[finding(line=50, suggestion='x')])))
        self.assertTrue(bad(review(findings=[finding(line=2, side='LEFT', suggestion='x')])))


if __name__ == '__main__':
    unittest.main()
