# -*- coding: utf-8 -*-
"""Step numbering / tip catalog coverage (no Qt widgets)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geodoctor.core.i18n import t  # noqa: E402
from geodoctor.core.persian import localize_ui_number  # noqa: E402
from geodoctor.i18n.catalog_fa import FA  # noqa: E402

# Pure helper — no Qt widgets required at import time for this assert.
def _wrap_rich_text_source() -> str:
    path = os.path.join(ROOT, "geodoctor", "ui", "locale_layout.py")
    with open(path, encoding="utf-8") as handle:
        return handle.read()

_TIPS = (
    "Tip · Data: select vector layers, then Profile & continue.",
    "Tip · Rules: enable at least one active rule (manual or AI).",
    "Tip · Check: run local checks, then review findings.",
    "Tip · Fix: preview changes; write only to a new GeoPackage copy.",
    "Tip · Report: export free HTML/CSV — not an official seal.",
)


class StepLabelTests(unittest.TestCase):
    def test_step_title_digits(self) -> None:
        for n in range(1, 6):
            fa = f"{localize_ui_number(n, 'fa')} · {t('Data' if n == 1 else 'Rules', 'fa')}"
            self.assertTrue(fa[0] in "۱۲۳۴۵")

    def test_tips_translated(self) -> None:
        for tip in _TIPS:
            self.assertIn(tip, FA)
            fa = t(tip, "fa")
            self.assertNotEqual(fa, tip)
            self.assertIn("راهنما", fa)

    def test_help_html_present(self) -> None:
        found = any(k.startswith("<h3>GeoDoctor AI — Help</h3>") for k in FA)
        self.assertTrue(found)
        html_fa = next(v for k, v in FA.items() if k.startswith("<h3>GeoDoctor AI — Help</h3>"))
        self.assertIn("شروع سریع", html_fa)
        self.assertIn("حریم خصوصی", html_fa)
        self.assertIn("Authentication", html_fa)

    def test_wrap_rich_text_rtl_markers(self) -> None:
        source = _wrap_rich_text_source()
        self.assertIn('dir="rtl"', source)
        self.assertIn('align="right"', source)
        self.assertIn("direction:rtl", source)
        self.assertIn('dir="rtl" align="right"', source)
        self.assertIn('"h3", "h4", "p", "ul", "ol", "li"', source)
        self.assertIn("mark_rich_text_locale", source)
        self.assertIn("geodoctorRichRtl", source)


if __name__ == "__main__":
    unittest.main()
