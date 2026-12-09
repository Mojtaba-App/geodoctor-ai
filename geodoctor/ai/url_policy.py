# -*- coding: utf-8 -*-
"""Validate user-configured AI endpoint URLs (HTTPS, localhost exception)."""

from __future__ import annotations

from typing import Optional, Tuple
from urllib.parse import urlparse


def _is_localhost(host: str) -> bool:
    h = (host or "").lower().strip("[]")
    return h in {"localhost", "127.0.0.1", "::1"} or h.endswith(".localhost")


def parse_ai_endpoint(url: str) -> Tuple[str, str]:
    """Return (normalized_url, host) or raise ValueError."""
    text = (url or "").strip()
    if not text:
        raise ValueError("AI base URL is empty.")
    parsed = urlparse(text)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("AI base URL must start with https:// (or http:// for localhost).")
    host = parsed.hostname or ""
    if not host:
        raise ValueError("AI base URL host is missing.")
    if parsed.scheme == "http" and not _is_localhost(host):
        raise ValueError("AI base URL must use HTTPS except for localhost.")
    if parsed.scheme == "https" or _is_localhost(host):
        return text.rstrip("/"), host
    raise ValueError("AI base URL is not allowed.")


def ai_host(url: str) -> str:
    try:
        _normalized, host = parse_ai_endpoint(url)
        return host
    except ValueError:
        parsed = urlparse((url or "").strip())
        return parsed.hostname or (url or "").strip() or "(unknown)"


def is_localhost_endpoint(url: str) -> bool:
    try:
        _normalized, host = parse_ai_endpoint(url)
    except ValueError:
        host = urlparse((url or "").strip()).hostname or ""
    return _is_localhost(host)


def validate_ai_endpoint(url: str) -> Optional[str]:
    """Return error message or None if OK / empty (empty means not configured)."""
    if not (url or "").strip():
        return None
    try:
        parse_ai_endpoint(url)
        return None
    except ValueError as exc:
        return str(exc)
