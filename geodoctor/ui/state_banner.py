# -*- coding: utf-8 -*-
"""Reusable empty / loading / error / cancelled banners (icon + text, not color-only)."""

from __future__ import annotations

from typing import Optional

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QFrame, QHBoxLayout, QLabel

from ..core.i18n import resolve_ui_language, t
from .bidi import ui_text
from .icons import icon_cancelled, icon_empty, icon_error, icon_info, icon_loading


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
        self._icon = QLabel(self)
        self._prefix = QLabel(self)
        self._prefix.setObjectName("geodoctorStatePrefix")
        self._message = QLabel(self)
        self._message.setWordWrap(True)
        self._message.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self._icon)
        layout.addWidget(self._prefix)
        layout.addWidget(self._message, 1)
        self.hide()

    def show_state(self, role: str, message: str, language: Optional[str] = None) -> None:
        lang = language or resolve_ui_language()
        labels = {
            self.ROLE_EMPTY: t("Empty", lang),
            self.ROLE_LOADING: t("Loading", lang),
            self.ROLE_ERROR: t("Error", lang),
            self.ROLE_CANCELLED: t("Cancelled", lang),
            self.ROLE_INFO: t("Info", lang),
        }
        icons = {
            self.ROLE_EMPTY: icon_empty(),
            self.ROLE_LOADING: icon_loading(),
            self.ROLE_ERROR: icon_error(),
            self.ROLE_CANCELLED: icon_cancelled(),
            self.ROLE_INFO: icon_info(),
        }
        icon = icons.get(role, icon_info())
        self._icon.setPixmap(icon.pixmap(16, 16))
        # Leading role label only (no [brackets]) — layout direction places it correctly.
        self._prefix.setText(ui_text(labels.get(role, t("Info", lang)), lang))
        self._message.setText(ui_text(message, lang))
        # Prefer Leading so RTL layout owns placement (Absolute fought the banner row).
        align = Qt.AlignLeading | Qt.AlignVCenter
        self._prefix.setAlignment(align)
        self._message.setAlignment(align)
        self.setLayoutDirection(Qt.RightToLeft if lang == "fa" else Qt.LeftToRight)
        self.setProperty("role", role)
        self.style().unpolish(self)
        self.style().polish(self)
        self.show()

    def clear(self) -> None:
        self._message.clear()
        self.hide()
