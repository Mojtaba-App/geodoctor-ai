# -*- coding: utf-8 -*-
"""Check protocol helpers."""

from __future__ import annotations

from typing import Callable, List, Optional

from qgis.core import QgsGeometry

from ..core.models import (
    CHECK_FAIL,
    CHECK_NOT_CHECKED,
    CHECK_PASS,
    Finding,
    LayerSnapshot,
    RuleResult,
    new_finding_id,
)
from ..rules.model import Rule


CancelCallback = Callable[[], bool]


def geometry_from_record(wkt: Optional[str]) -> Optional[QgsGeometry]:
    if wkt is None:
        return None
    if wkt == "":
        return QgsGeometry()
    geom = QgsGeometry.fromWkt(wkt)
    return geom


def make_finding(
    rule: Rule,
    snapshot: LayerSnapshot,
    feature_id: Optional[int],
    message: str,
    *,
    severity: Optional[str] = None,
    review_status: str = "confirmed",
    extra: Optional[dict] = None,
) -> Finding:
    evidence = {"message": message}
    if extra:
        evidence.update(extra)
    return Finding(
        id=new_finding_id(),
        rule_id=rule.id,
        rule_type=rule.type,
        layer_id=snapshot.layer_id,
        layer_name=snapshot.layer_name,
        feature_id=feature_id,
        severity=severity or rule.severity,
        evidence=evidence,
        review_status=review_status,
        check_status=CHECK_FAIL,
    )


def result_from_findings(
    rule: Rule,
    snapshot: LayerSnapshot,
    findings: List[Finding],
    *,
    not_checked_reason: str = "",
) -> RuleResult:
    if not_checked_reason:
        return RuleResult(
            rule_id=rule.id,
            rule_type=rule.type,
            layer_id=snapshot.layer_id,
            layer_name=snapshot.layer_name,
            status=CHECK_NOT_CHECKED,
            findings=[],
            message=not_checked_reason,
        )
    status = CHECK_FAIL if findings else CHECK_PASS
    return RuleResult(
        rule_id=rule.id,
        rule_type=rule.type,
        layer_id=snapshot.layer_id,
        layer_name=snapshot.layer_name,
        status=status,
        findings=findings,
        message="" if findings else "No issues found",
    )
