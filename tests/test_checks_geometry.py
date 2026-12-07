# -*- coding: utf-8 -*-
"""Geometry check unit tests (require QGIS Python)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geodoctor.checks.geometry_checks import (  # noqa: E402
    check_duplicate_geometry,
    check_invalid_geometry,
    check_null_or_empty_geometry,
    check_polygon_overlaps,
)
from geodoctor.core.models import (  # noqa: E402
    CHECK_FAIL,
    CHECK_PASS,
    FeatureRecord,
    FieldInfo,
    LayerSnapshot,
)
from geodoctor.rules.model import Rule  # noqa: E402


def _poly_snapshot(features):
    return LayerSnapshot(
        layer_id="L1",
        layer_name="Parcels",
        crs_authid="EPSG:32639",
        wkb_type_name="Polygon",
        is_polygon=True,
        is_line=False,
        is_point=False,
        extent=(0, 0, 20, 20),
        feature_count=len(features),
        fields=[FieldInfo("id", "Integer", True)],
        features=features,
    )


class GeometryCheckTests(unittest.TestCase):
    def test_null_geometry(self):
        snap = _poly_snapshot(
            [
                FeatureRecord(1, "POLYGON((0 0,1 0,1 1,0 1,0 0))", {"id": 1}),
                FeatureRecord(2, None, {"id": 2}),
                FeatureRecord(3, "", {"id": 3}),
            ]
        )
        rule = Rule("r1", "null_or_empty_geometry", True, "error", "Parcels")
        result = check_null_or_empty_geometry(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_FAIL)
        self.assertEqual({f.feature_id for f in result.findings}, {2, 3})

    def test_duplicate_geometry(self):
        wkt = "POLYGON((0 0,2 0,2 2,0 2,0 0))"
        snap = _poly_snapshot(
            [
                FeatureRecord(1, wkt, {"id": 1}),
                FeatureRecord(2, wkt, {"id": 2}),
                FeatureRecord(3, "POLYGON((5 5,6 5,6 6,5 6,5 5))", {"id": 3}),
            ]
        )
        rule = Rule("r2", "duplicate_geometry", True, "error", "Parcels")
        result = check_duplicate_geometry(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_FAIL)
        self.assertTrue({1, 2}.issubset({f.feature_id for f in result.findings}))

    def test_invalid_bowtie_or_pass_valid(self):
        snap = _poly_snapshot(
            [FeatureRecord(1, "POLYGON((0 0,1 0,1 1,0 1,0 0))", {"id": 1})]
        )
        rule = Rule("r3", "invalid_geometry", True, "error", "Parcels")
        result = check_invalid_geometry(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_PASS)

    def test_polygon_overlap(self):
        snap = _poly_snapshot(
            [
                FeatureRecord(1, "POLYGON((0 0,4 0,4 4,0 4,0 0))", {"id": 1}),
                FeatureRecord(2, "POLYGON((2 2,6 2,6 6,2 6,2 2))", {"id": 2}),
            ]
        )
        rule = Rule("r4", "polygon_overlaps", True, "error", "Parcels")
        result = check_polygon_overlaps(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_FAIL)
        self.assertGreaterEqual(len(result.findings), 2)


if __name__ == "__main__":
    unittest.main()
