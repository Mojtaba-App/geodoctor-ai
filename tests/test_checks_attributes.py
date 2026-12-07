# -*- coding: utf-8 -*-
"""Attribute / CRS check unit tests (require QGIS Python only for package import chain)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geodoctor.checks.attribute_checks import (  # noqa: E402
    check_allowed_values_or_range,
    check_field_uniqueness,
    check_required_field_empty,
)
from geodoctor.checks.crs_checks import check_crs_expected  # noqa: E402
from geodoctor.checks.runner import CHECK_DISPATCH, run_checks_on_snapshot  # noqa: E402
from geodoctor.core.models import (  # noqa: E402
    CHECK_FAIL,
    CHECK_NOT_CHECKED,
    CHECK_PASS,
    FeatureRecord,
    FieldInfo,
    LayerSnapshot,
)
from geodoctor.core.profiling import profile_snapshot  # noqa: E402
from geodoctor.rules.model import Rule  # noqa: E402


def _snap(features, crs="EPSG:32639"):
    return LayerSnapshot(
        layer_id="L1",
        layer_name="Demo",
        crs_authid=crs,
        wkb_type_name="Point",
        is_polygon=False,
        is_line=False,
        is_point=True,
        extent=(0, 0, 1, 1),
        feature_count=len(features),
        fields=[
            FieldInfo("code", "String", False),
            FieldInfo("val", "Real", True),
        ],
        features=features,
    )


class AttributeCheckTests(unittest.TestCase):
    def test_required_field(self):
        snap = _snap(
            [
                FeatureRecord(1, "POINT(0 0)", {"code": "A", "val": 1}),
                FeatureRecord(2, "POINT(1 1)", {"code": "  ", "val": 2}),
            ]
        )
        rule = Rule(
            "r1",
            "required_field_empty",
            True,
            "error",
            "Demo",
            parameters={"field": "code", "treat_whitespace_as_empty": True},
        )
        result = check_required_field_empty(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_FAIL)
        self.assertEqual(result.findings[0].feature_id, 2)

    def test_required_missing_param_not_checked(self):
        snap = _snap([FeatureRecord(1, "POINT(0 0)", {"code": "A", "val": 1})])
        rule = Rule("r2", "required_field_empty", True, "error", "Demo", parameters={})
        result = check_required_field_empty(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_NOT_CHECKED)

    def test_allowed_and_range(self):
        snap = _snap(
            [
                FeatureRecord(1, "POINT(0 0)", {"code": "A", "val": 5}),
                FeatureRecord(2, "POINT(0 0)", {"code": "Z", "val": 50}),
            ]
        )
        rule = Rule(
            "r3",
            "allowed_values_or_range",
            True,
            "error",
            "Demo",
            parameters={"field": "code", "allowed_values": ["A", "B"]},
        )
        result = check_allowed_values_or_range(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_FAIL)
        self.assertEqual(result.findings[0].feature_id, 2)

        rule2 = Rule(
            "r4",
            "allowed_values_or_range",
            True,
            "error",
            "Demo",
            parameters={"field": "val", "minimum": 0, "maximum": 10},
        )
        result2 = check_allowed_values_or_range(rule2, snap, lambda: False)
        self.assertEqual(result2.status, CHECK_FAIL)
        self.assertEqual(result2.findings[0].feature_id, 2)

    def test_uniqueness(self):
        snap = _snap(
            [
                FeatureRecord(1, "POINT(0 0)", {"code": "A", "val": 1}),
                FeatureRecord(2, "POINT(1 1)", {"code": "A", "val": 2}),
            ]
        )
        rule = Rule(
            "r5",
            "field_uniqueness",
            True,
            "error",
            "Demo",
            parameters={"fields": ["code"]},
        )
        result = check_field_uniqueness(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_FAIL)

    def test_crs_expected(self):
        snap = _snap([FeatureRecord(1, "POINT(0 0)", {"code": "A", "val": 1})], crs="")
        rule = Rule(
            "r6",
            "crs_expected",
            True,
            "error",
            "Demo",
            parameters={"expected_authid": "EPSG:32639"},
        )
        result = check_crs_expected(rule, snap, lambda: False)
        self.assertEqual(result.status, CHECK_FAIL)

        snap_ok = _snap([FeatureRecord(1, "POINT(0 0)", {"code": "A", "val": 1})])
        result_ok = check_crs_expected(rule, snap_ok, lambda: False)
        self.assertEqual(result_ok.status, CHECK_PASS)

    def test_dispatch_has_ten_types(self):
        self.assertEqual(len(CHECK_DISPATCH), 10)

    def test_runner_exception_becomes_not_checked(self):
        snap = _snap([FeatureRecord(1, "POINT(0 0)", {"code": "A", "val": 1})])
        rule = Rule("rx", "required_field_empty", True, "error", "Demo", parameters={"field": "nope"})
        results = run_checks_on_snapshot(snap, [rule], lambda: False)
        self.assertEqual(results[0].status, CHECK_NOT_CHECKED)

    def test_profiling_nulls_and_stats(self):
        snap = _snap(
            [
                FeatureRecord(1, "POINT(0 0)", {"code": "A", "val": 2}),
                FeatureRecord(2, "POINT(1 1)", {"code": None, "val": 4}),
            ]
        )
        profile = profile_snapshot(snap)
        self.assertEqual(profile.feature_count, 2)
        code_stats = next(s for s in profile.field_stats if s.name == "code")
        self.assertEqual(code_stats.null_count, 1)
        val_stats = next(s for s in profile.field_stats if s.name == "val")
        self.assertEqual(val_stats.min_value, 2)
        self.assertEqual(val_stats.max_value, 4)


if __name__ == "__main__":
    unittest.main()
