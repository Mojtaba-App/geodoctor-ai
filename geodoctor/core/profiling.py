# -*- coding: utf-8 -*-
"""Layer profiling from a thread-safe snapshot."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Set

from .models import LayerProfile, LayerSnapshot, ProfileFieldStats


def profile_snapshot(snapshot: LayerSnapshot, distinct_limit: int = 5000) -> LayerProfile:
    """Compute profile statistics without touching QGIS project layers."""
    nulls: Dict[str, int] = defaultdict(int)
    distinct: Dict[str, Set[Any]] = {f.name: set() for f in snapshot.fields}
    numeric_vals: Dict[str, List[float]] = {f.name: [] for f in snapshot.fields if f.is_numeric}
    capped: Dict[str, bool] = {f.name: False for f in snapshot.fields}

    for feature in snapshot.features:
        for field in snapshot.fields:
            value = feature.attrs.get(field.name)
            if value is None or value == "":
                nulls[field.name] += 1
                continue
            if not capped[field.name]:
                bucket = distinct[field.name]
                if len(bucket) < distinct_limit:
                    try:
                        bucket.add(value if not isinstance(value, (list, dict)) else repr(value))
                    except TypeError:
                        bucket.add(repr(value))
                else:
                    capped[field.name] = True
            if field.is_numeric:
                try:
                    numeric_vals[field.name].append(float(value))
                except (TypeError, ValueError):
                    pass

    field_stats: List[ProfileFieldStats] = []
    for field in snapshot.fields:
        stats = ProfileFieldStats(
            name=field.name,
            type_name=field.type_name,
            null_count=nulls[field.name],
            distinct_count=len(distinct[field.name]),
        )
        values = numeric_vals.get(field.name) or []
        if values:
            stats.min_value = min(values)
            stats.max_value = max(values)
            stats.mean_value = sum(values) / len(values)
        field_stats.append(stats)

    return LayerProfile(
        layer_id=snapshot.layer_id,
        layer_name=snapshot.layer_name,
        geometry_type=snapshot.wkb_type_name,
        crs_authid=snapshot.crs_authid or "undefined",
        extent=snapshot.extent,
        feature_count=snapshot.feature_count,
        field_stats=field_stats,
    )
