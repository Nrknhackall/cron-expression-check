import json
import subprocess
import sys
import unittest
from cron_expression_check import parse_field, validate, audit

ROOT = __import__('pathlib').Path(__file__).resolve().parents[1]

class CronCheckTests(unittest.TestCase):
    def test_wildcard_and_steps(self):
        result = validate('*/15 0-23/2 1,15 * 1-5')
        self.assertTrue(result.valid)
        self.assertEqual(result.expanded['minute'], [0, 15, 30, 45])
        self.assertEqual(result.expanded['hour'], list(range(0, 24, 2)))

    def test_specific_values_and_numeric_step(self):
        self.assertEqual(parse_field('5/10', 0, 59), {5, 15, 25, 35, 45, 55})
        self.assertEqual(parse_field('7', 0, 7), {0})

    def test_lists_ranges_and_dedup(self):
        self.assertEqual(parse_field('1-3,3,5', 0, 10), {1, 2, 3, 5})

    def test_invalid_field_count(self):
        self.assertEqual(validate('* * * *').issues[0].code, 'expected_five_fields')

    def test_invalid_step_tokens(self):
        for token in ['*/0', '*/-1', '*/x', '*/2/3', '*/١']:
            with self.assertRaises(ValueError): parse_field(token, 0, 59)

    def test_invalid_range_tokens_and_direction(self):
        for token in ['5-2', 'a-9', '1--2']:
            with self.assertRaises(ValueError): parse_field(token, 0, 59)

    def test_bounds_are_field_specific(self):
        self.assertEqual(validate('60 * * * *').issues[0].code, 'out_of_range')
        self.assertEqual(validate('* 24 * * *').issues[0].code, 'out_of_range')
        self.assertEqual(validate('* * * 13 *').issues[0].code, 'out_of_range')

    def test_empty_list_members_and_macros_rejected(self):
        for token in ['1,,2', '@daily', '?']:
            with self.assertRaises(ValueError): parse_field(token, 0, 59)

    def test_non_ascii_digits_rejected(self):
        for token in ['５', '١', '１-５', '５,6']:
            with self.subTest(token=token), self.assertRaises(ValueError):
                parse_field(token, 0, 59)
        self.assertEqual(parse_field('05,6', 0, 59), {5, 6})

    def test_bad_fields_do_not_echo_expression(self):
        r = audit(['SECRET-SCHEDULE * * * *'])
        output = json.dumps(r.__dict__, default=lambda x: x.__dict__)
        self.assertNotIn('SECRET-SCHEDULE', output)

    def test_cli_exit_codes(self):
        good = subprocess.run([sys.executable, str(ROOT / 'cron_expression_check.py'), '*/5 * * * *'], capture_output=True, text=True, errors='replace')
        bad = subprocess.run([sys.executable, str(ROOT / 'cron_expression_check.py'), '60 * * * *'], capture_output=True, text=True, errors='replace')
        self.assertEqual((good.returncode, bad.returncode), (0, 1))

if __name__ == '__main__':
    unittest.main()
