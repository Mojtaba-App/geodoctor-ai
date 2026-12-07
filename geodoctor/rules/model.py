# -*- coding: utf-8 -*-
"""In-memory rule objects used by the runner."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Rule:
    id: str
    type: str
    active: bool
    severity: str
    target_layer: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    source_clause: str = ""
    origin: str = "manual"

    def to_row(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "active": self.active,
            "severity": self.severity,
            "target": self.target_layer,
            "origin": self.origin,
            "parameters": self.parameters,
        }


def rules_matching_layer(rules: List[Rule], layer_name: str) -> List[Rule]:
    matched = []
    for rule in rules:
        if not rule.active:
            continue
        target = (rule.target_layer or "").strip()
        if target in ("*", "", layer_name):
            matched.append(rule)
    return matched
