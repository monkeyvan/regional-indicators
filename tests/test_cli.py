import contextlib
import io
import json
import unittest
from unittest.mock import patch

from regional_indicators.cli import main

DATA = "region,period,indicator,value,unit\nA,2024-01,jobs,10,people\nA,2025-01,jobs,12,people\nB,2025-01,jobs,8,people\n"


class CliTests(unittest.TestCase):
    def test_json_filter(self):
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO(DATA)), contextlib.redirect_stdout(output):
            status = main(["-", "--format", "json", "--region", "A"])
        self.assertEqual(status, 0)
        rows = json.loads(output.getvalue())
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[-1]["percent"], "20.0000")

    def test_unknown_region(self):
        errors = io.StringIO()
        with patch("sys.stdin", io.StringIO(DATA)), contextlib.redirect_stderr(errors):
            status = main(["-", "--region", "missing"])
        self.assertEqual(status, 1)
        self.assertIn("no observations", errors.getvalue())

    def test_invalid_input(self):
        errors = io.StringIO()
        with patch("sys.stdin", io.StringIO("bad\n")), contextlib.redirect_stderr(errors):
            status = main(["-"])
        self.assertEqual(status, 1)
        self.assertIn("header", errors.getvalue())
