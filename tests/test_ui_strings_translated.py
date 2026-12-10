# -*- coding: utf-8 -*-
"""Every literal UI string passed to the translator has a Persian entry."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from geodoctor.i18n.catalog_fa import FA

ROOT = Path(__file__).resolve().parents[1] / "geodoctor" / "ui"
FILES = ("steps.py", "api_key_dialog.py", "controller.py")
CALL_NAMES = {"tr", "btn", "_tr", "_btn", "t"}
CALL_ATTRS = {"_t", "_tr"}

# Strings passed through variables (not visible to the AST scan).
INDIRECT = (
    "Cloud account is not available yet",
    "Unavailable",
    "Not signed in",
    "Offline",
    "Waiting for browser approval",
    "Waiting",
    "Signed in",
    "Connected",
    "Change API key…",
    "Store API key securely…",
    "The key must not contain spaces or line breaks.",
    "The key contains invisible characters. Copy it again from your provider.",
    "This looks too short for an API key.",
    "This is too long for an API key.",
    "Invalid key.",
)


def _literal_calls(path: Path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not node.args:
            continue
        first = node.args[0]
        if not (isinstance(first, ast.Constant) and isinstance(first.value, str)):
            continue
        func = node.func
        if (isinstance(func, ast.Name) and func.id in CALL_NAMES) or (
            isinstance(func, ast.Attribute) and func.attr in CALL_ATTRS
        ):
            yield node.lineno, first.value


class UiStringsTranslatedTests(unittest.TestCase):
    def test_literal_ui_strings_have_persian(self):
        missing = [
            f"{name}:{line} {text!r}"
            for name in FILES
            for line, text in _literal_calls(ROOT / name)
            if text not in FA
        ]
        self.assertEqual(missing, [])

    def test_indirect_strings_have_persian(self):
        self.assertEqual([s for s in INDIRECT if s not in FA], [])

    def test_placeholders_preserved(self):
        for key in ("Provider: {host}", "Approval page: {url}", "Code expires in {clock}"):
            for token in ("{host}", "{url}", "{clock}"):
                if token in key:
                    self.assertIn(token, FA[key])


if __name__ == "__main__":
    unittest.main()
