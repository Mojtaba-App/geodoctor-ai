# -*- coding: utf-8 -*-
"""Bidirectional text helpers for Persian UI."""

from __future__ import annotations

import re

RLM = "\u200f"
FSI = "\u2068"
PDI = "\u2069"

_ELLIPSIS_RE = re.compile(r"(\s*)(\.\.\.|…)\s*$")
# Only isolate clear LTR tokens (URLs / EPSG), not every Latin word like API.
_LTR_TOKEN_RE = re.compile(r"(https?://\S+|localhost(?::\d+)?(?:/\S*)?|EPSG:\d+)")


def strip_trailing_ellipsis(text: str) -> str:
    """Remove trailing … so Qt does not elide/flip dots on narrow RTL buttons."""
    return _ELLIPSIS_RE.sub("", text or "").rstrip()


def isolate_ltr(fragment: str) -> str:
    frag = (fragment or "").strip()
    if not frag:
        return frag
    return f"{FSI}{frag}{PDI}"


def polish_fa_ui_text(text: str, *, for_button: bool = False) -> str:
    """Polish Persian UI text.

    Buttons: no trailing ellipsis (avoids ``...مرور`` / clipped captions).
    Labels: keep sentence ellipsis; isolate URLs/EPSG only.
    """
    text = text or ""
    if for_button:
        text = strip_trailing_ellipsis(text)
    else:
        text = re.sub(r"\.\.\.", "…", text)

    def _repl(match: re.Match) -> str:
        return isolate_ltr(match.group(0))

    text = _LTR_TOKEN_RE.sub(_repl, text)
    return text


def ui_text(text: str, language: str, *, for_button: bool = False) -> str:
    if language == "fa":
        return polish_fa_ui_text(text, for_button=for_button)
    if for_button:
        return strip_trailing_ellipsis(text)
    return re.sub(r"\.\.\.", "…", text or "")
