import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import dateinfo
import store


class StoreTests(unittest.TestCase):
    def test_save_and_count(self):
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / 'history.sqlite'
            records = [dateinfo.build_record(date(2024, 2, 29)), dateinfo.build_record(date(2024, 3, 1))]
            saved = store.save_records(db_path, records)
            self.assertEqual(saved, 2)
            self.assertEqual(store.count_records(db_path), 2)

    def test_recent_records_newest_first(self):
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / 'history.sqlite'
            records = [dateinfo.build_record(date(2024, 2, 29)), dateinfo.build_record(date(2024, 3, 1))]
            store.save_records(db_path, records)
            recent = store.recent_records(db_path, limit=1)
            self.assertEqual(len(recent), 1)
            self.assertEqual(recent[0]['iso_date'], '2024-03-01')

    def test_empty_batch(self):
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / 'history.sqlite'
            self.assertEqual(store.save_records(db_path, []), 0)
            self.assertEqual(store.count_records(db_path), 0)

    def test_recent_limit_must_be_positive(self):
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / 'history.sqlite'
            with self.assertRaises(ValueError):
                store.recent_records(db_path, limit=0)
