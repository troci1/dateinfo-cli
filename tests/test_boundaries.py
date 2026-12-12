import unittest
from datetime import date

import dateinfo


class BoundaryTests(unittest.TestCase):
    def test_leap_day_iso_week(self):
        record = dateinfo.build_record(date(2024, 2, 29))
        self.assertEqual(record['iso_week'], 9)
        self.assertEqual(record['ordinal'], 60)

    def test_day_before_leap_day(self):
        record = dateinfo.build_record(date(2024, 2, 28))
        self.assertEqual(record['iso_week'], 9)
        self.assertEqual(record['ordinal'], 59)


if __name__ == '__main__':
    unittest.main()
