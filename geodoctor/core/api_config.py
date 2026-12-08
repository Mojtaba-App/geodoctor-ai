# -*- coding: utf-8 -*-
"""GeoDoctor cloud API base URL — not a normal user setting."""

from __future__ import annotations

from typing import Optional
from urllib.parse import urlparse

from .settings_keys import KEY_API_BASE_URL, KEY_DEV_MODE

# Production HTTPS API root (path includes /api/v1). Empty until the domain is live.
DEFAULT_API_BASE_URL = ""

# Public website for “Buy credits” / docs links while the product domain is pending.
PUBLIC_WEBSITE_URL = "https://github.com/Mojtaba-App/geodoctor-ai"


def is_developer_mode(settings) -> bool:
    raw = settings.value(KEY_DEV_MODE, False)
    if isinstance(raw, bool):
        return raw
    return str(raw).strip().lower() in {"1", "true", "yes", "on"}


def resolve_api_base_url(settings) -> str:
    """Return the cloud API base URL.

    Normal builds use DEFAULT_API_BASE_URL only.
    Developer mode may override via QgsSettings (still must be HTTPS).
    """
    if is_developer_mode(settings):
        override = str(settings.value(KEY_API_BASE_URL, "") or "").strip().rstrip("/")
        if override:
            return override
    return (DEFAULT_API_BASE_URL or "").rstrip("/")


def validate_cloud_api_url(url: str) -> Optional[str]:
    """Return an error message, or None if acceptable (including empty = unavailable)."""
    text = (url or "").strip()
    if not text:
        return None
    parsed = urlparse(text)
    if parsed.scheme != "https":
        return "Cloud API URL must use HTTPS."
    if not parsed.netloc:
        return "Cloud API URL is invalid."
    if "FILL_IN" in text.upper() or "YOUR_DOMAIN" in text.upper():
        return "Cloud API URL placeholder is not allowed."
    return None


def api_origin(url: str) -> str:
    parsed = urlparse((url or "").strip())
    if not parsed.scheme or not parsed.netloc:
        return ""
    return f"{parsed.scheme.lower()}://{parsed.netloc.lower()}"
