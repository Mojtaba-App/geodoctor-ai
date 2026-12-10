# -*- coding: utf-8 -*-
"""Bilingual catalog + language whitelist (no QGIS runtime)."""

from __future__ import annotations

import unittest

from geodoctor.ai.prompt import ALLOWED_RULE_TYPES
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

    def test_rule_codes_have_persian_labels(self):
        codes = list(ALLOWED_RULE_TYPES) + [
            "error",
            "warning",
            "info",
            "manual",
            "preset",
            "ai_proposed",
            "confirmed",
            "needs_review",
        ]
        for code in codes:
            self.assertIn(code, FA)
            self.assertNotEqual(t(code, "fa"), code)
            self.assertEqual(t(code, "en"), code)


if __name__ == "__main__":
    unittest.main()
