# -*- coding: utf-8 -*-
"""Attribute-related deterministic checks."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, List

from ..core.models import LayerSnapshot, RuleResult
from ..rules.model import Rule
from .base import CancelCallback, make_finding, result_from_findings


def _is_empty(value: Any, treat_whitespace: bool) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == "" if treat_whitespace else value == ""
    return False


def check_required_field_empty(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    params = rule.parameters or {}
    field_name = params.get("field")
    if not field_name:
        return result_from_findings(
            rule, snapshot, [], not_checked_reason="Missing parameters.field"
        )
    names = {f.name for f in snapshot.fields}
    if field_name not in names:
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason=f"Field '{field_name}' not found on layer",
        )
    treat_ws = bool(params.get("treat_whitespace_as_empty", True))
    findings = []
    for feature in snapshot.features:
        if is_canceled():
            break
        value = feature.attrs.get(field_name)
        if _is_empty(value, treat_ws):
            findings.append(
                make_finding(
                    rule,
                    snapshot,
                    feature.fid,
                    f"Required field '{field_name}' is empty",
                    extra={"field": field_name},
                )
            )
    return result_from_findings(rule, snapshot, findings)


def check_allowed_values_or_range(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    params = rule.parameters or {}
    field_name = params.get("field")
    if not field_name:
        return result_from_findings(
            rule, snapshot, [], not_checked_reason="Missing parameters.field"
        )
    names = {f.name for f in snapshot.fields}
    if field_name not in names:
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason=f"Field '{field_name}' not found on layer",
        )

    allowed = params.get("allowed_values")
    minimum = params.get("minimum", None)
    maximum = params.get("maximum", None)
    inclusive = bool(params.get("inclusive", True))
    if allowed is None and minimum is None and maximum is None:
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason="Need allowed_values and/or minimum/maximum",
        )

    allowed_set = None
    if allowed is not None:
        allowed_set = set(allowed)

    findings = []
    for feature in snapshot.features:
        if is_canceled():
            break
        value = feature.attrs.get(field_name)
        if value is None or value == "":
            continue
        if allowed_set is not None and value not in allowed_set:
            # Also try string/number soft match
            if str(value) not in {str(a) for a in allowed_set}:
                findings.append(
                    make_finding(
                        rule,
                        snapshot,
                        feature.fid,
                        f"Value {value!r} not in allowed values for '{field_name}'",
                        extra={"field": field_name, "value": value},
                    )
                )
                continue
        if minimum is not None or maximum is not None:
            try:
                number = float(value)
            except (TypeError, ValueError):
                findings.append(
                    make_finding(
                        rule,
                        snapshot,
                        feature.fid,
                        f"Value {value!r} is not numeric for range check on '{field_name}'",
                        extra={"field": field_name, "value": value},
                    )
                )
                continue
            too_low = False
            too_high = False
            if minimum is not None:
                too_low = number < float(minimum) if inclusive else number <= float(minimum)
            if maximum is not None:
                too_high = number > float(maximum) if inclusive else number >= float(maximum)
            if too_low or too_high:
                findings.append(
                    make_finding(
                        rule,
                        snapshot,
                        feature.fid,
                        f"Value {number} outside allowed range for '{field_name}'",
                        extra={
                            "field": field_name,
                            "value": number,
                            "minimum": minimum,
                            "maximum": maximum,
                        },
                    )
                )
    return result_from_findings(rule, snapshot, findings)


def check_field_uniqueness(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    params = rule.parameters or {}
    fields = params.get("fields")
    if not fields or not isinstance(fields, list):
        return result_from_findings(
            rule, snapshot, [], not_checked_reason="Missing parameters.fields"
        )
    names = {f.name for f in snapshot.fields}
    missing = [f for f in fields if f not in names]
    if missing:
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason=f"Fields not found: {', '.join(missing)}",
        )
    ignore_nulls = bool(params.get("ignore_nulls", True))
    buckets = defaultdict(list)
    for feature in snapshot.features:
        if is_canceled():
            break
        key_parts: List[Any] = []
        skip = False
        for field_name in fields:
            value = feature.attrs.get(field_name)
            if value is None or value == "":
                if ignore_nulls:
                    skip = True
                    break
            key_parts.append(value)
        if skip:
            continue
        buckets[tuple(key_parts)].append(feature.fid)

    findings = []
    for key, fids in buckets.items():
        if len(fids) < 2:
            continue
        for fid in fids:
            findings.append(
                make_finding(
                    rule,
                    snapshot,
                    fid,
                    f"Non-unique values {list(key)} for fields {fields}; features {fids}",
                    extra={"fields": fields, "values": list(key), "duplicate_fids": fids},
                )
            )
    return result_from_findings(rule, snapshot, findings)
