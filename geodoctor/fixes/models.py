# -*- coding: utf-8 -*-
"""Fix preview and changelog models."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class ChangeLogEntry:
    feature_id: int
    field: str
    old_value: Any
    new_value: Any
    rule: str
    timestamp: str  # UTC ISO-8601
    layer_id: str = ""
    layer_name: str = ""


@dataclass
class FixPreviewItem:
    layer_id: str
    layer_name: str
    feature_id: int
    field: str
    old_value: Any
    new_value: Any
    rule: str
    selected: bool = True
