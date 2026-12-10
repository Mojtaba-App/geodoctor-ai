# -*- coding: utf-8 -*-
"""Pure helpers for AI connection-test errors (no QGIS, no secrets)."""

from __future__ import annotations

import json
import re
from typing import Optional

_REQUEST_ID = re.compile(r"\s*\(?request id:[^)]+\)?", re.IGNORECASE)


def short_server_message(payload: str, limit: int = 160) -> str:
    """Return a short provider message with request ids removed."""
    raw = (payload or "").strip()
    if not raw:
        return ""
    text = raw
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict):
        err = data.get("error")
        if isinstance(err, dict) and err.get("message"):
            text = str(err.get("message") or "")
        elif isinstance(err, str) and err:
            text = err
        elif data.get("message"):
            text = str(data.get("message") or "")
    text = _REQUEST_ID.sub("", text).strip(" .")
    text = " ".join(text.split())
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def should_try_chat_after_models(kind: str, status: Optional[int]) -> bool:
    """Only a missing /models route should fall through to a chat probe."""
    return kind == "http" and status in (404, 405, 501)
