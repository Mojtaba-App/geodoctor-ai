# -*- coding: utf-8 -*-
"""Persian bidi / ellipsis polishing (no QGIS runtime)."""

from __future__ import annotations

import unittest

from geodoctor.ui.bidi import polish_fa_ui_text, strip_trailing_ellipsis, ui_text


class BidiTests(unittest.TestCase):
    def test_ellipsis_moves_in_front_of_persian(self):
        out = polish_fa_ui_text("در حال بررسی...")
        self.assertTrue(out.startswith("\u202b…در حال بررسی"))
        self.assertTrue(out.endswith("\u202c"))
        self.assertNotIn("...", out)
        # The dots are not left trailing behind the words.
        self.assertFalse(out[:-1].endswith("…"))

    def test_button_ellipsis_also_leads(self):
        out = polish_fa_ui_text("مرور…", for_button=True)
        self.assertTrue(out.startswith("\u202b…مرور"))
        self.assertEqual(strip_trailing_ellipsis("وارد کردن…"), "وارد کردن")
        self.assertEqual(ui_text("Browse…", "en", for_button=True), "Browse")

    def test_epsg_isolated_not_every_latin_word(self):
        out = polish_fa_ui_text("سیستم EPSG:32639 و توپولوژی…")
        self.assertIn("\u2068", out)
        self.assertIn("EPSG:32639", out)
        # Plain Latin like API stays without isolation markers.
        api = polish_fa_ui_text("ذخیره امن کلید API")
        self.assertNotIn("\u2068", api)

    def test_en_passthrough(self):
        self.assertEqual(ui_text("Browse…", "en"), "Browse…")


if __name__ == "__main__":
    unittest.main()
