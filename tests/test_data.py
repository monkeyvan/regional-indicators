import io
import unittest
from decimal import Decimal

from regional_indicators.data import read_observations

HEADER = "region,period,indicator,value,unit\n"


class DataTests(unittest.TestCase):
    def read(self, rows):
        return read_observations(io.StringIO(HEADER + rows))

    def test_parses_decimal_and_trims_fields(self):
        records = self.read(" North ,2025-01, wages ,12.30, index\n")
        self.assertEqual(records[0].region, "North")
        self.assertEqual(records[0].value, Decimal("12.30"))
        self.assertEqual(records[0].indicator, "wages")

    def test_reordered_header(self):
        records = read_observations(io.StringIO("unit,value,indicator,period,region\npeople,2,jobs,2025-01,A\n"))
        self.assertEqual(records[0].value, Decimal(2))

    def test_rejects_duplicate_observations(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.read("A,2025-01,jobs,2,people\nA,2025-01,jobs,3,people\n")

    def test_rejects_inconsistent_units(self):
        with self.assertRaisesRegex(ValueError, "unit"):
            self.read("A,2024-01,jobs,2,people\nB,2025-01,jobs,3,percent\n")

    def test_rejects_invalid_months(self):
        for period in ("2025-00", "2025-13", "0000-01", "2025-1"):
            with self.subTest(period=period), self.assertRaises(ValueError):
                self.read(f"A,{period},jobs,2,people\n")

    def test_rejects_nonfinite_values(self):
        for value in ("NaN", "Infinity", "-Infinity", "not-a-number", "1e101"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.read(f"A,2025-01,jobs,{value},people\n")

    def test_rejects_missing_fields(self):
        for row in ("A,2025-01,jobs,2\n", "A,2025-01,jobs,,people\n", "A,2025-01,jobs,2,people,extra\n"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.read(row)

    def test_rejects_empty_dataset(self):
        with self.assertRaisesRegex(ValueError, "no observations"):
            self.read("")

    def test_rejects_duplicate_header(self):
        with self.assertRaisesRegex(ValueError, "header"):
            read_observations(io.StringIO("region,period,indicator,value,value\n"))
