# -*- coding: utf-8 -*-
"""Parse and sanitize LLM output into a ruleset dict."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from .errors import ProviderError
from .prompt import ALLOWED_RULE_TYPES

_FENCE = re.compile(r"```(?:json)?\s*([\s\S]*?)\s*```", re.IGNORECASE)


def _extract_json_text(raw: str) -> str:
    text = (raw or "").strip()
    if not text:
        raise ProviderError("Empty AI response")
    match = _FENCE.search(text)
    if match:
        return match.group(1).strip()
    # Try to find first {...} block
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        return text[start : end + 1]
    return text


def parse_model_response(raw: str) -> Dict[str, Any]:
    try:
        data = json.loads(_extract_json_text(raw))
    except json.JSONDecodeError as exc:
        raise ProviderError(f"Malformed AI JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ProviderError("AI JSON root must be an object")
    return normalize_ruleset(data)


def normalize_ruleset(data: Dict[str, Any]) -> Dict[str, Any]:
    """Whitelist types, force inactive, move unknowns to manual_checks."""
    rules_in = data.get("rules") or []
    manual_in = data.get("manual_checks") or []
    if not isinstance(rules_in, list) or not isinstance(manual_in, list):
        raise ProviderError("rules and manual_checks must be arrays")

    rules: List[Dict[str, Any]] = []
    manual: List[Dict[str, Any]] = []

    for item in manual_in:
        if not isinstance(item, dict):
            continue
        clause = str(item.get("source_clause") or "").strip()
        if not clause:
            continue
        manual.append(
            {
                "id": str(item.get("id") or f"manual-{len(manual)+1}")[:80],
                "source_clause": clause[:2000],
                "note": str(item.get("note") or "")[:1000],
            }
        )

    for index, item in enumerate(rules_in):
        if not isinstance(item, dict):
            continue
        rule_type = str(item.get("type") or "").strip()
        source = str(item.get("source_clause") or "").strip()
        if rule_type not in ALLOWED_RULE_TYPES:
            manual.append(
                {
                    "id": str(item.get("id") or f"manual-unknown-{index+1}")[:80],
                    "source_clause": source or f"Unsupported proposed type: {rule_type}",
                    "note": "Dropped: type not in whitelist",
                }
            )
            continue

        target = item.get("target") or {}
        if isinstance(target, str):
            target = {"layer": target}
        if not isinstance(target, dict):
            target = {}
        layer = str(target.get("layer") or "").strip() or "*"
        severity = str(item.get("severity") or "error")
        if severity not in ("error", "warning", "info"):
            severity = "error"
        params = item.get("parameters") if isinstance(item.get("parameters"), dict) else {}

        rules.append(
            {
                "id": str(item.get("id") or f"ai-{rule_type}-{index+1}")[:80],
                "type": rule_type,
                "active": False,  # MUST stay inactive until user approval
                "severity": severity,
                "target": {"layer": layer[:128]},
                "parameters": params,
                "source_clause": source[:2000],
                "confidence_note": str(item.get("confidence_note") or "")[:500],
                "origin": "ai_proposed",
            }
        )

    return {
        "schema_version": "1.0",
        "rules": rules,
        "manual_checks": manual,
    }
