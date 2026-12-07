# -*- coding: utf-8 -*-
"""Geometry-related deterministic checks."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Tuple

from qgis.core import QgsFeature, QgsGeometry, QgsRectangle, QgsSpatialIndex

from ..core.models import LayerSnapshot, REVIEW_NEEDS_REVIEW, RuleResult
from ..rules.model import Rule
from .base import CancelCallback, geometry_from_record, make_finding, result_from_findings


def check_invalid_geometry(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    findings = []
    for feature in snapshot.features:
        if is_canceled():
            break
        geom = geometry_from_record(feature.wkt)
        if geom is None or geom.isNull() or geom.isEmpty():
            continue
        if not geom.isGeosValid():
            errors = geom.validateGeometry()
            detail = "; ".join(errors) if errors else "GEOS invalid"
            findings.append(
                make_finding(
                    rule,
                    snapshot,
                    feature.fid,
                    f"Invalid geometry: {detail}",
                )
            )
    return result_from_findings(rule, snapshot, findings)


def check_null_or_empty_geometry(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    findings = []
    for feature in snapshot.features:
        if is_canceled():
            break
        if feature.wkt is None or feature.wkt == "":
            findings.append(
                make_finding(
                    rule,
                    snapshot,
                    feature.fid,
                    "Null or empty geometry",
                )
            )
            continue
        geom = geometry_from_record(feature.wkt)
        if geom is None or geom.isNull() or geom.isEmpty():
            findings.append(
                make_finding(
                    rule,
                    snapshot,
                    feature.fid,
                    "Null or empty geometry",
                )
            )
    return result_from_findings(rule, snapshot, findings)


def check_duplicate_geometry(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    buckets: Dict[str, List[int]] = defaultdict(list)
    for feature in snapshot.features:
        if is_canceled():
            break
        geom = geometry_from_record(feature.wkt)
        if geom is None or geom.isNull() or geom.isEmpty():
            continue
        key = geom.asWkt()
        buckets[key].append(feature.fid)

    findings = []
    for _wkt, fids in buckets.items():
        if len(fids) < 2:
            continue
        for fid in fids:
            findings.append(
                make_finding(
                    rule,
                    snapshot,
                    fid,
                    f"Duplicate geometry shared by features {fids}",
                    extra={"duplicate_fids": fids},
                )
            )
    return result_from_findings(rule, snapshot, findings)


def _build_index(snapshot: LayerSnapshot) -> Tuple[QgsSpatialIndex, Dict[int, QgsGeometry]]:
    index = QgsSpatialIndex()
    geoms: Dict[int, QgsGeometry] = {}
    for feature in snapshot.features:
        geom = geometry_from_record(feature.wkt)
        if geom is None or geom.isNull() or geom.isEmpty():
            continue
        geoms[feature.fid] = QgsGeometry(geom)
        # QgsSpatialIndex.addFeature needs QgsFeature in newer API
        fake = QgsFeature(feature.fid)
        fake.setGeometry(geom)
        index.addFeature(fake)
    return index, geoms


def check_polygon_overlaps(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    if not snapshot.is_polygon:
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason="Layer is not polygon geometry",
        )
    index, geoms = _build_index(snapshot)
    findings = []
    seen_pairs = set()
    for fid, geom in geoms.items():
        if is_canceled():
            break
        candidates = index.intersects(geom.boundingBox())
        for other_id in candidates:
            if other_id <= fid:
                continue
            pair = (fid, other_id)
            if pair in seen_pairs:
                continue
            other = geoms.get(other_id)
            if other is None:
                continue
            if geom.overlaps(other) or (geom.intersects(other) and not geom.touches(other)):
                # Exclude exact equals (handled by duplicate check) and touch-only.
                if geom.equals(other):
                    continue
                inter = geom.intersection(other)
                if inter is None or inter.isEmpty():
                    continue
                # Ignore boundary-only intersections
                if inter.type() == 0 or inter.type() == 1:  # point/line leftovers
                    # If intersection has area, it's a real overlap
                    if inter.area() <= 0:
                        continue
                if inter.area() <= 0 and not inter.isGeosValid():
                    continue
                if float(inter.area() or 0) <= 0:
                    continue
                seen_pairs.add(pair)
                msg = f"Polygon overlap between features {fid} and {other_id}"
                findings.append(
                    make_finding(
                        rule,
                        snapshot,
                        fid,
                        msg,
                        extra={"other_feature_id": other_id, "overlap_area": float(inter.area())},
                    )
                )
                findings.append(
                    make_finding(
                        rule,
                        snapshot,
                        other_id,
                        msg,
                        extra={"other_feature_id": fid, "overlap_area": float(inter.area())},
                    )
                )
    return result_from_findings(rule, snapshot, findings)


def check_polygon_gaps(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    """Approximate coverage gaps: envelope minus unary union. Always needs_review."""
    if not snapshot.is_polygon:
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason="Layer is not polygon geometry",
        )
    geoms = []
    for feature in snapshot.features:
        if is_canceled():
            return result_from_findings(rule, snapshot, [])
        geom = geometry_from_record(feature.wkt)
        if geom is None or geom.isNull() or geom.isEmpty():
            continue
        geoms.append(geom)
    if len(geoms) < 2:
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason="Need at least two polygons to assess gaps",
        )

    union = QgsGeometry.unaryUnion(geoms)
    if union is None or union.isEmpty():
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason="Could not build polygon union for gap analysis",
        )

    xmin, ymin, xmax, ymax = snapshot.extent
    envelope = QgsGeometry.fromRect(QgsRectangle(xmin, ymin, xmax, ymax))
    gaps = envelope.difference(union)
    if gaps is None or gaps.isEmpty() or float(gaps.area() or 0) <= 0:
        return result_from_findings(rule, snapshot, [])

    findings = [
        make_finding(
            rule,
            snapshot,
            None,
            "Possible coverage gaps relative to layer extent (heuristic; needs review)",
            severity=rule.severity or "warning",
            review_status=REVIEW_NEEDS_REVIEW,
            extra={"gap_area": float(gaps.area()), "method": "extent_minus_union"},
        )
    ]
    return result_from_findings(rule, snapshot, findings)


def check_min_area_or_length(
    rule: Rule, snapshot: LayerSnapshot, is_canceled: CancelCallback
) -> RuleResult:
    params = rule.parameters or {}
    minimum = params.get("minimum")
    if minimum is None:
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason="Missing parameters.minimum",
        )
    try:
        minimum = float(minimum)
    except (TypeError, ValueError):
        return result_from_findings(
            rule,
            snapshot,
            [],
            not_checked_reason="parameters.minimum is not numeric",
        )

    role = params.get("geometry_role")
    if not role:
        if snapshot.is_polygon:
            role = "area"
        elif snapshot.is_line:
            role = "length"
        else:
            return result_from_findings(
                rule,
                snapshot,
                [],
                not_checked_reason="geometry_role not set and layer is not polygon/line",
            )

    findings = []
    for feature in snapshot.features:
        if is_canceled():
            break
        geom = geometry_from_record(feature.wkt)
        if geom is None or geom.isNull() or geom.isEmpty():
            continue
        if role == "area":
            value = float(geom.area())
            label = "area"
        else:
            value = float(geom.length())
            label = "length"
        if value < minimum:
            findings.append(
                make_finding(
                    rule,
                    snapshot,
                    feature.fid,
                    f"{label} {value} is below minimum {minimum}",
                    extra={"value": value, "minimum": minimum, "unit": params.get("unit")},
                )
            )
    return result_from_findings(rule, snapshot, findings)
