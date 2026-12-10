# -*- coding: utf-8 -*-
"""Propose safe attribute / geometry fixes from snapshots and findings."""

from __future__ import annotations

from typing import Iterable, List, Set

from qgis.core import QgsGeometry

from ..core.layer_snapshot import WorkCancelled
from ..core.models import Finding, LayerSnapshot
from ..core.persian import propose_text_fix
from .models import FixPreviewItem


def propose_persian_cleanup_fixes(
    snapshots: Iterable[LayerSnapshot],
    *,
    digit_style: str = "persian",
    on_progress=None,
    should_cancel=None,
) -> List[FixPreviewItem]:
    items: List[FixPreviewItem] = []
    seen = 0
    for snapshot in snapshots:
        string_fields = [
            f.name
            for f in snapshot.fields
            if f.type_name.lower() in ("string", "text", "varchar", "char", "qstring")
            or not f.is_numeric
        ]
        # Prefer declared string-like; still skip obvious numeric fields
        string_fields = [f.name for f in snapshot.fields if not f.is_numeric]
        for feature in snapshot.features:
            if should_cancel is not None and should_cancel():
                raise WorkCancelled()
            seen += 1
            if on_progress is not None and (seen == 1 or seen % 250 == 0):
                on_progress(seen, snapshot.layer_name)
            for field_name in string_fields:
                value = feature.attrs.get(field_name)
                proposed = propose_text_fix(value, digit_style=digit_style)
                if not proposed:
                    continue
                old, new = proposed
                items.append(
                    FixPreviewItem(
                        layer_id=snapshot.layer_id,
                        layer_name=snapshot.layer_name,
                        feature_id=feature.fid,
                        field=field_name,
                        old_value=old,
                        new_value=new,
                        rule="persian_cleanup",
                        selected=True,
                    )
                )
    return items


def propose_make_valid_fixes(
    snapshots: Iterable[LayerSnapshot],
    findings: Iterable[Finding],
    on_progress=None,
    should_cancel=None,
) -> List[FixPreviewItem]:
    """Propose geometry makeValid for invalid_geometry findings only."""
    invalid_fids: Set[tuple] = set()
    for finding in findings:
        if finding.rule_type == "invalid_geometry" and finding.feature_id is not None:
            invalid_fids.add((finding.layer_id, int(finding.feature_id)))

    items: List[FixPreviewItem] = []
    snap_by_id = {s.layer_id: s for s in snapshots}
    seen = 0
    total = max(len(invalid_fids), 1)
    for layer_id, fid in sorted(invalid_fids):
        if should_cancel is not None and should_cancel():
            raise WorkCancelled()
        seen += 1
        if on_progress is not None and (seen == 1 or seen % 25 == 0):
            on_progress(seen, total)
        snapshot = snap_by_id.get(layer_id)
        if snapshot is None:
            continue
        feature = next((f for f in snapshot.features if f.fid == fid), None)
        if feature is None or not feature.wkt:
            continue
        geom = QgsGeometry.fromWkt(feature.wkt)
        if geom is None or geom.isNull():
            continue
        if geom.isGeosValid():
            continue
        fixed = geom.makeValid()
        if fixed is None or fixed.isEmpty():
            continue
        new_wkt = fixed.asWkt()
        if new_wkt == feature.wkt:
            continue
        items.append(
            FixPreviewItem(
                layer_id=layer_id,
                layer_name=snapshot.layer_name,
                feature_id=fid,
                field="__geometry__",
                old_value=feature.wkt[:120] + ("…" if len(feature.wkt) > 120 else ""),
                new_value=new_wkt[:120] + ("…" if len(new_wkt) > 120 else ""),
                rule="make_valid_geometry",
                selected=True,
            )
        )
        # store full WKT on object for apply step via attributes not truncated
        items[-1].old_value = feature.wkt
        items[-1].new_value = new_wkt
    return items
