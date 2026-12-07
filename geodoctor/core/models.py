# -*- coding: utf-8 -*-
"""Shared data models (findings, snapshots, check statuses)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
import uuid


CHECK_PASS = "pass"
CHECK_FAIL = "fail"
CHECK_MANUAL = "manual_check"
CHECK_NOT_CHECKED = "not_checked"

REVIEW_CONFIRMED = "confirmed"
REVIEW_NEEDS_REVIEW = "needs_review"

SEVERITY_ERROR = "error"
SEVERITY_WARNING = "warning"
SEVERITY_INFO = "info"


def new_finding_id() -> str:
    return str(uuid.uuid4())


@dataclass
class FieldInfo:
    name: str
    type_name: str
    is_numeric: bool = False


@dataclass
class FeatureRecord:
    """Thread-safe feature payload (no live QgsFeature / layer refs)."""

    fid: int
    wkt: Optional[str]
    attrs: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LayerSnapshot:
    """Immutable layer extract safe to use inside QgsTask."""

    layer_id: str
    layer_name: str
    crs_authid: str
    wkb_type_name: str
    is_polygon: bool
    is_line: bool
    is_point: bool
    extent: Tuple[float, float, float, float]
    feature_count: int
    fields: List[FieldInfo]
    features: List[FeatureRecord]


@dataclass
class Finding:
    """One QC finding produced by a check."""

    id: str
    rule_id: str
    layer_id: str
    layer_name: str
    feature_id: Optional[int]
    severity: str
    evidence: Dict[str, Any] = field(default_factory=dict)
    review_status: str = REVIEW_CONFIRMED
    check_status: str = CHECK_FAIL
    rule_type: str = ""


@dataclass
class RuleResult:
    """Aggregate outcome for one rule on one layer."""

    rule_id: str
    rule_type: str
    layer_id: str
    layer_name: str
    status: str
    findings: List[Finding] = field(default_factory=list)
    message: str = ""


@dataclass
class ProfileFieldStats:
    name: str
    type_name: str
    null_count: int = 0
    distinct_count: int = 0
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    mean_value: Optional[float] = None


@dataclass
class LayerProfile:
    layer_id: str
    layer_name: str
    geometry_type: str
    crs_authid: str
    extent: Tuple[float, float, float, float]
    feature_count: int
    field_stats: List[ProfileFieldStats] = field(default_factory=list)
