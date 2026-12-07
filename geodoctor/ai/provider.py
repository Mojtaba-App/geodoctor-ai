# -*- coding: utf-8 -*-
"""AI provider interface (no vendor hardcoding)."""

from __future__ import annotations

from typing import Any, Dict, List, Protocol


class AIProvider(Protocol):
    """Extract proposed rules from specification text + field schema only."""

    def extract_rules(
        self,
        specification_text: str,
        fields: List[Dict[str, str]],
        locale: str,
    ) -> Dict[str, Any]:
        """Return a dict that must validate against rules.schema.json."""
