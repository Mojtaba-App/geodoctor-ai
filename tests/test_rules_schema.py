# -*- coding: utf-8 -*-
"""Unit tests that do not require a running QGIS app."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from geodoctor.rules.schema import SCHEMA_VERSION, load_rules_schema  # noqa: E402


class RulesSchemaTests(unittest.TestCase):
    def test_schema_version_constant(self):
        self.assertEqual(SCHEMA_VERSION, "1.0")

    def test_schema_loads_and_whitelists_ten_types(self):
        schema = load_rules_schema()
        rule_type = schema["$defs"]["rule"]["properties"]["type"]["enum"]
        self.assertEqual(schema["properties"]["schema_version"]["const"], "1.0")
        self.assertEqual(len(rule_type), 10)
        self.assertIn("polygon_gaps", rule_type)
        self.assertIn("min_area_or_length", rule_type)


if __name__ == "__main__":
    unittest.main()
