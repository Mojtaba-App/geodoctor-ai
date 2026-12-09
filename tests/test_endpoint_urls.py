# -*- coding: utf-8 -*-
"""Unit tests for AI endpoint URL helpers (no QGIS / network)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geodoctor.ai.endpoint_urls import (  # noqa: E402
    EndpointUrlError,
    chat_completions_url,
    models_url,
)
from geodoctor.ai.url_policy import validate_ai_endpoint  # noqa: E402


class EndpointUrlTests(unittest.TestCase):
    def test_chat_completions_from_v1(self) -> None:
        self.assertEqual(
            chat_completions_url("https://api.openai.com/v1"),
            "https://api.openai.com/v1/chat/completions",
        )

    def test_chat_completions_idempotent(self) -> None:
        url = "http://127.0.0.1:11434/v1/chat/completions"
        self.assertEqual(chat_completions_url(url), url)

    def test_chat_completions_bare_host(self) -> None:
        self.assertEqual(
            chat_completions_url("https://example.com"),
            "https://example.com/v1/chat/completions",
        )

    def test_models_url(self) -> None:
        self.assertEqual(
            models_url("https://api.openai.com/v1"),
            "https://api.openai.com/v1/models",
        )
        self.assertEqual(
            models_url("http://localhost:11434/v1/chat/completions"),
            "http://localhost:11434/v1/models",
        )

    def test_empty_raises(self) -> None:
        with self.assertRaises(EndpointUrlError):
            chat_completions_url("")
        with self.assertRaises(EndpointUrlError):
            models_url("   ")

    def test_validate_policy(self) -> None:
        self.assertIsNone(validate_ai_endpoint(""))
        self.assertIsNone(validate_ai_endpoint("https://api.openai.com/v1"))
        self.assertIsNone(validate_ai_endpoint("http://127.0.0.1:11434/v1"))
        self.assertIsNotNone(validate_ai_endpoint("http://evil.example/v1"))
        self.assertIsNotNone(validate_ai_endpoint("ftp://localhost/v1"))


if __name__ == "__main__":
    unittest.main()
