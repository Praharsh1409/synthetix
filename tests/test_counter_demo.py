import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from browser_safety import empty_report, finish_report
import demo_counter as demo


def make_report(failed=False):
    result = empty_report()
    labels = [demo.describe_check(check) for check in demo.CHECKS]
    if failed:
        result['checks_passed'] = labels[:2]
        result['behavior_errors'] = [{'step': labels[2], 'details': 'Expected 1; actual 2.'}]
        result['checks_not_run'] = labels[3:]
    else:
        result['checks_passed'] = labels
    return finish_report(result)


class CounterDemoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / 'demo'
        self.assertEqual(self.cli('prepare'), 0)

    def cli(self, command, approve=False):
        args = [command, '--directory', str(self.folder)]
        if approve:
            args.append('--approve')
        with contextlib.redirect_stdout(io.StringIO()):
            return demo.main(args)

    def test_prepare_is_non_destructive_and_requires_review(self):
        draft = self.folder / demo.DRAFT_NAME
        before = draft.read_bytes()
        with patch.object(demo, 'check_intent') as browser:
            self.assertEqual(self.cli('check'), 2)
            self.assertEqual(self.cli('export'), 2)
            self.assertEqual(self.cli('prepare'), 2)
            browser.assert_not_called()
        self.assertEqual(draft.read_bytes(), before)
        self.assertEqual(list(self.folder.glob('report-*.json')), [])
        self.assertFalse((self.folder / demo.EXPORT_NAME).exists())

    def test_changed_plan_is_rejected_before_browser_execution(self):
        changed = demo.CHECKS[:1]
        (self.folder / demo.CHECKS_NAME).write_text(json.dumps(changed), encoding='utf-8')
        with patch.object(demo, 'check_intent') as browser:
            self.assertEqual(self.cli('check', approve=True), 2)
            browser.assert_not_called()

    def test_failure_and_manual_fix_preserve_same_plan_and_evidence(self):
        draft = self.folder / demo.DRAFT_NAME
        before = draft.read_bytes()
        self.assertIn(demo.BUG.encode(), before)
        with patch.object(demo, 'check_intent', side_effect=[make_report(True), make_report(), make_report()]) as browser:
            self.assertEqual(self.cli('check', approve=True), 1)
            self.assertEqual(draft.read_bytes(), before)
            self.assertFalse((self.folder / demo.EXPORT_NAME).exists())
            self.assertEqual(self.cli('export', approve=True), 2)
            updated = before.replace(demo.BUG.encode(), demo.FIX.encode(), 1)
            draft.write_bytes(updated)
            self.assertEqual(self.cli('check', approve=True), 0)
            self.assertEqual(self.cli('export', approve=True), 0)
            self.assertEqual(browser.call_count, 3)
            for call in browser.call_args_list:
                self.assertEqual(call.args[1], demo.CHECKS)
        reports = [json.loads(path.read_text(encoding='utf-8')) for path in self.folder.glob('report-*.json')]
        self.assertEqual(len(reports), 3)
        self.assertEqual(len({report['checks_sha256'] for report in reports}), 1)
        self.assertEqual(sum(report['selected_checks_verified'] for report in reports), 2)
        self.assertEqual({report['source_sha256'] for report in reports},
                         {hashlib.sha256(before).hexdigest(), hashlib.sha256(updated).hexdigest()})
        self.assertEqual((self.folder / demo.EXPORT_NAME).read_bytes(), updated)
        self.assertEqual(draft.read_bytes(), updated)
        self.assertEqual(self.cli('export', approve=True), 2)
        self.assertEqual((self.folder / demo.EXPORT_NAME).read_bytes(), updated)

    def test_incomplete_browser_evidence_never_exports(self):
        draft = self.folder / demo.DRAFT_NAME
        draft.write_bytes(demo.CORRECTED_SOURCE.encode())
        incomplete = make_report()
        incomplete['checks_passed'].pop()
        unfinished = make_report()
        unfinished['checks_not_run'] = ['One not run']
        execution = empty_report()
        execution['execution_errors'] = ['Browser missing']
        finish_report(execution)
        with patch.object(demo, 'check_intent', side_effect=[incomplete, unfinished, execution]):
            for _ in range(3):
                self.assertEqual(self.cli('export', approve=True), 2)
                self.assertFalse((self.folder / demo.EXPORT_NAME).exists())

    def test_change_during_browser_run_prevents_export(self):
        draft = self.folder / demo.DRAFT_NAME
        draft.write_bytes(demo.CORRECTED_SOURCE.encode())

        def change_source(*_):
            draft.write_bytes(demo.DEMO_SOURCE.encode())
            return make_report()

        with patch.object(demo, 'check_intent', side_effect=change_source):
            self.assertEqual(self.cli('export', approve=True), 2)
        self.assertFalse((self.folder / demo.EXPORT_NAME).exists())


    def test_real_offline_browser_walkthrough(self):
        """Run the actual bounded Chromium plan, not a simulated repair."""
        draft = self.folder / demo.DRAFT_NAME
        self.assertEqual(self.cli('check', approve=True), 1)
        failed = json.loads(next(self.folder.glob('report-*.json')).read_text(encoding='utf-8'))
        self.assertFalse(failed['selected_checks_verified'])
        self.assertEqual(failed['browser_report']['behavior_errors'][0]['step'],
                         demo.describe_check(demo.CHECKS[2]))
        self.assertEqual(failed['browser_report']['execution_errors'], [])
        source = draft.read_bytes().replace(demo.BUG.encode(), demo.FIX.encode(), 1)
        draft.write_bytes(source)
        self.assertEqual(self.cli('export', approve=True), 0)
        reports = [json.loads(path.read_text(encoding='utf-8'))
                   for path in self.folder.glob('report-*.json')]
        self.assertEqual(len(reports), 2)
        passed = next(report for report in reports if report['selected_checks_verified'])
        self.assertEqual(passed['checks_sha256'], failed['checks_sha256'])
        self.assertEqual(passed['browser_report']['checks_passed'],
                         [demo.describe_check(check) for check in demo.CHECKS])
        self.assertEqual((self.folder / demo.EXPORT_NAME).read_bytes(), source)
