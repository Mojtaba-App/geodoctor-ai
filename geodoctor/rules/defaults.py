# -*- coding: utf-8 -*-
"""Default / domain preset rules (geometry-focused for Phase 4)."""

from __future__ import annotations

from typing import List

from .model import Rule


def default_geometry_rules(layer_name: str, is_polygon: bool, is_line: bool) -> List[Rule]:
    """Active geometry/CRS rules a user can run without a specification."""
    rules = [
        Rule(
            id=f"{layer_name}-invalid_geometry",
            type="invalid_geometry",
            active=True,
            severity="error",
            target_layer=layer_name,
            origin="preset",
        ),
        Rule(
            id=f"{layer_name}-null_or_empty_geometry",
            type="null_or_empty_geometry",
            active=True,
            severity="error",
            target_layer=layer_name,
            origin="preset",
        ),
        Rule(
            id=f"{layer_name}-duplicate_geometry",
            type="duplicate_geometry",
            active=True,
            severity="error",
            target_layer=layer_name,
            origin="preset",
        ),
        Rule(
            id=f"{layer_name}-crs_expected",
            type="crs_expected",
            active=True,
            severity="error",
            target_layer=layer_name,
            parameters={},  # without expected_authid → not_checked
            origin="preset",
        ),
    ]
    if is_polygon:
        rules.extend(
            [
                Rule(
                    id=f"{layer_name}-polygon_overlaps",
                    type="polygon_overlaps",
                    active=True,
                    severity="error",
                    target_layer=layer_name,
                    origin="preset",
                ),
                Rule(
                    id=f"{layer_name}-polygon_gaps",
                    type="polygon_gaps",
                    active=True,
                    severity="warning",
                    target_layer=layer_name,
                    parameters={"needs_review": True},
                    origin="preset",
                ),
                Rule(
                    id=f"{layer_name}-min_area",
                    type="min_area_or_length",
                    active=False,
                    severity="warning",
                    target_layer=layer_name,
                    parameters={"minimum": 1.0, "unit": "map_units", "geometry_role": "area"},
                    origin="preset",
                ),
            ]
        )
    if is_line:
        rules.append(
            Rule(
                id=f"{layer_name}-min_length",
                type="min_area_or_length",
                active=False,
                severity="warning",
                target_layer=layer_name,
                parameters={"minimum": 0.1, "unit": "map_units", "geometry_role": "length"},
                origin="preset",
            )
        )
    return rules


def domain_pack_rules(pack: str, layer_name: str, is_polygon: bool, is_line: bool) -> List[Rule]:
    """Start from geometry defaults; domain packs add inactive attribute templates."""
    rules = default_geometry_rules(layer_name, is_polygon=is_polygon, is_line=is_line)
    if pack == "parcels":
        rules.append(
            Rule(
                id=f"{layer_name}-parcel-id-unique",
                type="field_uniqueness",
                active=False,
                severity="error",
                target_layer=layer_name,
                parameters={"fields": ["parcel_id"], "ignore_nulls": True},
                origin="preset",
                source_clause="Parcel identifier should be unique",
            )
        )
    elif pack == "land_use":
        rules.append(
            Rule(
                id=f"{layer_name}-landuse-required",
                type="required_field_empty",
                active=False,
                severity="error",
                target_layer=layer_name,
                parameters={"field": "land_use", "treat_whitespace_as_empty": True},
                origin="preset",
            )
        )
    elif pack in ("roads", "water"):
        rules.append(
            Rule(
                id=f"{layer_name}-asset-id-unique",
                type="field_uniqueness",
                active=False,
                severity="error",
                target_layer=layer_name,
                parameters={"fields": ["id"], "ignore_nulls": True},
                origin="preset",
            )
        )
    return rules
