# -*- coding: utf-8 -*-
"""Unit tests for workflow step gating (no QGIS required)."""

from __future__ import annotations

import unittest
from types import SimpleNamespace

from geodoctor.ui import step_gate


class StepGateTests(unittest.TestCase):
    def test_rules_ready(self) -> None:
        self.assertFalse(step_gate.rules_ready([]))
        self.assertFalse(
            step_gate.rules_ready([SimpleNamespace(active=False)])
        )
        self.assertTrue(
            step_gate.rules_ready(
                [SimpleNamespace(active=False), SimpleNamespace(active=True)]
            )
        )

    def test_max_reachable_sequence(self) -> None:
        self.assertEqual(
            step_gate.max_reachable_step(
                data_done=False,
                rules_ok=False,
                check_done=False,
                rules_stale=False,
                fix_done=False,
            ),
            0,
        )
        self.assertEqual(
            step_gate.max_reachable_step(
                data_done=True,
                rules_ok=False,
                check_done=False,
                rules_stale=False,
                fix_done=False,
            ),
            1,
        )
        self.assertEqual(
            step_gate.max_reachable_step(
                data_done=True,
                rules_ok=True,
                check_done=False,
                rules_stale=False,
                fix_done=False,
            ),
            2,
        )
        self.assertEqual(
            step_gate.max_reachable_step(
                data_done=True,
                rules_ok=True,
                check_done=True,
                rules_stale=False,
                fix_done=False,
            ),
            3,
        )
        self.assertEqual(
            step_gate.max_reachable_step(
                data_done=True,
                rules_ok=True,
                check_done=True,
                rules_stale=False,
                fix_done=True,
            ),
            4,
        )
        # Stale checks lock Fix/Report.
        self.assertEqual(
            step_gate.max_reachable_step(
                data_done=True,
                rules_ok=True,
                check_done=True,
                rules_stale=True,
                fix_done=True,
            ),
            2,
        )

    def test_blocked_and_clamp(self) -> None:
        self.assertEqual(step_gate.blocked_steps(1), [2, 3, 4])
        allowed, target = step_gate.clamp_step(3, 1)
        self.assertFalse(allowed)
        self.assertEqual(target, 1)
        allowed, target = step_gate.clamp_step(1, 3)
        self.assertTrue(allowed)
        self.assertEqual(target, 1)


if __name__ == "__main__":
    unittest.main()
