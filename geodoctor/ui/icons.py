# -*- coding: utf-8 -*-
"""Theme-aware icons for dock navigation (QGIS / Qt standard; no hardcoded colors)."""

from __future__ import annotations

from qgis.PyQt.QtCore import QPointF, QRectF, Qt
from qgis.PyQt.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QTransform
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


def _paint_icon(size: int, painter_fn) -> QIcon:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter_fn(painter, size)
    painter.end()
    icon = QIcon()
    icon.addPixmap(pixmap)
    return icon


def icon_flag_ir(size: int = 20) -> QIcon:
    """Compact Iran flag for the language switch."""

    def _draw(p: QPainter, s: int) -> None:
        w, h = s, int(s * 0.66)
        y0 = (s - h) // 2
        band = h / 3.0
        p.fillRect(0, y0, w, int(band + 0.5), QColor("#239f40"))
        p.fillRect(0, y0 + int(band), w, int(band + 0.5), QColor("#ffffff"))
        p.fillRect(0, y0 + int(band * 2), w, h - int(band * 2), QColor("#da0000"))
        p.setPen(QPen(QColor("#da0000"), max(1.0, s / 18.0)))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(w / 2.0, y0 + h / 2.0), s * 0.12, s * 0.12)

    return _paint_icon(size, _draw)


def icon_flag_gb(size: int = 20) -> QIcon:
    """Compact UK flag for the language switch."""

    def _draw(p: QPainter, s: int) -> None:
        w, h = s, int(s * 0.66)
        y0 = (s - h) // 2
        p.fillRect(0, y0, w, h, QColor("#012169"))
        pen = QPen(QColor("#ffffff"), max(2.0, s / 7.0))
        p.setPen(pen)
        p.drawLine(0, y0, w, y0 + h)
        p.drawLine(0, y0 + h, w, y0)
        pen = QPen(QColor("#c8102e"), max(1.0, s / 12.0))
        p.setPen(pen)
        p.drawLine(0, y0, w, y0 + h)
        p.drawLine(0, y0 + h, w, y0)
        p.fillRect(int(w * 0.38), y0, max(2, int(w * 0.24)), h, QColor("#ffffff"))
        p.fillRect(0, y0 + int(h * 0.34), w, max(2, int(h * 0.32)), QColor("#ffffff"))
        p.fillRect(int(w * 0.42), y0, max(2, int(w * 0.16)), h, QColor("#c8102e"))
        p.fillRect(0, y0 + int(h * 0.40), w, max(2, int(h * 0.20)), QColor("#c8102e"))

    return _paint_icon(size, _draw)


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


def icon_account(size: int = 20) -> QIcon:
    """Person-in-circle account icon for the dock header."""

    def _draw(p: QPainter, s: int) -> None:
        ink = QColor("#147a6f")
        p.setPen(QPen(ink, max(1.4, s / 12.0)))
        p.setBrush(Qt.NoBrush)
        margin = s * 0.08
        p.drawEllipse(QRectF(margin, margin, s - 2 * margin, s - 2 * margin))
        head_r = s * 0.14
        p.drawEllipse(QPointF(s / 2.0, s * 0.38), head_r, head_r)
        p.drawArc(
            QRectF(s * 0.28, s * 0.48, s * 0.44, s * 0.40),
            20 * 16,
            140 * 16,
        )

    return _paint_icon(size, _draw)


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


def _ink() -> QColor:
    return QColor("#147a6f")


def _muted() -> QColor:
    return QColor("#6b7280")


def icon_step_badge(
    label: str,
    *,
    state: str = "idle",
    size: int = 26,
) -> QIcon:
    """Circular step badge above the step name.

    ``label`` is the localized digit (or check mark). ``state`` is one of
    idle / current / done / blocked / stale.
    """

    def _draw(p: QPainter, s: int) -> None:
        if state == "done":
            ink = _ink()
            fill = QColor(ink.red(), ink.green(), ink.blue(), 220)
            ring = ink
        elif state == "current":
            ink = _ink()
            fill = QColor(ink.red(), ink.green(), ink.blue(), 48)
            ring = ink
        elif state == "stale":
            ink = QColor("#b45309")
            fill = QColor(180, 83, 9, 28)
            ring = ink
        elif state == "blocked":
            ink = QColor("#9ca3af")
            fill = QColor(156, 163, 175, 20)
            ring = ink
        else:
            ink = _muted()
            fill = QColor(ink.red(), ink.green(), ink.blue(), 16)
            ring = ink

        pen = QPen(ring, max(1.6, s / 12.0))
        p.setPen(pen)
        p.setBrush(fill)
        margin = s * 0.08
        p.drawEllipse(QRectF(margin, margin, s - 2 * margin, s - 2 * margin))
        p.setPen(QColor("#ffffff") if state == "done" else ink)
        font = p.font()
        font.setBold(True)
        font.setPixelSize(max(10, int(s * (0.42 if state == "done" else 0.46))))
        p.setFont(font)
        text = "✓" if state == "done" else str(label)
        p.drawText(QRectF(0, 0, s, s), Qt.AlignCenter, text)

    return _paint_icon(size, _draw)


def icon_step_data(size: int = 18) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.2, s / 12.0)))
        p.setBrush(Qt.NoBrush)
        # stacked layer sheets
        for i, y in enumerate((0.22, 0.38, 0.54)):
            p.drawRoundedRect(QRectF(s * 0.18, s * y, s * 0.64, s * 0.22), 2, 2)

    return _paint_icon(size, _draw)


def icon_step_rules(size: int = 18) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.2, s / 12.0)))
        for i, y in enumerate((0.28, 0.50, 0.72)):
            p.drawRect(QRectF(s * 0.18, s * (y - 0.06), s * 0.16, s * 0.16))
            p.drawLine(
                QPointF(s * 0.42, s * y),
                QPointF(s * 0.82, s * y),
            )

    return _paint_icon(size, _draw)


def icon_step_check(size: int = 18) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.4, s / 11.0)))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(s * 0.42, s * 0.42), s * 0.28, s * 0.28)
        p.drawLine(QPointF(s * 0.62, s * 0.62), QPointF(s * 0.84, s * 0.84))

    return _paint_icon(size, _draw)


def icon_step_fix(size: int = 18) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        pen = QPen(ink, max(1.4, s / 11.0))
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.drawLine(QPointF(s * 0.28, s * 0.72), QPointF(s * 0.72, s * 0.28))
        p.drawEllipse(QPointF(s * 0.72, s * 0.28), s * 0.12, s * 0.12)
        p.drawLine(QPointF(s * 0.22, s * 0.55), QPointF(s * 0.38, s * 0.70))

    return _paint_icon(size, _draw)


def icon_step_report(size: int = 18) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.2, s / 12.0)))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(s * 0.22, s * 0.16, s * 0.56, s * 0.70), 2, 2)
        for y in (0.36, 0.50, 0.64):
            p.drawLine(QPointF(s * 0.34, s * y), QPointF(s * 0.68, s * y))

    return _paint_icon(size, _draw)


def icon_section_language(size: int = 16) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.2, s / 12.0)))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(s / 2, s / 2), s * 0.36, s * 0.36)
        p.drawLine(QPointF(s * 0.18, s / 2), QPointF(s * 0.82, s / 2))
        p.drawEllipse(QPointF(s / 2, s / 2), s * 0.16, s * 0.36)

    return _paint_icon(size, _draw)


def icon_section_ai(size: int = 16) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.2, s / 12.0)))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(s / 2, s / 2), s * 0.32, s * 0.32)
        p.drawEllipse(QPointF(s / 2, s / 2), s * 0.12, s * 0.12)
        for ang in (20, 140, 260):
            p.save()
            p.translate(s / 2, s / 2)
            p.rotate(ang)
            p.drawLine(QPointF(0, -s * 0.38), QPointF(0, -s * 0.48))
            p.restore()

    return _paint_icon(size, _draw)


def icon_section_privacy(size: int = 16) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.2, s / 12.0)))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(s * 0.30, s * 0.42, s * 0.40, s * 0.36), 2, 2)
        p.drawArc(QRectF(s * 0.34, s * 0.22, s * 0.32, s * 0.32), 0, 180 * 16)

    return _paint_icon(size, _draw)


def icon_section_about(size: int = 16) -> QIcon:
    return icon_info()


def icon_key(size: int = 16) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.2, s / 12.0)))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(s * 0.34, s * 0.40), s * 0.18, s * 0.18)
        p.drawLine(QPointF(s * 0.50, s * 0.48), QPointF(s * 0.82, s * 0.48))
        p.drawLine(QPointF(s * 0.72, s * 0.48), QPointF(s * 0.72, s * 0.62))

    return _paint_icon(size, _draw)


def icon_save() -> QIcon:
    return _theme("/mActionFileSave.svg", QStyle.SP_DialogSaveButton)


def icon_refresh() -> QIcon:
    return _theme("/mActionRefresh.svg", QStyle.SP_BrowserReload)


def icon_copy() -> QIcon:
    return _theme("/mActionEditCopy.svg", QStyle.SP_FileDialogDetailedView)


def icon_cancel() -> QIcon:
    return _style().standardIcon(QStyle.SP_DialogCancelButton)


def icon_plug(size: int = 16) -> QIcon:
    """Connection test."""

    def _draw(p: QPainter, s: int) -> None:
        pen = QPen(_ink(), max(1.3, s / 11.0))
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(s * 0.30, s * 0.30, s * 0.40, s * 0.30), 2, 2)
        p.drawLine(QPointF(s * 0.40, s * 0.30), QPointF(s * 0.40, s * 0.14))
        p.drawLine(QPointF(s * 0.60, s * 0.30), QPointF(s * 0.60, s * 0.14))
        p.drawLine(QPointF(s * 0.50, s * 0.60), QPointF(s * 0.50, s * 0.86))

    return _paint_icon(size, _draw)


def icon_sign_in(size: int = 16) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        pen = QPen(_ink(), max(1.3, s / 11.0))
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.drawLine(QPointF(s * 0.58, s * 0.18), QPointF(s * 0.82, s * 0.18))
        p.drawLine(QPointF(s * 0.82, s * 0.18), QPointF(s * 0.82, s * 0.82))
        p.drawLine(QPointF(s * 0.82, s * 0.82), QPointF(s * 0.58, s * 0.82))
        p.drawLine(QPointF(s * 0.16, s * 0.50), QPointF(s * 0.62, s * 0.50))
        p.drawLine(QPointF(s * 0.48, s * 0.36), QPointF(s * 0.62, s * 0.50))
        p.drawLine(QPointF(s * 0.48, s * 0.64), QPointF(s * 0.62, s * 0.50))

    return _paint_icon(size, _draw)


def icon_sign_out(size: int = 16) -> QIcon:
    def _draw(p: QPainter, s: int) -> None:
        pen = QPen(_muted(), max(1.3, s / 11.0))
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.drawLine(QPointF(s * 0.42, s * 0.18), QPointF(s * 0.18, s * 0.18))
        p.drawLine(QPointF(s * 0.18, s * 0.18), QPointF(s * 0.18, s * 0.82))
        p.drawLine(QPointF(s * 0.18, s * 0.82), QPointF(s * 0.42, s * 0.82))
        p.drawLine(QPointF(s * 0.38, s * 0.50), QPointF(s * 0.84, s * 0.50))
        p.drawLine(QPointF(s * 0.70, s * 0.36), QPointF(s * 0.84, s * 0.50))
        p.drawLine(QPointF(s * 0.70, s * 0.64), QPointF(s * 0.84, s * 0.50))

    return _paint_icon(size, _draw)


def icon_credits(size: int = 16) -> QIcon:
    """Coin for credits / buy."""

    def _draw(p: QPainter, s: int) -> None:
        ink = _ink()
        p.setPen(QPen(ink, max(1.3, s / 11.0)))
        p.setBrush(QColor(ink.red(), ink.green(), ink.blue(), 30))
        p.drawEllipse(QPointF(s / 2, s / 2), s * 0.34, s * 0.34)
        p.drawLine(QPointF(s * 0.50, s * 0.30), QPointF(s * 0.50, s * 0.70))
        p.drawLine(QPointF(s * 0.38, s * 0.42), QPointF(s * 0.62, s * 0.42))
        p.drawLine(QPointF(s * 0.38, s * 0.58), QPointF(s * 0.62, s * 0.58))

    return _paint_icon(size, _draw)


def icon_browser(size: int = 16) -> QIcon:
    return icon_section_language(size)


STEP_ICONS = (
    icon_step_data,
    icon_step_rules,
    icon_step_check,
    icon_step_fix,
    icon_step_report,
)
