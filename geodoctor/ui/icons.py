# -*- coding: utf-8 -*-
"""Theme-aware icons for dock navigation (QGIS / Qt standard; no hardcoded colors)."""

from __future__ import annotations

from qgis.PyQt.QtGui import QIcon, QTransform
from qgis.PyQt.QtWidgets import QApplication, QStyle


def _style() -> QStyle:
    app = QApplication.instance()
    return app.style() if app is not None else QStyle()


def _theme(name: str, fallback: QStyle.StandardPixmap) -> QIcon:
    try:
        from qgis.core import QgsApplication

        icon = QgsApplication.getThemeIcon(name)
        if icon is not None and not icon.isNull():
            return icon
    except Exception:
        pass
    return _style().standardIcon(fallback)


def icon_back(language: str = "en") -> QIcon:
    """Back chevron that points toward the previous step.

    LTR (en): arrow left. RTL (fa): arrow right (mirrored back).
    """
    if language == "fa":
        # Prefer theme forward/right; fall back to mirrored back.
        forward = _style().standardIcon(QStyle.SP_ArrowForward)
        if not forward.isNull():
            return forward
        return _mirrored(_style().standardIcon(QStyle.SP_ArrowBack))
    return _style().standardIcon(QStyle.SP_ArrowBack)


def _mirrored(icon: QIcon) -> QIcon:
    if icon is None or icon.isNull():
        return QIcon()
    sizes = icon.availableSizes()
    size = sizes[0] if sizes else None
    if size is None:
        from qgis.PyQt.QtCore import QSize

        size = QSize(16, 16)
    pixmap = icon.pixmap(size)
    if pixmap.isNull():
        return icon
    mirrored = pixmap.transformed(QTransform().scale(-1, 1))
    out = QIcon()
    out.addPixmap(mirrored)
    return out


def icon_settings() -> QIcon:
    return _theme("/mActionOptions.svg", QStyle.SP_FileDialogContentsView)


def icon_account() -> QIcon:
    return _theme("/mIconUser.svg", QStyle.SP_DialogYesButton)


def icon_help() -> QIcon:
    return _theme("/mActionHelpContents.svg", QStyle.SP_DialogHelpButton)


def icon_apply() -> QIcon:
    return _style().standardIcon(QStyle.SP_DialogApplyButton)


def icon_empty() -> QIcon:
    return _style().standardIcon(QStyle.SP_FileDialogInfoView)


def icon_loading() -> QIcon:
    return _style().standardIcon(QStyle.SP_BrowserReload)


def icon_error() -> QIcon:
    return _style().standardIcon(QStyle.SP_MessageBoxCritical)


def icon_cancelled() -> QIcon:
    return _style().standardIcon(QStyle.SP_DialogCancelButton)


def icon_info() -> QIcon:
    return _style().standardIcon(QStyle.SP_MessageBoxInformation)


def icon_zoom() -> QIcon:
    return _theme("/mActionZoomToSelected.svg", QStyle.SP_FileDialogListView)
