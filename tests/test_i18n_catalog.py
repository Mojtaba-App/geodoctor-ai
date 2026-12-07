# -*- coding: utf-8 -*-
"""Bilingual catalog + language whitelist (no QGIS runtime)."""

from __future__ import annotations

import unittest

from geodoctor.core.i18n import normalize_language, t
from geodoctor.i18n.catalog_fa import FA


class I18nTests(unittest.TestCase):
    def test_whitelist(self):
        self.assertEqual(normalize_language("fa"), "fa")
        self.assertEqual(normalize_language("EN"), "en")
        self.assertEqual(normalize_language("fa_IR"), "fa")
        self.assertIsNone(normalize_language("../etc"))
        self.assertIsNone(normalize_language("zh"))
        self.assertIsNone(normalize_language(""))

    def test_catalog_roundtrip(self):
        self.assertEqual(t("Settings", "en"), "Settings")
        self.assertEqual(t("Settings", "fa"), "تنظیمات")
        self.assertEqual(t("Back to workflow", "fa"), "بازگشت به جریان کار")
        self.assertIn("Settings", FA)
        self.assertEqual(t("Credits balance: {n}", "fa", n=12), "مانده اعتبار: 12")


if __name__ == "__main__":
    unittest.main()
