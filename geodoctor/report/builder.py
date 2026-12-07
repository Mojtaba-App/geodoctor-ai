# -*- coding: utf-8 -*-
"""Build bilingual compliance report rows from rule results."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional

from ..core.models import CHECK_FAIL, CHECK_NOT_CHECKED, CHECK_PASS, RuleResult
from ..rules.model import Rule


@dataclass
class ReportRow:
    requirement: str
    source_clause: str
    status: str
    evidence: str
    affected_features: str
    rule_id: str = ""
    layer_name: str = ""


@dataclass
class ComplianceReport:
    title: str
    generated_at_utc: str
    plugin_version: str
    qgis_version: str
    rule_set_version: str
    datasets: List[Dict[str, str]] = field(default_factory=list)
    rows: List[ReportRow] = field(default_factory=list)
    score: Optional[float] = None
    score_formula: str = ""
    disclaimer_en: str = (
        "Checks ran on the user's computer. This report is not an official certification."
    )
    disclaimer_fa: str = (
        "بررسی‌ها روی رایانه کاربر اجرا شده‌اند. این گزارش گواهی رسمی نیست."
    )


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def build_compliance_report(
    results: List[RuleResult],
    rules: List[Rule],
    *,
    plugin_version: str,
    qgis_version: str,
    rule_set_version: str = "1.0",
    datasets: Optional[List[Dict[str, str]]] = None,
) -> ComplianceReport:
    rules_by_id = {r.id: r for r in rules}
    rows: List[ReportRow] = []
    counted_pass = 0
    counted_total = 0

    for result in results:
        rule = rules_by_id.get(result.rule_id)
        requirement = result.rule_type
        clause = rule.source_clause if rule else ""
        if result.status == CHECK_PASS:
            evidence = result.message or "pass"
            affected = ""
        elif result.status == CHECK_NOT_CHECKED:
            evidence = result.message or "not checked"
            affected = ""
        else:
            evidence = "; ".join(
                str(f.evidence.get("message", "")) for f in result.findings[:20]
            )
            fids = [str(f.feature_id) for f in result.findings if f.feature_id is not None]
            affected = ", ".join(fids[:50])
            if len(fids) > 50:
                affected += ", …"

        rows.append(
            ReportRow(
                requirement=requirement,
                source_clause=clause,
                status=result.status,
                evidence=evidence,
                affected_features=affected,
                rule_id=result.rule_id,
                layer_name=result.layer_name,
            )
        )
        if result.status in (CHECK_PASS, CHECK_FAIL):
            counted_total += 1
            if result.status == CHECK_PASS:
                counted_pass += 1

    score = None
    formula = (
        "score = 100 * (count(status=pass) / count(status in {pass, fail})); "
        "manual_check and not_checked excluded from denominator"
    )
    if counted_total > 0:
        score = round(100.0 * counted_pass / counted_total, 2)

    return ComplianceReport(
        title="GeoDoctor AI Compliance Report",
        generated_at_utc=_utc_now(),
        plugin_version=plugin_version,
        qgis_version=qgis_version,
        rule_set_version=rule_set_version,
        datasets=datasets or [],
        rows=rows,
        score=score,
        score_formula=formula,
    )
