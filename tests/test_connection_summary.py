# -*- coding: utf-8 -*-
"""Localized AI connection success messages (no network / QGIS)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geodoctor.ai.connection_summary import (  # noqa: E402
    connection_result,
    format_connection_ok,
)
from geodoctor.core.i18n import t  # noqa: E402
from geodoctor.core.persian import localize_ui_number  # noqa: E402


class ConnectionSummaryTests(unittest.TestCase):
    def test_persian_digits(self) -> None:
        self.assertEqual(localize_ui_number(113, "fa"), "۱۱۳")
        self.assertEqual(localize_ui_number(5, "en"), "5")

    def test_models_ok_fa(self) -> None:
        result = connection_result(kind="models_ok", status=200, model_count=113)
        msg = format_connection_ok(
            result,
            "fa",
            lambda src, **kw: t(src, "fa").format(**kw) if kw else t(src, "fa"),
        )
        self.assertIn("اتصال موفق", msg)
        self.assertIn("۱۱۳", msg)
        self.assertNotIn("Connected (HTTP", msg)

    def test_models_ok_en(self) -> None:
        result = connection_result(kind="models_ok", status=200, model_count=3)
        msg = format_connection_ok(result, "en", None)
        self.assertIn("Connection successful.", msg)
        self.assertIn("Models available: 3.", msg)
        self.assertIn("HTTP 200", msg)

    def test_chat_ok(self) -> None:
        result = connection_result(kind="chat_ok", status=200, model="demo")
        msg = format_connection_ok(result, "en", None)
        self.assertIn("demo", msg)


if __name__ == "__main__":
    unittest.main()
