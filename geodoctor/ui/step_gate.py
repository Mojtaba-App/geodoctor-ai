# -*- coding: utf-8 -*-
"""Pure step-access rules for the Data → Report workflow."""

from __future__ import annotations

from typing import List, Sequence, Tuple


def rules_ready(rules: Sequence[object]) -> bool:
    """True when at least one rule is active."""
    for rule in rules:
        if bool(getattr(rule, "active", False)):
            return True
    return False


def max_reachable_step(
    *,
    data_done: bool,
    rules_ok: bool,
    check_done: bool,
    rules_stale: bool,
    fix_done: bool,
) -> int:
    """Highest step index the user may open (0..4)."""
    if not data_done:
        return 0
    if not rules_ok:
        return 1
    if not check_done or rules_stale:
        return 2
    if not fix_done:
        return 3
    return 4


def blocked_steps(max_index: int, total: int = 5) -> List[int]:
    return [i for i in range(total) if i > max_index]


def done_steps(
    *,
    data_done: bool,
    rules_ok: bool,
    check_done: bool,
    rules_stale: bool,
    fix_done: bool,
) -> List[int]:
    done: List[int] = []
    if data_done:
        done.append(0)
    if rules_ok:
        done.append(1)
    if check_done and not rules_stale:
        done.append(2)
    if fix_done and check_done and not rules_stale:
        done.append(3)
        done.append(4)
    return done


def stale_steps(*, check_done: bool, rules_stale: bool) -> List[int]:
    if check_done and rules_stale:
        return [2, 3, 4]
    return []


def clamp_step(index: int, max_index: int) -> Tuple[bool, int]:
    """Return (allowed, target). If blocked, target is max_index."""
    if index < 0:
        return False, 0
    if index <= max_index:
        return True, index
    return False, max_index
