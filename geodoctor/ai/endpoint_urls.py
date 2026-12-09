# -*- coding: utf-8 -*-
"""Pure URL helpers for OpenAI-compatible endpoints (no QGIS / network)."""

from __future__ import annotations


class EndpointUrlError(ValueError):
    """Invalid AI endpoint base URL for path joining."""


def chat_completions_url(base_url: str) -> str:
    """Build an OpenAI-compatible chat completions URL from a base endpoint."""
    url = (base_url or "").strip().rstrip("/")
    if not url:
        raise EndpointUrlError("AI base URL is empty")
    if url.endswith("/chat/completions"):
        return url
    if url.endswith("/v1"):
        return url + "/chat/completions"
    if "/chat/completions" in url:
        return url
    return url + "/v1/chat/completions"


def models_url(base_url: str) -> str:
    """Build a /v1/models URL for lightweight connectivity checks."""
    url = (base_url or "").strip().rstrip("/")
    if not url:
        raise EndpointUrlError("AI base URL is empty")
    if url.endswith("/chat/completions"):
        url = url[: -len("/chat/completions")]
    if url.endswith("/v1"):
        return url + "/models"
    if url.endswith("/models"):
        return url
    return url + "/v1/models"
