# -*- coding: utf-8 -*-
"""GeoDoctor cloud API base URL — not a normal user setting."""

from __future__ import annotations

import os
from typing import Optional
from urllib.parse import urlparse

from .settings_keys import KEY_API_BASE_URL, KEY_DEV_MODE

# Production HTTPS API root (path includes /api/v1). Empty until the domain is live.
DEFAULT_API_BASE_URL = ""

# Public website for “Buy credits” / docs links while the product domain is pending.
PUBLIC_WEBSITE_URL = "https://github.com/Mojtaba-App/geodoctor-ai"

# Browser path opened from Account → Buy credits when a real API/website origin is known.
BUY_CREDITS_PATH = "/dashboard/purchases"

# Suggested local override (developer mode only; never used as production default).
LOCAL_DEV_API_BASE_URL = "http://127.0.0.1:8765/api/v1"


def is_developer_mode(settings) -> bool:
    raw = settings.value(KEY_DEV_MODE, False)
    if isinstance(raw, bool):
        return raw
    return str(raw).strip().lower() in {"1", "true", "yes", "on"}


def developer_ui_allowed(settings, environ=None) -> bool:
    """Show developer/local API controls only in dev setups (env flag) or if already enabled."""
    env = os.environ if environ is None else environ
    flag = str(env.get("GEODOCTOR_DEV", "") or "").strip().lower()
    return flag in {"1", "true", "yes", "on"} or is_developer_mode(settings)


def is_loopback_host(host: str) -> bool:
    """True for loopback hosts only (no LAN / public HTTP escape hatch)."""
    h = (host or "").lower().strip("[]")
    return h in {"localhost", "127.0.0.1", "::1"} or h.endswith(".localhost")


def resolve_api_base_url(settings) -> str:
    """Return the cloud API base URL.

    Normal builds use DEFAULT_API_BASE_URL only.
    Developer mode may override via QgsSettings (HTTPS, or loopback HTTP).
    If developer mode is on and no override is saved, use LOCAL_DEV_API_BASE_URL
    so Account sign-in works against the local web server without extra steps.
    """
    if is_developer_mode(settings):
        override = str(settings.value(KEY_API_BASE_URL, "") or "").strip().rstrip("/")
        if override:
            return override
        return (LOCAL_DEV_API_BASE_URL or "").rstrip("/")
    return (DEFAULT_API_BASE_URL or "").rstrip("/")


def validate_cloud_api_url(url: str) -> Optional[str]:
    """Return an error message, or None if acceptable (including empty = unavailable)."""
    text = (url or "").strip()
    if not text:
        return None
    parsed = urlparse(text)
    if parsed.scheme not in {"http", "https"}:
        return "Cloud API URL must use HTTPS (or http:// only on localhost)."
    if not parsed.netloc or not parsed.hostname:
        return "Cloud API URL is invalid."
    if parsed.username is not None or parsed.password is not None:
        return "Cloud API URL must not include credentials."
    if "FILL_IN" in text.upper() or "YOUR_DOMAIN" in text.upper():
        return "Cloud API URL placeholder is not allowed."
    host = parsed.hostname or ""
    if parsed.scheme == "http" and not is_loopback_host(host):
        return "Cloud API URL must use HTTPS except for localhost."
    if parsed.scheme == "https" or is_loopback_host(host):
        return None
    return "Cloud API URL is not allowed."


def api_origin(url: str) -> str:
    parsed = urlparse((url or "").strip())
    if not parsed.scheme or not parsed.netloc:
        return ""
    return f"{parsed.scheme.lower()}://{parsed.netloc.lower()}"


def is_loopback_api_url(url: str) -> bool:
    parsed = urlparse((url or "").strip())
    return is_loopback_host(parsed.hostname or "")


def website_base_from_api_url(api_base: str) -> str:
    """Derive public website origin from a validated API base, or ''."""
    text = (api_base or "").strip().rstrip("/")
    if not text or validate_cloud_api_url(text):
        return ""
    if text.lower().endswith("/api/v1"):
        text = text[: -len("/api/v1")]
    return api_origin(text)


def resolve_public_website_url(settings) -> str:
    """Website origin for Account browser links; falls back to PUBLIC_WEBSITE_URL."""
    site = website_base_from_api_url(resolve_api_base_url(settings))
    return site or PUBLIC_WEBSITE_URL


def resolve_buy_credits_url(settings) -> str:
    """Buy-credits URL: local/production site purchases page, else public placeholder."""
    site = website_base_from_api_url(resolve_api_base_url(settings))
    if site:
        return site.rstrip("/") + BUY_CREDITS_PATH
    return PUBLIC_WEBSITE_URL


def resolve_verification_url(verification_url: str, api_base: str) -> str:
    """Make device verification URL absolute and same-origin as the API website.

    Rejects open redirects to foreign hosts by falling back to ``{site}/device``.
    """
    site = website_base_from_api_url(api_base)
    raw = (verification_url or "").strip() or "/device"
    if raw.startswith("/") and not raw.startswith("//"):
        return (site.rstrip("/") + raw) if site else ""
    origin = api_origin(raw)
    if not origin:
        return (site.rstrip("/") + "/device") if site else ""
    if site:
        if origin != site:
            return site.rstrip("/") + "/device"
        return raw
    # No derived site: only absolute loopback URLs are acceptable.
    parsed = urlparse(raw)
    if parsed.scheme in {"http", "https"} and is_loopback_host(parsed.hostname or ""):
        return raw
    return ""
