# -*- coding: utf-8 -*-
"""Persian text cleanup helpers (no third-party deps)."""

from __future__ import annotations

import re
import unicodedata
from typing import Optional, Tuple

# Arabic → Persian letters
_ARABIC_YEH = "\u064a"  # ي
_PERSIAN_YEH = "\u06cc"  # ی
_ARABIC_KAF = "\u0643"  # ك
_PERSIAN_KAF = "\u06a9"  # ک
_ARABIC_ALEF_MAKSURA = "\u0649"  # ى → ی

_ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
_PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
_LATIN_DIGITS = "0123456789"

_ZWNJ = "\u200c"
_ZWSP = "\u200b"
_LTR_MARK = "\u200e"
_RTL_MARK = "\u200f"

_MULTI_SPACE = re.compile(r"[ \t\f\v]+")
_MULTI_ZWNJ = re.compile(_ZWNJ + r"{2,}")
_EDGE_ZWNJ = re.compile(r"^[\u200c\u200b]+|[\u200c\u200b]+$")

# Approximate Jalali leap / month lengths (algorithmic, no deps)
_JALALI_DATE = re.compile(
    r"^\s*(\d{3,4})[/-](\d{1,2})[/-](\d{1,2})\s*$"
)


def _digit_maps(target: str) -> dict:
    target = target.lower()
    if target == "latin":
        dest = _LATIN_DIGITS
    else:
        dest = _PERSIAN_DIGITS
    mapping = {}
    for src in (_ARABIC_DIGITS, _PERSIAN_DIGITS, _LATIN_DIGITS):
        for i, ch in enumerate(src):
            mapping[ch] = dest[i]
    return mapping


def cleanup_persian_text(
    value: str,
    *,
    digit_style: str = "persian",
    collapse_whitespace: bool = True,
    normalize_zwnj: bool = True,
) -> str:
    """Normalize Arabic letters/digits, ZWNJ and whitespace in a string."""
    if value is None:
        return value
    text = str(value)
    # Encoding / compatibility normalization (safe subset)
    text = unicodedata.normalize("NFC", text)
    text = text.replace(_ARABIC_YEH, _PERSIAN_YEH)
    text = text.replace(_ARABIC_ALEF_MAKSURA, _PERSIAN_YEH)
    text = text.replace(_ARABIC_KAF, _PERSIAN_KAF)
    # Strip directional marks that often appear from broken encodings/copy-paste
    text = text.replace(_LTR_MARK, "").replace(_RTL_MARK, "").replace(_ZWSP, "")

    digit_map = _digit_maps(digit_style)
    text = "".join(digit_map.get(ch, ch) for ch in text)

    if normalize_zwnj:
        text = _MULTI_ZWNJ.sub(_ZWNJ, text)
        text = _EDGE_ZWNJ.sub("", text)

    if collapse_whitespace:
        text = _MULTI_SPACE.sub(" ", text).strip()

    return text


def propose_text_fix(old: object, **kwargs) -> Optional[Tuple[str, str]]:
    """Return (old, new) if cleanup changes the value; else None."""
    if old is None:
        return None
    if not isinstance(old, str):
        # Only cleanup string-like values
        return None
    new = cleanup_persian_text(old, **kwargs)
    if new != old:
        return old, new
    return None


def _is_jalali_leap(jy: int) -> bool:
    # Algorithm based on 2820-year cycle (common open implementation)
    a = (jy - 474) % 2820 + 474
    return ((a + 38) * 682) % 2816 < 682


def _jalali_month_length(jy: int, jm: int) -> int:
    if jm <= 6:
        return 31
    if jm <= 11:
        return 30
    return 30 if _is_jalali_leap(jy) else 29


def to_latin_digits(text: str) -> str:
    mapping = _digit_maps("latin")
    return "".join(mapping.get(ch, ch) for ch in text)


def to_persian_digits(text: str) -> str:
    mapping = _digit_maps("persian")
    return "".join(mapping.get(ch, ch) for ch in text)


def localize_ui_number(value: object, language: str) -> str:
    """Format integers for UI: Persian digits when language is fa."""
    text = str(value)
    if (language or "").lower().startswith("fa"):
        return to_persian_digits(text)
    return to_latin_digits(text)


def validate_jalali_date(value: object) -> Tuple[bool, str]:
    """Validate Jalali YYYY/MM/DD (also accepts -). Digits may be FA/AR/LA."""
    if value is None:
        return False, "empty"
    raw = to_latin_digits(str(value).strip())
    match = _JALALI_DATE.match(raw)
    if not match:
        return False, "format"
    year, month, day = (int(match.group(1)), int(match.group(2)), int(match.group(3)))
    if year < 1 or month < 1 or month > 12 or day < 1:
        return False, "range"
    if day > _jalali_month_length(year, month):
        return False, "day"
    return True, "ok"
