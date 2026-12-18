import io
import json
import unittest
from decimal import Decimal

from regional_indicators.analysis import annual_changes
from regional_indicators.data import read_observations
from regional_indicators.output import write_changes


def changes(rows):
    stream = io.StringIO("region,period,indicator,value,unit\n" + rows)
    return annual_changes(read_observations(stream))


class AnalysisTests(unittest.TestCase):
    def test_year_over_year_uses_same_month(self):
        result = changes("A,2025-01,jobs,110,people\nA,2024-01,jobs,100,people\nA,2024-12,jobs,95,people\n")
        january = result[-1]
        self.assertEqual(january.previous, Decimal(100))
        self.assertEqual(january.difference, Decimal(10))
        self.assertEqual(january.percent, Decimal(10))
        self.assertEqual(january.status, "ok")

    def test_missing_base_does_not_use_other_region(self):
        result = changes("A,2024-01,jobs,100,people\nB,2025-01,jobs,110,people\n")
        self.assertEqual(result[-1].status, "missing_base")
        self.assertIsNone(result[-1].percent)

    def test_zero_base_keeps_difference(self):
        result = changes("A,2024-01,jobs,0,people\nA,2025-01,jobs,5,people\n")
        self.assertEqual(result[-1].difference, Decimal(5))
        self.assertIsNone(result[-1].percent)
        self.assertEqual(result[-1].status, "nonpositive_base")

    def test_negative_base_has_no_percent(self):
        result = changes("A,2024-01,balance,-5,units\nA,2025-01,balance,5,units\n")
        self.assertEqual(result[-1].difference, Decimal(10))
        self.assertEqual(result[-1].status, "nonpositive_base")

    def test_json_preserves_decimal_values(self):
        result = changes("A,2024-01,index,1,points\nA,2025-01,index,1.125,points\n")
        stream = io.StringIO()
        write_changes(result, stream, "json")
        rows = json.loads(stream.getvalue())
        self.assertEqual(rows[-1]["percent"], "12.5000")
        self.assertEqual(rows[-1]["value"], "1.125")
        self.assertIsNone(rows[0]["previous"])

    def test_csv_header_and_missing_values(self):
        result = changes("A,2025-01,jobs,1,people\n")
        stream = io.StringIO()
        write_changes(result, stream, "csv")
        self.assertEqual(stream.getvalue().splitlines()[0], "region,period,indicator,unit,value,previous,difference,percent,status")
        self.assertTrue(stream.getvalue().endswith(",,,missing_base\n"))
