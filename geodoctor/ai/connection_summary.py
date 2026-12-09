# -*- coding: utf-8 -*-
"""Localize AI connection-test summaries (no QGIS / network)."""

from __future__ import annotations

from typing import Any, Callable, Dict, Mapping, Optional

from ..core.persian import localize_ui_number


TranslateFn = Callable[..., str]


def format_connection_ok(
    result: Mapping[str, Any],
    language: str,
    translate: Optional[TranslateFn] = None,
) -> str:
    """Build a short bilingual-friendly success message from a probe result."""

    def _t(source: str, **kwargs: Any) -> str:
        if translate is not None:
            return translate(source, **kwargs) if kwargs else translate(source)
        return source.format(**kwargs) if kwargs else source

    kind = str(result.get("kind") or "ok")
    status = result.get("status")
    status_s = localize_ui_number(status if status is not None else 200, language)
    model = str(result.get("model") or "")
    count = result.get("model_count")
    preview = str(result.get("preview") or "")

    if kind == "models_ok" and count is not None:
        count_s = localize_ui_number(count, language)
        body = _t("Models available: {n}.", n=count_s)
    elif kind == "models_missing_model":
        body = _t(
            "Model '{model}' was not listed. Examples: {preview}",
            model=model,
            preview=preview or "—",
        )
    elif kind == "models_empty":
        body = _t("Provider answered /models successfully.")
    elif kind == "chat_ok":
        body = _t("Chat probe accepted model '{model}'.", model=model)
    else:
        body = _t("Provider responded successfully.")

    head = _t("Connection successful.")
    meta = _t("HTTP {status}", status=status_s)
    return f"{head}\n{body}\n{meta}"


def connection_result(
    *,
    kind: str,
    status: Optional[int],
    model: str = "",
    model_count: Optional[int] = None,
    preview: str = "",
) -> Dict[str, Any]:
    return {
        "kind": kind,
        "status": status,
        "model": model,
        "model_count": model_count,
        "preview": preview,
    }
