# -*- coding: utf-8 -*-
"""Standard Qt icons for dock navigation (no external assets)."""

from __future__ import annotations

from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QApplication, QStyle


def _style() -> QStyle:
    app = QApplication.instance()
    return app.style() if app is not None else QStyle()


def icon_back() -> QIcon:
    return _style().standardIcon(QStyle.SP_ArrowBack)


def icon_settings() -> QIcon:
    # Desktop / config style glyph available on all Qt styles used by QGIS
    return _style().standardIcon(QStyle.SP_FileDialogDetailedView)


def icon_account() -> QIcon:
    return _style().standardIcon(QStyle.SP_DirHomeIcon)


def icon_help() -> QIcon:
    return _style().standardIcon(QStyle.SP_DialogHelpButton)


def icon_apply() -> QIcon:
    return _style().standardIcon(QStyle.SP_DialogApplyButton)
