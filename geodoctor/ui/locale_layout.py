# -*- coding: utf-8 -*-
"""Apply FA/EN layout direction and text alignment across the dock tree."""

from __future__ import annotations

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QAbstractButton,
    QAbstractSpinBox,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QListWidget,
    QPlainTextEdit,
    QTableWidget,
    QTextEdit,
    QWidget,
)

PROP_FORCE_LTR = "geodoctorForceLtr"
PROP_CENTER = "geodoctorCenter"
PROP_RICH_RTL = "geodoctorRichRtl"


def mark_ltr(*widgets) -> None:
    for widget in widgets:
        if widget is None:
            continue
        widget.setProperty(PROP_FORCE_LTR, True)
        widget.setLayoutDirection(Qt.LeftToRight)


def mark_centered(*widgets) -> None:
    for widget in widgets:
        if widget is None:
            continue
        widget.setProperty(PROP_CENTER, True)
        widget.setAlignment(Qt.AlignCenter)


def mark_rich_text_locale(*widgets) -> None:
    """Help/docs browsers manage their own HTML direction — skip setAlignment."""
    for widget in widgets:
        if widget is None:
            continue
        widget.setProperty(PROP_RICH_RTL, True)


def _is_force_ltr(widget: QWidget) -> bool:
    return bool(widget.property(PROP_FORCE_LTR))


def _is_centered(widget: QWidget) -> bool:
    return bool(widget.property(PROP_CENTER))


def _is_rich_locale(widget: QWidget) -> bool:
    return bool(widget.property(PROP_RICH_RTL))


def text_alignment_for(language: str) -> Qt.AlignmentFlag:
    """Follow layout direction. AlignAbsolute pinned glyphs to one physical side and reversed marks."""
    if language == "fa":
        return Qt.AlignLeading | Qt.AlignVCenter
    return Qt.AlignLeading | Qt.AlignVCenter


def apply_locale_layout(root: QWidget, language: str) -> None:
    """Recursively set direction and Persian right-alignment on ``root``.

    Important: never call ``QGroupBox.setAlignment`` with absolute flags — that
    makes the group title paint on top of the first content row (seen in Settings).
    """
    if root is None:
        return
    rtl = language == "fa"
    direction = Qt.RightToLeft if rtl else Qt.LeftToRight
    text_align = text_alignment_for(language)

    def walk(widget: QWidget) -> None:
        force_ltr = _is_force_ltr(widget)
        local_dir = Qt.LeftToRight if force_ltr else direction
        local_align = (
            (Qt.AlignLeft | Qt.AlignAbsolute | Qt.AlignVCenter) if force_ltr else text_align
        )
        widget.setLayoutDirection(local_dir)

        if isinstance(widget, QLabel):
            if _is_centered(widget):
                widget.setAlignment(Qt.AlignCenter)
            else:
                widget.setAlignment(local_align)

        elif isinstance(widget, QGroupBox):
            # Keep default title alignment; only set layout direction.
            layout = widget.layout()
            if layout is not None:
                # Leave room under the title so it never covers the first row.
                m = layout.contentsMargins()
                top = max(m.top(), 18)
                layout.setContentsMargins(m.left() or 10, top, m.right() or 10, m.bottom() or 10)
                layout.setSpacing(max(layout.spacing(), 8))

        elif isinstance(widget, QCheckBox):
            pass

        elif isinstance(widget, QAbstractButton):
            pass

        elif isinstance(widget, QComboBox):
            view = widget.view()
            if view is not None:
                view.setLayoutDirection(local_dir)

        elif isinstance(widget, (QLineEdit, QAbstractSpinBox)):
            if hasattr(widget, "setAlignment"):
                widget.setAlignment(local_align)

        elif isinstance(widget, (QPlainTextEdit, QTextEdit)):
            # Rich-help browsers set dir/align via HTML + QTextOption; don't override.
            if _is_rich_locale(widget):
                pass
            else:
                try:
                    widget.setAlignment(local_align)
                except Exception:
                    pass

        elif isinstance(widget, QListWidget):
            for index in range(widget.count()):
                item = widget.item(index)
                if item is not None:
                    item.setTextAlignment(int(local_align))

        elif isinstance(widget, QTableWidget):
            header = widget.horizontalHeader()
            if header is not None:
                header.setLayoutDirection(local_dir)
                # Column titles are centered in both languages; cell text stays leading.
                header.setDefaultAlignment(Qt.AlignCenter)
                header.setMinimumSectionSize(72)
            vheader = widget.verticalHeader()
            if vheader is not None:
                vheader.setLayoutDirection(local_dir)
            for row in range(widget.rowCount()):
                for col in range(widget.columnCount()):
                    item = widget.item(row, col)
                    if item is not None:
                        if item.flags() & Qt.ItemIsUserCheckable and not item.text():
                            item.setTextAlignment(int(Qt.AlignCenter))
                        else:
                            item.setTextAlignment(int(local_align))

        layout = widget.layout()
        if isinstance(layout, QFormLayout) and not force_ltr:
            # Leading alignment follows layout direction (no AlignAbsolute on form).
            layout.setLabelAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
            layout.setFormAlignment(Qt.AlignLeading | Qt.AlignTop)
            layout.setHorizontalSpacing(max(layout.horizontalSpacing(), 12))
            layout.setVerticalSpacing(max(layout.verticalSpacing(), 10))

        for child in widget.children():
            if isinstance(child, QWidget):
                walk(child)

    walk(root)


def wrap_rich_text(html: str, language: str) -> str:
    """Wrap HTML so Qt rich-text (QLabel / QTextBrowser) respects FA RTL.

    Qt often keeps ``<ul>/<ol>`` LTR unless *every* block carries ``dir``/``align``.
    """
    body = (html or "").strip()
    if not body:
        return body
    if language == "fa":
        # Stamp plain block tags so list markers and paragraphs stay on the right.
        for tag in ("h3", "h4", "p", "ul", "ol", "li"):
            body = body.replace(f"<{tag}>", f'<{tag} dir="rtl" align="right">')
        return (
            '<html><body dir="rtl" style="direction:rtl; text-align:right;">'
            f'<div dir="rtl" align="right" style="direction:rtl; text-align:right; width:100%;">'
            f"{body}"
            "</div></body></html>"
        )
    return (
        '<html><body dir="ltr" style="direction:ltr; text-align:left;">'
        f'<div dir="ltr" align="left" style="direction:ltr; text-align:left; width:100%;">'
        f"{body}"
        "</div></body></html>"
    )
