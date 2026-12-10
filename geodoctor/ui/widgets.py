# -*- coding: utf-8 -*-
"""Shared dock UI widgets: stepper, status strip, RTL-aware tables."""

from __future__ import annotations

from typing import List, Optional, Sequence

from qgis.PyQt.QtCore import QSize, Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor, QPainter, QPen
from qgis.PyQt.QtWidgets import (
    QFrame,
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
from ..core.persian import localize_ui_number
from .bidi import ui_text
from .icons import icon_step_badge

# Compact control height for narrow docks (matches UI_POINT_SIZE ≈ 9pt).
BUTTON_MIN_HEIGHT = 26
_BADGE_SIZE = 26
_BADGE_CENTER_Y = 13  # vertical center of the top badge for connector alignment

_STEP_TIPS = (
    "Tip · Data: select vector layers, then Profile & continue.",
    "Tip · Rules: enable at least one active rule (manual or AI).",
    "Tip · Check: run local checks, then review findings.",
    "Tip · Fix: preview changes; write only to a new GeoPackage copy.",
    "Tip · Report: export free HTML/CSV — not an official seal.",
)


def muted_text_color() -> str:
    """Secondary text colour from the active palette (readable on light and dark themes)."""
    from qgis.PyQt.QtGui import QPalette
    from qgis.PyQt.QtWidgets import QApplication

    app = QApplication.instance()
    if app is None:
        return "rgba(80, 90, 100, 0.85)"
    c = app.palette().color(QPalette.WindowText)
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.68)"


class _DottedStepConnector(QWidget):
    """Delicate dotted line between step badges (aligned to badge mid-height)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("geodoctorStepConnector")
        self.setMinimumWidth(10)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setFixedHeight(_BADGE_SIZE + 4)
        self._lit = False

    def set_lit(self, lit: bool) -> None:
        lit = bool(lit)
        if lit == self._lit:
            return
        self._lit = lit
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802 — Qt API
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        color = QColor(20, 122, 111, 160) if self._lit else QColor(120, 120, 120, 110)
        pen = QPen(color, 1.25, Qt.DotLine)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        y = _BADGE_CENTER_Y + 2
        painter.drawLine(2, y, max(3, self.width() - 2), y)
        painter.end()


class WorkflowStepper(QWidget):
    """Step strip: circular index above each label + dotted connectors."""

    stepActivated = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("geodoctorStepper")
        self._lang = "en"
        self._labels_en = ["Data", "Rules", "Check", "Fix", "Report"]
        self._current = 0
        self._done = set()
        self._stale = set()
        self._blocked = set()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignVCenter)
        self._buttons: List[QToolButton] = []
        self._connectors: List[_DottedStepConnector] = []
        for index, _name in enumerate(self._labels_en):
            if index:
                line = _DottedStepConnector(self)
                layout.addWidget(line, 1)
                self._connectors.append(line)
            btn = QToolButton(self)
            btn.setCheckable(True)
            btn.setAutoRaise(True)
            # Number lives in the circular icon above; caption is the step name only.
            btn.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            btn.setIconSize(QSize(_BADGE_SIZE, _BADGE_SIZE))
            btn.setMinimumWidth(44)
            btn.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
            btn.clicked.connect(lambda _=False, i=index: self.stepActivated.emit(i))
            layout.addWidget(btn, 0, Qt.AlignTop)
            self._buttons.append(btn)
        self.retranslate_ui(self._lang)
        self.refresh()

    def retranslate_ui(self, language: str) -> None:
        self._lang = language
        for index, source in enumerate(self._labels_en):
            # Caption only — localized digit is drawn inside the top circle.
            self._buttons[index].setText(t(source, language))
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

    def _state_for(self, index: int) -> str:
        if index in self._blocked:
            return "blocked"
        if index == self._current:
            return "current"
        if index in self._stale:
            return "stale"
        if index in self._done:
            return "done"
        return "idle"

    def refresh(self) -> None:
        for index, btn in enumerate(self._buttons):
            state = self._state_for(index)
            btn.blockSignals(True)
            btn.setChecked(index == self._current)
            btn.blockSignals(False)
            btn.setEnabled(index not in self._blocked)
            digit = localize_ui_number(index + 1, self._lang)
            btn.setIcon(icon_step_badge(digit, state=state, size=_BADGE_SIZE))
            tip_bits = [t(_STEP_TIPS[index], self._lang)]
            if index in self._done:
                tip_bits.append(t("Done", self._lang))
            if index in self._stale:
                tip_bits.append(t("Stale — re-run this step", self._lang))
            if index in self._blocked:
                tip_bits.append(t("Blocked", self._lang))
            if index == self._current:
                tip_bits.append(t("Current step", self._lang))
            btn.setToolTip(" · ".join(tip_bits))
            btn.setProperty("stepState", state)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        # Connector before step i lights when that step is reached or done.
        for i, line in enumerate(self._connectors):
            nxt = i + 1
            lit = nxt <= self._current or nxt in self._done or i in self._done
            line.set_lit(lit)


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
        self.progress.setTextVisible(True)
        self.progress.setVisible(False)
        self.progress.setStyleSheet(
            "QProgressBar {"
            " border: none; border-radius: 5px; min-height: 18px; max-height: 18px;"
            " background: rgba(20, 122, 111, 0.16); color: palette(window-text); text-align: center;"
            "}"
            "QProgressBar::chunk { background: #147a6f; border-radius: 5px; }"
        )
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
        self.progress.setRange(0, 100)
        self.progress.setVisible(False)
        self.cancel_btn.setVisible(False)
        self.cancel_btn.setEnabled(False)
        self.status_label.setVisible(True)
        self.status_label.setText(message or t("Ready", self._lang))

    def set_busy(self, message: str, value: int = 0, indeterminate: bool = False) -> None:
        self.status_label.setVisible(False)
        self.progress.setVisible(True)
        self.cancel_btn.setVisible(True)
        self.cancel_btn.setEnabled(True)
        self.progress.setFormat(message)
        if indeterminate:
            self.progress.setRange(0, 0)
        else:
            self.progress.setRange(0, 100)
            self.progress.setValue(max(0, min(100, value)))

    def set_progress(self, value: int, message: Optional[str] = None) -> None:
        if self.progress.maximum() == 0:
            self.progress.setRange(0, 100)
        if message:
            self.progress.setFormat(message)
        self.progress.setValue(max(0, min(100, value)))


class StepChrome(QWidget):
    """Icon + title + hint + tip above step content (no overlap)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 4)
        layout.setSpacing(3)
        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(6)
        self.icon_label = QLabel(self)
        self.icon_label.setFixedSize(20, 20)
        self.icon_label.setScaledContents(True)
        self.title = QLabel(self)
        self.title.setWordWrap(True)
        self.title.setStyleSheet("font-weight: 600;")
        self.title.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        title_row.addWidget(self.icon_label, 0, Qt.AlignTop)
        title_row.addWidget(self.title, 1)
        layout.addLayout(title_row)
        self.hint = QLabel(self)
        self.hint.setWordWrap(True)
        self.hint.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout.addWidget(self.hint)
        self.tip = QLabel(self)
        self.tip.setWordWrap(True)
        self.tip.setObjectName("geodoctorTip")
        self.tip.setStyleSheet("color: palette(mid); font-size: 8.5pt;")
        self.tip.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout.addWidget(self.tip)

    def set_icon(self, icon) -> None:
        if icon is None or icon.isNull():
            self.icon_label.clear()
            return
        self.icon_label.setPixmap(icon.pixmap(20, 20))

    def set_tip(self, text: str) -> None:
        self.tip.setText(text or "")
        self.tip.setVisible(bool(text))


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
            btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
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
        self.back_btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
        self.primary_btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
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
    header.setDefaultAlignment(Qt.AlignCenter)
    table.verticalHeader().setVisible(False)
    table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
