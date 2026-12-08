# -*- coding: utf-8 -*-
"""Persian bidi / ellipsis polishing (no QGIS runtime)."""

from __future__ import annotations

import unittest

from geodoctor.ui.bidi import polish_fa_ui_text, strip_trailing_ellipsis, ui_text


class BidiTests(unittest.TestCase):
    def test_ellipsis_normalized_on_labels(self):
        out = polish_fa_ui_text("مرور...")
        self.assertIn("…", out)
        self.assertNotIn("...", out)

    def test_button_strips_trailing_ellipsis(self):
        self.assertEqual(polish_fa_ui_text("مرور…", for_button=True), "مرور")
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
