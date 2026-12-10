# -*- coding: utf-8 -*-
"""Bidirectional text helpers for Persian UI."""

from __future__ import annotations

import re

FSI = "\u2068"
PDI = "\u2069"
RLE = "\u202b"
PDF = "\u202c"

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


def place_trailing_ellipsis_in_front(text: str) -> str:
    """Put a trailing ellipsis in front of a Persian sentence.

    In RTL a final … is drawn on the left, behind the words. A leading …
    inside an RTL embedding stays on the right, in front of the sentence,
    including inside LTR painters such as a progress bar.
    """
    text = re.sub(r"\.\.\.", "…", text or "")
    match = _ELLIPSIS_RE.search(text)
    if match is None:
        return text
    body = text[: match.start()].rstrip()
    if not body or body.startswith(RLE):
        return text
    return f"{RLE}…{body}{PDF}"


def polish_fa_ui_text(text: str, *, for_button: bool = False) -> str:
    """Polish Persian UI text.

    Trailing ellipsis moves in front of the sentence. URLs and EPSG stay isolated.
    ``for_button`` is accepted so callers can keep the same signature.
    """
    del for_button
    text = place_trailing_ellipsis_in_front(text or "")

    def _repl(match: re.Match) -> str:
        return isolate_ltr(match.group(0))

    return _LTR_TOKEN_RE.sub(_repl, text)


def ui_text(text: str, language: str, *, for_button: bool = False) -> str:
    if language == "fa":
        return polish_fa_ui_text(text, for_button=for_button)
    if for_button:
        return strip_trailing_ellipsis(text)
    return re.sub(r"\.\.\.", "…", text or "")
