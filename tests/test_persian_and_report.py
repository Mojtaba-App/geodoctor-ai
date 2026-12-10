# -*- coding: utf-8 -*-
"""Persian cleanup + report escaping tests (no QGIS required for most)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geodoctor.core.persian import (  # noqa: E402
    cleanup_persian_text,
    validate_jalali_date,
)
from geodoctor.core.models import CHECK_FAIL, CHECK_PASS, RuleResult  # noqa: E402
from geodoctor.report.builder import build_compliance_report  # noqa: E402
from geodoctor.report.csv_report import write_csv  # noqa: E402
from geodoctor.report.escape import csv_neutralize, html_escape  # noqa: E402
from geodoctor.report.html_report import render_html  # noqa: E402
from geodoctor.rules.model import Rule  # noqa: E402


class PersianTests(unittest.TestCase):
    def test_yeh_kaf_digits_zwnj(self):
        raw = " ك lev ي  ١٢٣  Ali\u200c\u200cReza  "
        cleaned = cleanup_persian_text(raw)
        self.assertIn("ک", cleaned)
        self.assertIn("ی", cleaned)
        self.assertIn("۱۲۳", cleaned)
        self.assertNotIn("\u200c\u200c", cleaned)

    def test_jalali_valid_and_invalid(self):
        ok, reason = validate_jalali_date("1402/12/29")
        self.assertTrue(ok)
        self.assertEqual(reason, "ok")
        bad, reason2 = validate_jalali_date("1402/12/31")
        self.assertFalse(bad)
        self.assertEqual(reason2, "day")
        bad2, reason3 = validate_jalali_date("not-a-date")
        self.assertFalse(bad2)
        self.assertEqual(reason3, "format")


class ReportEscapeTests(unittest.TestCase):
    def test_html_escape(self):
        self.assertEqual(html_escape("<script>"), "&lt;script&gt;")

    def test_csv_formula_injection(self):
        self.assertTrue(csv_neutralize("=CMD()").startswith("'"))
        self.assertTrue(csv_neutralize("+1+1").startswith("'"))
        self.assertEqual(csv_neutralize("safe"), "safe")

    def test_report_build_and_writers(self):
        rules = [
            Rule("r1", "invalid_geometry", True, "error", "L", source_clause="Geoms must be valid")
        ]
        results = [
            RuleResult("r1", "invalid_geometry", "id", "L", CHECK_PASS, [], "ok"),
            RuleResult(
                "r2",
                "duplicate_geometry",
                "id",
                "L",
                CHECK_FAIL,
                [],
                "dup",
            ),
        ]
        # attach fake finding-less fail still counts
        report = build_compliance_report(
            results,
            rules,
            plugin_version="0.5.0",
            qgis_version="3.40.15",
            datasets=[{"name": "L", "crs": "EPSG:32639"}],
        )
        self.assertEqual(report.score, 50.0)
        html = render_html(report, locale="fa")
        self.assertIn("&lt;", html_escape("<x>"))
        self.assertIn("گواهی رسمی نیست", html)
        self.assertIn("EPSG:32639", html)
        self.assertIn('dir="rtl"', html)
        self.assertIn("لایه", html)
        self.assertIn("قبول", html)
        self.assertIn("هندسه نامعتبر", html)
        self.assertIn("هندسه تکراری", html)
        self.assertIn('<bdi dir="ltr">EPSG:32639</bdi>', html)
        en = render_html(report, locale="en")
        self.assertIn('dir="ltr"', en)
        self.assertIn(">Layer</th>", en)
        self.assertIn(">pass</bdi>", en)
        self.assertIn("invalid_geometry", en)
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = os.path.join(tmp, "r.csv")
            write_csv(csv_path, report)
            with open(csv_path, encoding="utf-8-sig") as handle:
                content = handle.read()
            self.assertIn("invalid_geometry", content)


if __name__ == "__main__":
    unittest.main()
