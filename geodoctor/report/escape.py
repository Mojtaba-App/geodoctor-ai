# -*- coding: utf-8 -*-
"""Escaping helpers for HTML and CSV reports."""

from __future__ import annotations

import html
from typing import Any


def html_escape(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def csv_neutralize(value: Any) -> str:
    """Prevent spreadsheet formula injection for CSV cells."""
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text
