# -*- coding: utf-8 -*-
"""Background QgsTask for profiling and checks."""

from __future__ import annotations

from typing import Callable, List, Optional

from qgis.core import QgsTask

from ..core.models import LayerProfile, LayerSnapshot, RuleResult
from ..core.profiling import profile_snapshot
from ..rules.model import Rule
from .runner import run_checks_on_snapshot


class ProfileTask(QgsTask):
    """Profile snapshots off the GUI thread."""

    def __init__(
        self,
        snapshots: List[LayerSnapshot],
        on_completed: Callable[[List[LayerProfile]], None],
        on_failed: Callable[[str], None],
        on_canceled: Callable[[], None],
        description: str = "GeoDoctor profiling",
    ):
        super().__init__(description, QgsTask.CanCancel)
        self._snapshots = snapshots
        self._profiles: List[LayerProfile] = []
        self._error = ""
        self._on_completed = on_completed
        self._on_failed = on_failed
        self._on_canceled = on_canceled

    def run(self) -> bool:
        try:
            total = max(len(self._snapshots), 1)
            for index, snapshot in enumerate(self._snapshots):
                if self.isCanceled():
                    return False
                self._profiles.append(profile_snapshot(snapshot))
                self.setProgress((index + 1) * 100.0 / total)
            return True
        except Exception as exc:  # noqa: BLE001
            self._error = str(exc)
            return False

    def finished(self, result: bool) -> None:
        if self.isCanceled():
            self._on_canceled()
            return
        if not result:
            self._on_failed(self._error or "Profiling failed")
            return
        self._on_completed(self._profiles)


class CheckTask(QgsTask):
    """Run deterministic checks on snapshots off the GUI thread."""

    def __init__(
        self,
        snapshots: List[LayerSnapshot],
        rules: List[Rule],
        on_completed: Callable[[List[RuleResult]], None],
        on_failed: Callable[[str], None],
        on_canceled: Callable[[], None],
        description: str = "GeoDoctor checks",
    ):
        super().__init__(description, QgsTask.CanCancel)
        self._snapshots = snapshots
        self._rules = rules
        self._results: List[RuleResult] = []
        self._error = ""
        self._on_completed = on_completed
        self._on_failed = on_failed
        self._on_canceled = on_canceled

    def run(self) -> bool:
        try:
            total = max(len(self._snapshots), 1)

            def canceled() -> bool:
                return self.isCanceled()

            for index, snapshot in enumerate(self._snapshots):
                if canceled():
                    return False

                def progress(pct: int, base=index, n=total) -> None:
                    self.setProgress(int((base * 100 + pct) / n))

                self._results.extend(
                    run_checks_on_snapshot(
                        snapshot,
                        self._rules,
                        canceled,
                        progress_callback=progress,
                    )
                )
            self.setProgress(100)
            return True
        except Exception as exc:  # noqa: BLE001
            self._error = str(exc)
            return False

    def finished(self, result: bool) -> None:
        if self.isCanceled():
            self._on_canceled()
            return
        if not result:
            self._on_failed(self._error or "Checks failed")
            return
        self._on_completed(self._results)
