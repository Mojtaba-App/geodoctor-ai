# -*- coding: utf-8 -*-
"""Reusable empty / loading / error / cancelled banners (not color-only)."""

from __future__ import annotations

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QFrame, QHBoxLayout, QLabel


class StateBanner(QFrame):
    """Accessible status banner with text role, not color alone."""

    ROLE_EMPTY = "empty"
    ROLE_LOADING = "loading"
    ROLE_ERROR = "error"
    ROLE_CANCELLED = "cancelled"
    ROLE_INFO = "info"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("geodoctorStateBanner")
        self.setFrameShape(QFrame.StyledPanel)
        layout = QHBoxLayout(self)
        self._prefix = QLabel(self)
        self._prefix.setObjectName("geodoctorStatePrefix")
        self._message = QLabel(self)
        self._message.setWordWrap(True)
        self._message.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self._prefix)
        layout.addWidget(self._message, 1)
        self.hide()

    def show_state(self, role: str, message: str) -> None:
        labels = {
            self.ROLE_EMPTY: "[Empty]",
            self.ROLE_LOADING: "[Loading]",
            self.ROLE_ERROR: "[Error]",
            self.ROLE_CANCELLED: "[Cancelled]",
            self.ROLE_INFO: "[Info]",
        }
        self._prefix.setText(self.tr(labels.get(role, "[Info]")))
        self._message.setText(message)
        self.setProperty("role", role)
        self.style().unpolish(self)
        self.style().polish(self)
        self.show()

    def clear(self) -> None:
        self._message.clear()
        self.hide()
