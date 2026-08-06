import argparse
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import dateinfo
import store


class ParseDateTests(unittest.TestCase):
    def test_valid_date(self):
        self.assertEqual(dateinfo.parse_date('2024-02-29'), date(2024, 2, 29))

    def test_invalid_date(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            dateinfo.parse_date('2024-02-30')


class ParseSpanTests(unittest.TestCase):
    def test_valid_span(self):
        self.assertEqual(dateinfo.parse_span('7'), 7)

    def test_rejects_zero(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            dateinfo.parse_span('0')

    def test_rejects_large_span(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            dateinfo.parse_span('4000')


class RecordTests(unittest.TestCase):
    def test_leap_day(self):
        record = dateinfo.build_record(date(2024, 2, 29))
        self.assertEqual(record['weekday'], 'Thursday')
        self.assertEqual(record['iso_week'], 9)
        self.assertEqual(record['ordinal'], 60)
        self.assertFalse(record['is_weekend'])

    def test_sunday_is_weekend(self):
        record = dateinfo.build_record(date(2024, 3, 3))
        self.assertTrue(record['is_weekend'])
        self.assertEqual(record['iso_weekday'], 7)


class RangeTests(unittest.TestCase):
    def test_iter_dates_includes_start(self):
        days = list(dateinfo.iter_dates(date(2024, 2, 29), 3))
        self.assertEqual([day.isoformat() for day in days], ['2024-02-29', '2024-03-01', '2024-03-02'])

    def test_single_day(self):
        days = list(dateinfo.iter_dates(date(2024, 1, 1), 1))
        self.assertEqual(len(days), 1)


class FormatTests(unittest.TestCase):
    def test_text_contains_iso_week(self):
        record = dateinfo.build_record(date(2024, 2, 29))
        self.assertIn('ISO 2024-W09', dateinfo.format_text(record))

    def test_json_output_round_trips(self):
        record = dateinfo.build_record(date(2024, 2, 29))
        loaded = json.loads(json.dumps(record))
        self.assertEqual(loaded['date'], '2024-02-29')


class CliTests(unittest.TestCase):
    def test_run_prints_two_lines(self):
        out = StringIO()
        with redirect_stdout(out):
            code = dateinfo.run(['2024-02-29', '--range', '2', '--json'])
        self.assertEqual(code, 0)
        lines = out.getvalue().strip().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[0])['date'], '2024-02-29')

    def test_db_flag_writes_history(self):
        out = StringIO()
        err = StringIO()
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / 'history.sqlite'
            with redirect_stdout(out), redirect_stderr(err):
                code = dateinfo.run(['2024-02-29', '--range', '2', '--db', str(db_path)])
            self.assertEqual(code, 0)
            self.assertEqual(store.count_records(db_path), 2)
            self.assertIn('saved 2 records', err.getvalue())
