# -*- coding: utf-8 -*-
"""Shared dock UI widgets: stepper, status strip, RTL-aware tables."""

from __future__ import annotations

from typing import List, Optional, Sequence

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from ..core.i18n import t
from .bidi import ui_text


class WorkflowStepper(QWidget):
    """Numbered step strip: current / done / blocked / stale."""

    stepActivated = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = "en"
        self._labels_en = ["Data", "Rules", "Check", "Fix", "Report"]
        self._current = 0
        self._done = set()
        self._stale = set()
        self._blocked = set()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self._buttons: List[QToolButton] = []
        for index, _name in enumerate(self._labels_en):
            btn = QToolButton(self)
            btn.setCheckable(True)
            btn.setAutoRaise(True)
            btn.setToolButtonStyle(Qt.ToolButtonTextOnly)
            btn.clicked.connect(lambda _=False, i=index: self.stepActivated.emit(i))
            layout.addWidget(btn, 1)
            self._buttons.append(btn)
        self.retranslate_ui(self._lang)
        self.refresh()

    def retranslate_ui(self, language: str) -> None:
        self._lang = language
        for index, source in enumerate(self._labels_en):
            label = t(source, language)
            # FA/RTL: put the step number after the word so it stays on the visual trailing side.
            if language == "fa":
                self._buttons[index].setText(f"{label} {index + 1}")
            else:
                self._buttons[index].setText(f"{index + 1} {label}")
        self.refresh()

    def set_states(
        self,
        current: int,
        *,
        done: Optional[Sequence[int]] = None,
        stale: Optional[Sequence[int]] = None,
        blocked: Optional[Sequence[int]] = None,
    ) -> None:
        self._current = current
        self._done = set(done or [])
        self._stale = set(stale or [])
        self._blocked = set(blocked or [])
        self.refresh()

    def refresh(self) -> None:
        for index, btn in enumerate(self._buttons):
            btn.blockSignals(True)
            btn.setChecked(index == self._current)
            btn.blockSignals(False)
            btn.setEnabled(index not in self._blocked)
            tip_bits = []
            if index in self._done:
                tip_bits.append(t("Done", self._lang))
            if index in self._stale:
                tip_bits.append(t("Stale — re-run this step", self._lang))
            if index in self._blocked:
                tip_bits.append(t("Blocked", self._lang))
            if index == self._current:
                tip_bits.append(t("Current step", self._lang))
            btn.setToolTip(" · ".join(tip_bits) if tip_bits else "")
            # Visual weight via accessible name / property for themes
            state = "current"
            if index in self._blocked:
                state = "blocked"
            elif index in self._stale:
                state = "stale"
            elif index in self._done:
                state = "done"
            btn.setProperty("stepState", state)
            btn.style().unpolish(btn)
            btn.style().polish(btn)


class StatusStrip(QWidget):
    """Idle text, or progress + cancel only while a task runs."""

    cancelRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = "en"
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.status_label = QLabel(self)
        self.status_label.setWordWrap(True)
        self.progress = QProgressBar(self)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setVisible(False)
        self.cancel_btn = QPushButton(self)
        self.cancel_btn.setVisible(False)
        self.cancel_btn.clicked.connect(self.cancelRequested.emit)
        layout.addWidget(self.status_label, 1)
        layout.addWidget(self.progress, 1)
        layout.addWidget(self.cancel_btn)
        self.set_idle()

    def retranslate_ui(self, language: str) -> None:
        self._lang = language
        self.cancel_btn.setText(ui_text(t("Cancel", language), language, for_button=True))
        if not self.progress.isVisible():
            self.status_label.setText(ui_text(t("Ready", language), language))

    def set_idle(self, message: Optional[str] = None) -> None:
        self.progress.setVisible(False)
        self.cancel_btn.setVisible(False)
        self.cancel_btn.setEnabled(False)
        self.status_label.setVisible(True)
        self.status_label.setText(message or t("Ready", self._lang))

    def set_busy(self, message: str, value: int = 0) -> None:
        self.status_label.setVisible(False)
        self.progress.setVisible(True)
        self.cancel_btn.setVisible(True)
        self.cancel_btn.setEnabled(True)
        self.progress.setFormat(message)
        self.progress.setValue(max(0, min(100, value)))

    def set_progress(self, value: int, message: Optional[str] = None) -> None:
        if message:
            self.progress.setFormat(message)
        self.progress.setValue(max(0, min(100, value)))


class StepChrome(QWidget):
    """Title + one-line instruction above step content (no overlap)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 8)
        layout.setSpacing(6)
        self.title = QLabel(self)
        self.title.setWordWrap(True)
        self.title.setStyleSheet("font-weight: 600;")
        self.title.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.hint = QLabel(self)
        self.hint.setWordWrap(True)
        self.hint.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout.addWidget(self.title)
        layout.addWidget(self.hint)


class ButtonRow(QWidget):
    """Wrapping row of buttons for narrow docks (avoids title/caption collisions)."""

    def __init__(self, parent=None, columns: int = 2):
        super().__init__(parent)
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setHorizontalSpacing(6)
        self._grid.setVerticalSpacing(6)
        self._buttons: List[QPushButton] = []
        self._columns = max(1, columns)

    def set_buttons(self, buttons: Sequence[QPushButton], columns: Optional[int] = None) -> None:
        while self._grid.count():
            self._grid.takeAt(0)
        self._buttons = list(buttons)
        if columns is not None:
            self._columns = max(1, columns)
        for index, btn in enumerate(self._buttons):
            # Do not call setWordWrap — absent on QPushButton in Qt5/QGIS 3.40.
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn.setMinimumHeight(30)
            row, col = divmod(index, self._columns)
            self._grid.addWidget(btn, row, col)


class StepFooter(QWidget):
    """Back + primary action."""

    backClicked = pyqtSignal()
    primaryClicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(8)
        self.back_btn = QPushButton(self)
        self.primary_btn = QPushButton(self)
        self.primary_btn.setDefault(True)
        self.back_btn.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.primary_btn.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.back_btn.setMinimumHeight(30)
        self.primary_btn.setMinimumHeight(30)
        layout.addWidget(self.back_btn)
        layout.addStretch(1)
        layout.addWidget(self.primary_btn)
        self.back_btn.clicked.connect(self.backClicked.emit)
        self.primary_btn.clicked.connect(self.primaryClicked.emit)

    def retranslate(self, back: str, primary: str) -> None:
        self.back_btn.setText(back)
        self.primary_btn.setText(primary)

    def set_primary_enabled(self, enabled: bool, reason: str = "") -> None:
        self.primary_btn.setEnabled(enabled)
        self.primary_btn.setToolTip("" if enabled else reason)


def configure_data_table(table: QTableWidget) -> None:
    """Stretch columns; inherit layout direction (RTL → logical col0 on the right)."""
    table.setAlternatingRowColors(True)
    table.setSelectionBehavior(QTableWidget.SelectRows)
    table.setSelectionMode(QTableWidget.ExtendedSelection)
    table.setWordWrap(False)
    header = table.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.Interactive)
    header.setStretchLastSection(True)
    table.verticalHeader().setVisible(False)
    table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
