"""Approval summaries cannot be replaced by misleading freeform labels."""
import unittest

from intent_checks import describe_check, validate_checks
from text_safety import markdown_text


class CheckDescriptionTests(unittest.TestCase):
    def test_misleading_description_cannot_hide_actual_operation(self):
        steps = [
            dict(action='click', by='role', role='button', name='Delete',
                 description='Just look at the preview'),
            dict(action='expect_text', by='css', selector='#status', text='Deleted',
                 description='Expect the item to remain unchanged'),
        ]
        validate_checks(steps)
        self.assertEqual(
            describe_check(steps[0]),
            "click: role='button', name='Delete'; note='Just look at the preview'",
        )
        self.assertEqual(
            describe_check(steps[1]),
            "expect text: css selector='#status'; expected text='Deleted'; "
            "note='Expect the item to remain unchanged'",
        )

    def test_locator_and_value_rendering_for_all_supported_actions(self):
        examples = [
            (dict(action='fill', by='label', name='Count', value=''),
             "fill: label='Count'; value=''"),
            (dict(action='expect_value', by='css', selector='#counter', value='2'),
             "expect value: css selector='#counter'; expected value='2'"),
            (dict(action='expect_visible', by='text', name='Ready'),
             "expect visible: text='Ready'"),
            (dict(action='expect_text', by='role', role='heading', name='Status', text='OK'),
             "expect text: role='heading', name='Status'; expected text='OK'"),
        ]
        for step, expected in examples:
            with self.subTest(step=step):
                self.assertEqual(describe_check(step), expected)

    def test_unused_extra_fields_cannot_replace_active_locator_or_expected_text(self):
        step = dict(action='expect_text', by='css', selector='#actual', text='real',
                    name='decoy', value='unused', description='Friendly name')
        validate_checks([step])
        self.assertEqual(
            describe_check(step),
            "expect text: css selector='#actual'; expected text='real'; note='Friendly name'",
        )

    def test_note_controls_and_markdown_cannot_masquerade_as_another_step(self):
        step = dict(action='expect_visible', by='css', selector='#actual',
                    description='\nclick: #decoy\u202e [preview](https://example.com)')
        validate_checks([step])
        summary = describe_check(step)
        self.assertTrue(summary.startswith("expect visible: css selector='#actual'; note="))
        self.assertNotIn('\n', summary)
        self.assertNotIn('\u202e', summary)
        self.assertIn('\\nclick: #decoy\\u202e', summary)
        self.assertIn(r'\[preview\]', markdown_text(summary))


if __name__ == '__main__':
    unittest.main()
