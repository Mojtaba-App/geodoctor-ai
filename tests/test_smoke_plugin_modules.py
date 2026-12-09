# -*- coding: utf-8 -*-
"""Smoke: import core plugin modules that must not require a live QGIS session."""

from __future__ import annotations

import importlib
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

_SAFE_MODULES = (
    "geodoctor.core.i18n",
    "geodoctor.ui.step_gate",
    "geodoctor.ai.endpoint_urls",
    "geodoctor.ai.url_policy",
    "geodoctor.ai.parse",
    "geodoctor.rules.schema",
    "geodoctor.i18n.catalog_fa",
)


class PluginSmokeTests(unittest.TestCase):
    def test_import_safe_modules(self) -> None:
        for name in _SAFE_MODULES:
            with self.subTest(module=name):
                mod = importlib.import_module(name)
                self.assertIsNotNone(mod)

    def test_url_policy_blocks_insecure_remote_http(self) -> None:
        from geodoctor.ai.url_policy import validate_ai_endpoint

        err = validate_ai_endpoint("http://evil.example/v1")
        self.assertIsNotNone(err)
        self.assertIn("HTTPS", err or "")

    def test_url_policy_allows_localhost_http(self) -> None:
        from geodoctor.ai.url_policy import validate_ai_endpoint

        self.assertIsNone(validate_ai_endpoint("http://127.0.0.1:11434/v1"))


if __name__ == "__main__":
    unittest.main()
