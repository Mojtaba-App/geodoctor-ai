# -*- coding: utf-8 -*-
"""Compact UI constants (no QGIS / Qt widgets required)."""

from __future__ import annotations

import ast
import os
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))


class UiCompactTests(unittest.TestCase):
    def test_point_size_is_compact(self) -> None:
        from geodoctor.core.i18n import UI_POINT_SIZE

        self.assertIsInstance(UI_POINT_SIZE, int)
        self.assertGreaterEqual(UI_POINT_SIZE, 8)
        self.assertLessEqual(UI_POINT_SIZE, 10)

    def test_button_min_height_constant(self) -> None:
        # Import path without constructing Qt widgets: parse source.
        path = os.path.join(ROOT, "geodoctor", "ui", "widgets.py")
        with open(path, encoding="utf-8") as handle:
            tree = ast.parse(handle.read())
        value = None
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "BUTTON_MIN_HEIGHT":
                        value = ast.literal_eval(node.value)
        self.assertEqual(value, 26)

    def test_scroll_helpers_present(self) -> None:
        path = os.path.join(ROOT, "geodoctor", "ui", "steps.py")
        with open(path, encoding="utf-8") as handle:
            source = handle.read()
        self.assertIn("def _make_scroll_area", source)
        self.assertIn("def _prepare_scroll_body", source)
        self.assertIn("def _begin_step_shell", source)
        self.assertIn("QSizePolicy.Minimum", source)
        self.assertIn("geodoctorScroll", source)


if __name__ == "__main__":
    unittest.main()
