# -*- coding: utf-8 -*-
"""Validation for pasted AI provider keys (pure Python; never logs the key)."""

from __future__ import annotations

from typing import Tuple

API_KEY_MIN_LENGTH = 8
API_KEY_MAX_LENGTH = 1024

KEY_STATE_STORED = "stored"
KEY_STATE_SESSION = "session"
KEY_STATE_NONE = "none"


def normalize_api_key_input(raw: str) -> Tuple[str, str]:
    """Return ``(key, error_code)``; ``error_code`` is ``""`` when the key is usable.

    Trims surrounding whitespace/quotes and a pasted ``Bearer`` prefix.
    Error codes: ``empty``, ``too_short``, ``too_long``, ``whitespace``, ``control_chars``.
    """
    key = (raw or "").strip()
    if len(key) >= 2 and key[0] == key[-1] and key[0] in {'"', "'"}:
        key = key[1:-1].strip()
    if key[:7].lower() == "bearer ":
        key = key[7:].strip()
    if not key:
        return "", "empty"
    if any(ch.isspace() for ch in key):
        return "", "whitespace"
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in key):
        return "", "control_chars"
    if len(key) < API_KEY_MIN_LENGTH:
        return "", "too_short"
    if len(key) > API_KEY_MAX_LENGTH:
        return "", "too_long"
    return key, ""
