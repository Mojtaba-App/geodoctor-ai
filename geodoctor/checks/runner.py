# -*- coding: utf-8 -*-
"""Dispatch whitelist rule types to check implementations."""

from __future__ import annotations

from typing import Dict, List

from ..core.models import CHECK_NOT_CHECKED, LayerSnapshot, RuleResult
from ..rules.model import Rule, rules_matching_layer
from . import attribute_checks, crs_checks, geometry_checks
from .base import CancelCallback, result_from_findings

CHECK_DISPATCH = {
    "invalid_geometry": geometry_checks.check_invalid_geometry,
    "null_or_empty_geometry": geometry_checks.check_null_or_empty_geometry,
    "duplicate_geometry": geometry_checks.check_duplicate_geometry,
    "polygon_overlaps": geometry_checks.check_polygon_overlaps,
    "polygon_gaps": geometry_checks.check_polygon_gaps,
    "crs_expected": crs_checks.check_crs_expected,
    "required_field_empty": attribute_checks.check_required_field_empty,
    "allowed_values_or_range": attribute_checks.check_allowed_values_or_range,
    "field_uniqueness": attribute_checks.check_field_uniqueness,
    "min_area_or_length": geometry_checks.check_min_area_or_length,
}


def run_checks_on_snapshot(
    snapshot: LayerSnapshot,
    rules: List[Rule],
    is_canceled: CancelCallback,
    progress_callback=None,
) -> List[RuleResult]:
    active = rules_matching_layer(rules, snapshot.layer_name)
    results: List[RuleResult] = []
    total = max(len(active), 1)
    for index, rule in enumerate(active):
        if is_canceled():
            break
        handler = CHECK_DISPATCH.get(rule.type)
        if handler is None:
            results.append(
                result_from_findings(
                    rule,
                    snapshot,
                    [],
                    not_checked_reason=f"Unknown rule type '{rule.type}'",
                )
            )
        else:
            try:
                results.append(handler(rule, snapshot, is_canceled))
            except Exception as exc:  # noqa: BLE001 - must become not_checked, never pass
                results.append(
                    RuleResult(
                        rule_id=rule.id,
                        rule_type=rule.type,
                        layer_id=snapshot.layer_id,
                        layer_name=snapshot.layer_name,
                        status=CHECK_NOT_CHECKED,
                        findings=[],
                        message=f"Check could not run: {exc}",
                    )
                )
        if progress_callback is not None:
            progress_callback(int((index + 1) * 100 / total))
    return results


def summarize_results(results: List[RuleResult]) -> Dict[str, int]:
    summary = {"pass": 0, "fail": 0, "manual_check": 0, "not_checked": 0}
    for result in results:
        summary[result.status] = summary.get(result.status, 0) + 1
    return summary
