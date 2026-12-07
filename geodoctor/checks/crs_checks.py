# -*- coding: utf-8 -*-
"""CRS deterministic check."""

from __future__ import annotations

from ..core.models import LayerSnapshot, RuleResult
from ..rules.model import Rule
from .base import CancelCallback, make_finding, result_from_findings


def check_crs_expected(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    if is_canceled():
        return result_from_findings(rule, snapshot, [])

    params = rule.parameters or {}
    expected = (params.get("expected_authid") or "").strip()
    allow_undefined = bool(params.get("allow_undefined", False))

    if not expected:
        # Still detect missing CRS as a useful offline signal when expected is unset.
        if not snapshot.crs_authid and not allow_undefined:
            findings = [
                make_finding(
                    rule,
                    snapshot,
                    None,
                    "Layer CRS is missing or undefined",
                    extra={"crs_authid": ""},
                )
            ]
            return result_from_findings(rule, snapshot, findings)
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason="No expected_authid configured; only undefined CRS was evaluable",
        )

    actual = snapshot.crs_authid or ""
    if not actual:
        if allow_undefined:
            return result_from_findings(rule, snapshot, [])
        findings = [
            make_finding(
                rule,
                snapshot,
                None,
                f"Missing CRS; expected {expected}",
                extra={"expected_authid": expected, "crs_authid": ""},
            )
        ]
        return result_from_findings(rule, snapshot, findings)

    if actual.upper() != expected.upper():
        findings = [
            make_finding(
                rule,
                snapshot,
                None,
                f"Unexpected CRS {actual}; expected {expected}",
                extra={"expected_authid": expected, "crs_authid": actual},
            )
        ]
        return result_from_findings(rule, snapshot, findings)

    return result_from_findings(rule, snapshot, [])
