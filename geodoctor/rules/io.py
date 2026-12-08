# -*- coding: utf-8 -*-
"""Import/export rule sets as schema_version 1.0 JSON (no extra dependencies)."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Tuple

from ..ai.prompt import ALLOWED_RULE_TYPES
from .model import Rule
from .schema import SCHEMA_VERSION

ALLOWED_SEVERITY = frozenset({"error", "warning", "info"})
ALLOWED_ORIGIN = frozenset({"manual", "preset", "ai_proposed"})


def rules_to_document(
    rules: List[Rule],
    manual_checks: List[dict],
    *,
    name: str = "",
    domain_pack: str = "custom",
) -> Dict[str, Any]:
    out_rules = []
    for rule in rules:
        out_rules.append(
            {
                "id": rule.id,
                "type": rule.type,
                "active": bool(rule.active),
                "severity": rule.severity if rule.severity in ALLOWED_SEVERITY else "warning",
                "target": {"layer": rule.target_layer or "*"},
                "parameters": rule.parameters or {},
                "source_clause": rule.source_clause or "",
                "origin": rule.origin if rule.origin in ALLOWED_ORIGIN else "manual",
            }
        )
    return {
        "schema_version": SCHEMA_VERSION,
        "name": (name or "")[:120],
        "domain_pack": domain_pack if domain_pack in {
            "parcels", "land_use", "roads", "water", "survey", "custom"
        } else "custom",
        "rules": out_rules,
        "manual_checks": list(manual_checks or []),
    }


def document_to_rules(data: Dict[str, Any]) -> Tuple[List[Rule], List[dict]]:
    if not isinstance(data, dict):
        raise ValueError("Rule set root must be a JSON object.")
    version = str(data.get("schema_version") or "")
    if version != SCHEMA_VERSION:
        raise ValueError(f"Unsupported schema_version: {version!r} (expected {SCHEMA_VERSION}).")
    rules_in = data.get("rules") or []
    manual_in = data.get("manual_checks") or []
    if not isinstance(rules_in, list) or not isinstance(manual_in, list):
        raise ValueError("rules and manual_checks must be arrays.")

    rules: List[Rule] = []
    for item in rules_in:
        if not isinstance(item, dict):
            continue
        rule_type = str(item.get("type") or "").strip()
        if rule_type not in ALLOWED_RULE_TYPES:
            raise ValueError(f"Unsupported rule type: {rule_type}")
        severity = str(item.get("severity") or "warning")
        if severity not in ALLOWED_SEVERITY:
            severity = "warning"
        origin = str(item.get("origin") or "manual")
        if origin not in ALLOWED_ORIGIN:
            origin = "manual"
        target = item.get("target")
        if isinstance(target, dict):
            layer = str(target.get("layer") or "*")
        else:
            layer = str(target or "*")
        params = item.get("parameters") if isinstance(item.get("parameters"), dict) else {}
        rules.append(
            Rule(
                id=str(item.get("id") or "")[:80] or f"rule-{len(rules)+1}",
                type=rule_type,
                active=bool(item.get("active", False)),
                severity=severity,
                target_layer=layer,
                parameters=params,
                source_clause=str(item.get("source_clause") or "")[:2000],
                origin=origin,
            )
        )

    manual: List[dict] = []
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
    return rules, manual


def load_rules_file(path: str) -> Tuple[List[Rule], List[dict]]:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    return document_to_rules(data)


def save_rules_file(
    path: str,
    rules: List[Rule],
    manual_checks: List[dict],
    *,
    name: str = "",
    domain_pack: str = "custom",
) -> None:
    doc = rules_to_document(rules, manual_checks, name=name, domain_pack=domain_pack)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(doc, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
