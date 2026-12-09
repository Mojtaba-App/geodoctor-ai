# -*- coding: utf-8 -*-
"""AI URL policy + rules import/export (no QGIS runtime)."""

from __future__ import annotations

import json
import os
import tempfile
import unittest

from geodoctor.ai.url_policy import ai_host, validate_ai_endpoint
from geodoctor.core.api_config import validate_cloud_api_url
from geodoctor.rules.io import document_to_rules, load_rules_file, rules_to_document, save_rules_file
from geodoctor.rules.model import Rule


class UrlPolicyTests(unittest.TestCase):
    def test_https_ok(self):
        self.assertIsNone(validate_ai_endpoint("https://api.example.com/v1"))

    def test_http_remote_rejected(self):
        self.assertIsNotNone(validate_ai_endpoint("http://api.example.com/v1"))

    def test_http_localhost_ok(self):
        self.assertIsNone(validate_ai_endpoint("http://127.0.0.1:11434/v1"))
        self.assertEqual(ai_host("http://localhost:11434/v1"), "localhost")

    def test_cloud_fill_in_rejected(self):
        self.assertIsNotNone(validate_cloud_api_url("https://FILL_IN_DOMAIN.ir/api/v1"))

    def test_cloud_http_loopback_ok(self):
        self.assertIsNone(validate_cloud_api_url("http://127.0.0.1:8765/api/v1"))

    def test_cloud_http_remote_rejected(self):
        self.assertIsNotNone(validate_cloud_api_url("http://example.com/api/v1"))


class RulesIoTests(unittest.TestCase):
    def test_roundtrip(self):
        rules = [
            Rule(
                id="r1",
                type="invalid_geometry",
                active=True,
                severity="error",
                target_layer="parcels",
                parameters={},
                source_clause="geom must be valid",
                origin="manual",
            )
        ]
        manual = [{"id": "m1", "source_clause": "check manually", "note": ""}]
        doc = rules_to_document(rules, manual, name="t")
        back_rules, back_manual = document_to_rules(doc)
        self.assertEqual(len(back_rules), 1)
        self.assertEqual(back_rules[0].id, "r1")
        self.assertEqual(len(back_manual), 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "rules.json")
            save_rules_file(path, rules, manual, name="t")
            loaded_rules, loaded_manual = load_rules_file(path)
            self.assertEqual(loaded_rules[0].type, "invalid_geometry")
            self.assertEqual(loaded_manual[0]["id"], "m1")
            with open(path, encoding="utf-8") as handle:
                raw = json.load(handle)
            self.assertEqual(raw["schema_version"], "1.0")


if __name__ == "__main__":
    unittest.main()
