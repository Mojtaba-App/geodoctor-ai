# -*- coding: utf-8 -*-
"""Pasted AI key normalization (no QGIS runtime; fake keys only)."""

from __future__ import annotations

import unittest

from geodoctor.ai.key_policy import API_KEY_MAX_LENGTH, normalize_api_key_input

FAKE = "sk-test-0000000000000000"


class KeyPolicyTests(unittest.TestCase):
    def test_plain_key_ok(self):
        self.assertEqual(normalize_api_key_input(FAKE), (FAKE, ""))

    def test_trims_whitespace_quotes_and_bearer(self):
        self.assertEqual(normalize_api_key_input(f"  {FAKE}\n"), (FAKE, ""))
        self.assertEqual(normalize_api_key_input(f'"{FAKE}"'), (FAKE, ""))
        self.assertEqual(normalize_api_key_input(f"Bearer {FAKE}"), (FAKE, ""))
        self.assertEqual(normalize_api_key_input(f"bearer   {FAKE}"), (FAKE, ""))

    def test_empty(self):
        self.assertEqual(normalize_api_key_input(""), ("", "empty"))
        self.assertEqual(normalize_api_key_input("   "), ("", "empty"))
        self.assertEqual(normalize_api_key_input(None), ("", "empty"))

    def test_inner_whitespace_rejected(self):
        self.assertEqual(normalize_api_key_input("sk-abc def-12345")[1], "whitespace")
        self.assertEqual(normalize_api_key_input("sk-abc\ndef-12345")[1], "whitespace")

    def test_control_chars_rejected(self):
        self.assertEqual(normalize_api_key_input("sk-abc\x00def12345")[1], "control_chars")
        self.assertEqual(normalize_api_key_input("sk-abc\x7fdef12345")[1], "control_chars")

    def test_length_bounds(self):
        self.assertEqual(normalize_api_key_input("short")[1], "too_short")
        self.assertEqual(normalize_api_key_input("a" * (API_KEY_MAX_LENGTH + 1))[1], "too_long")
        self.assertEqual(normalize_api_key_input("a" * API_KEY_MAX_LENGTH)[1], "")

    def test_error_never_returns_key(self):
        for raw in ("short", "sk-abc def-12345", "a" * 5000):
            key, err = normalize_api_key_input(raw)
            self.assertTrue(err)
            self.assertEqual(key, "")


if __name__ == "__main__":
    unittest.main()
