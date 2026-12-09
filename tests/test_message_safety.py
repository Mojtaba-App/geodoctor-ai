# -*- coding: utf-8 -*-
"""Message catalog hygiene and safety checks (no secrets / no empty FA)."""

from __future__ import annotations

import os
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geodoctor.core.i18n import t  # noqa: E402
from geodoctor.i18n.catalog_fa import FA  # noqa: E402

# Patterns that must never appear in shipped UI copy.
_SECRETISH = re.compile(
    r"(?i)(sk-[a-z0-9]{10,}|api[_-]?key\s*[:=]\s*\S+|password\s*[:=]\s*\S+|"
    r"BEGIN (RSA |OPENSSH )?PRIVATE KEY|merchant[_-]?id\s*[:=]\s*[0-9a-f-]{20,})"
)

_CRITICAL_KEYS = (
    "Settings",
    "Account",
    "Help",
    "Choose vector layers, then profile them before checks.",
    "Fixes are written only to a new GeoPackage — your source layers stay untouched.",
    "Keys stay in QGIS Authentication (not plain settings/logs). "
    "Localhost often needs no key. Test connection before extract; send only after consent.",
    "Nothing is sent until you review and allow once. Changing the AI host needs new consent.",
    "This host needs an API key. Store it securely, then retest.",
    "Key works only until QGIS closes. "
    "For permanent save: unlock Options → Authentication, then store again.",
    "Sign in with a one-time code in your browser — the plugin never asks for your password.",
    "Not signed in. Free offline features work without an account.",
)


class MessageSafetyTests(unittest.TestCase):
    def test_fa_values_non_empty(self) -> None:
        for key, value in FA.items():
            self.assertTrue(str(value).strip(), f"empty FA for key: {key[:80]}")

    def test_no_secretish_literals_in_catalog(self) -> None:
        for key, value in FA.items():
            self.assertIsNone(
                _SECRETISH.search(key),
                f"secret-like pattern in EN key: {key[:80]}",
            )
            self.assertIsNone(
                _SECRETISH.search(value),
                f"secret-like pattern in FA value for: {key[:80]}",
            )

    def test_critical_keys_translate(self) -> None:
        for key in _CRITICAL_KEYS:
            fa = t(key, "fa")
            self.assertNotEqual(fa, key, f"missing FA translation: {key[:72]}")
            self.assertTrue(fa.strip())

    def test_en_passthrough(self) -> None:
        sample = "Choose vector layers, then profile them before checks."
        self.assertEqual(t(sample, "en"), sample)


if __name__ == "__main__":
    unittest.main()
