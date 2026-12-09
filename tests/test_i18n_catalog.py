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
        self.assertEqual(t("Account credits: {n}", "fa", n=12), "موجودی اعتبار: 12")
        self.assertIn("موجودی اعتبار", t("Credits balance: {n}", "fa", n=12))

    def test_updated_copy_present(self):
        self.assertIn(
            "Choose vector layers, then profile them before checks.",
            FA,
        )
        self.assertEqual(
            t("Test connection", "fa"),
            "تست اتصال",
        )
        fa_privacy = t(
            "Nothing is sent over the network until you review the payload and allow it once. "
            "If you change the AI host, you must consent again.",
            "fa",
        )
        self.assertIn("رضایت", fa_privacy)


if __name__ == "__main__":
    unittest.main()
