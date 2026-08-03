import unittest
from datetime import date, datetime
import pandas as pd

from app.util.prepocessor import parse_date, parse_year


class TestPrepocessor(unittest.TestCase):
    def test_parse_date(self):
        self.assertIsNone(parse_date(None))
        self.assertIsNone(parse_date(pd.NA))
        self.assertIsNone(parse_date(""))
        self.assertEqual(parse_date("2024-05-15"), date(2024, 5, 15))
        self.assertEqual(parse_date(date(2024, 5, 15)), date(2024, 5, 15))
        self.assertEqual(parse_date(datetime(2024, 5, 15, 10, 0)), date(2024, 5, 15))
        self.assertEqual(parse_date(pd.Timestamp("2024-05-15")), date(2024, 5, 15))

    def test_parse_year(self):
        self.assertEqual(parse_year(None), 0)
        self.assertEqual(parse_year(pd.NA), 0)
        self.assertEqual(parse_year(2024), 2024)
        self.assertEqual(parse_year("2024"), 2024)
        self.assertEqual(parse_year("2024.0"), 2024)
        self.assertEqual(parse_year(2024.0), 2024)
        self.assertEqual(parse_year("invalid"), 0)


if __name__ == "__main__":
    unittest.main()
