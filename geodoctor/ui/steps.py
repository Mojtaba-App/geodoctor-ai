# -*- coding: utf-8 -*-
"""Step pages for the main dock (bilingual via catalog-aware retranslate)."""

from __future__ import annotations

from typing import Optional

from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTableWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ..ai.key_policy import KEY_STATE_SESSION, KEY_STATE_STORED
from ..core.api_config import developer_ui_allowed, is_developer_mode
from ..core.i18n import resolve_ui_language, t
from .bidi import ui_text
from .icons import (
    icon_account,
    icon_apply,
    icon_browser,
    icon_cancel,
    icon_copy,
    icon_credits,
    icon_key,
    icon_plug,
    icon_refresh,
    icon_save,
    icon_sign_in,
    icon_sign_out,
    icon_section_about,
    icon_section_ai,
    icon_section_language,
    icon_section_privacy,
    icon_step_check,
    icon_step_data,
    icon_step_fix,
    icon_step_report,
    icon_step_rules,
    icon_zoom,
)
from .locale_layout import mark_centered, mark_ltr, mark_rich_text_locale, wrap_rich_text
from .state_banner import StateBanner
from .widgets import ButtonRow, StepChrome, StepFooter, configure_data_table, muted_text_color
from ..core.persian import localize_ui_number


def _ltr(widget) -> None:
    mark_ltr(widget)


def _tr(source: str, language: str, *, button: bool = False) -> str:
    """Translate then polish for labels or buttons."""
    return ui_text(t(source, language), language, for_button=button)


def _btn(source: str, language: str) -> str:
    return _tr(source, language, button=True)


def _step_title(number: int, name_key: str, language: str) -> str:
    return f"{localize_ui_number(number, language)} · {_tr(name_key, language)}"


class _SectionHeading(QWidget):
    """Icon + bold title row (avoids QGroupBox title-over-content bugs)."""

    def __init__(self, parent: QWidget = None, icon=None):
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 2, 0, 1)
        row.setSpacing(6)
        self._icon = QLabel(self)
        self._icon.setFixedSize(16, 16)
        self._icon.setScaledContents(True)
        if icon is not None and not icon.isNull():
            self._icon.setPixmap(icon.pixmap(16, 16))
        self._text = QLabel(self)
        self._text.setObjectName("geodoctorSectionHeading")
        self._text.setWordWrap(True)
        self._text.setStyleSheet("font-weight: 600;")
        row.addWidget(self._icon, 0, Qt.AlignTop)
        row.addWidget(self._text, 1)

    def setText(self, text: str) -> None:  # noqa: N802 — Qt-style API
        self._text.setText(text)


def _section_heading(parent: QWidget, icon=None) -> _SectionHeading:
    return _SectionHeading(parent, icon=icon)


def _section_frame(parent: QWidget) -> QFrame:
    frame = QFrame(parent)
    frame.setFrameShape(QFrame.StyledPanel)
    frame.setObjectName("geodoctorSectionFrame")
    return frame


STATE_UNAVAILABLE = "unavailable"
STATE_SIGNED_OUT = "signed_out"
STATE_WAITING = "waiting"
STATE_SIGNED_IN = "signed_in"

_ACCOUNT_CARD_STYLE = (
    "QFrame#geodoctorAccountCard { background: palette(base); "
    "border: 1px solid rgba(120, 120, 120, 0.35); border-radius: 8px; }"
)

_PRIMARY_BUTTON_STYLE = (
    "QPushButton { background: #147a6f; color: #ffffff; border: none; border-radius: 5px; "
    "padding: 6px 12px; font-weight: 600; }"
    "QPushButton:hover { background: #116a60; }"
    "QPushButton:pressed { background: #0d5850; }"
    "QPushButton:disabled { background: rgba(20, 122, 111, 0.35); color: rgba(255, 255, 255, 0.85); }"
)


def _account_card(parent: QWidget) -> QFrame:
    frame = QFrame(parent)
    frame.setObjectName("geodoctorAccountCard")
    frame.setStyleSheet(_ACCOUNT_CARD_STYLE)
    return frame


def _style_primary(button: QPushButton) -> None:
    button.setStyleSheet(_PRIMARY_BUTTON_STYLE)
    button.setMinimumHeight(30)
    button.setCursor(Qt.PointingHandCursor)


# Soft, slim scrollbar that stays readable on light and dark QGIS themes.
_SCROLL_STYLE = """
QScrollArea#geodoctorScroll {
    background: transparent;
    border: none;
}
QScrollArea#geodoctorScroll > QWidget > QWidget {
    background: transparent;
}
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 2px 1px 2px 0;
    border: none;
}
QScrollBar::handle:vertical {
    background: rgba(120, 120, 120, 0.45);
    min-height: 28px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(100, 100, 100, 0.7);
}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
    border: none;
    background: none;
}
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: transparent;
}
"""


def _make_scroll_area(parent: QWidget) -> QScrollArea:
    """Soft vertical scroller for dock pages (footer/chrome stay outside)."""
    scroll = QScrollArea(parent)
    scroll.setObjectName("geodoctorScroll")
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
    scroll.setAlignment(Qt.AlignTop | Qt.AlignLeft)
    scroll.setStyleSheet(_SCROLL_STYLE)
    return scroll


def _prepare_scroll_body(body: QWidget, layout: QVBoxLayout) -> None:
    """Size content by its natural height so the outer QScrollArea can scroll."""
    body.setObjectName("geodoctorStepBody")
    # Minimum (not Expanding): height follows contents → scrollbar when clipped.
    body.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
    layout.setAlignment(Qt.AlignTop)


def reveal_in_page(page: QWidget, widget: QWidget) -> None:
    """Scroll the step so the next control is visible after a selection."""
    scroll = getattr(page, "scroll", None)
    if scroll is None or widget is None:
        return

    def _go() -> None:
        try:
            if widget.isVisible():
                scroll.ensureWidgetVisible(widget, 20, 36)
        except RuntimeError:
            pass

    QTimer.singleShot(0, _go)


def _begin_step_shell(page: QWidget):
    """Sticky chrome + scrollable body + sticky banner/footer."""
    outer = QVBoxLayout(page)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(4)
    chrome = StepChrome(page)
    chrome.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
    outer.addWidget(chrome)
    scroll = _make_scroll_area(page)
    body = QWidget(scroll)
    body_l = QVBoxLayout(body)
    body_l.setContentsMargins(2, 2, 8, 12)
    body_l.setSpacing(6)
    _prepare_scroll_body(body, body_l)
    scroll.setWidget(body)
    page.scroll = scroll
    outer.addWidget(scroll, 1)
    banner = StateBanner(page)
    banner.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
    outer.addWidget(banner)
    footer = StepFooter(page)
    footer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
    outer.addWidget(footer)
    return chrome, body_l, banner, footer


class DataStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        self.chrome, root, self.banner, self.footer = _begin_step_shell(self)

        self.search = QLineEdit(self)
        root.addWidget(self.search)
        self.select_all_btn = QPushButton(self)
        self.select_none_btn = QPushButton(self)
        self.layer_tools = ButtonRow(self, columns=2)
        self.layer_tools.set_buttons([self.select_all_btn, self.select_none_btn], 2)
        root.addWidget(self.layer_tools)

        self.layer_list = QListWidget(self)
        self.layer_list.setSelectionMode(QListWidget.MultiSelection)
        self.layer_list.setMinimumHeight(110)
        root.addWidget(self.layer_list, 1)
        self.empty_layers = QLabel(self)
        self.empty_layers.setWordWrap(True)
        mark_centered(self.empty_layers)
        root.addWidget(self.empty_layers)

        self.pack_label = QLabel()
        self.pack_label.setWordWrap(True)
        root.addWidget(self.pack_label)
        self.domain_pack = QComboBox(self)
        root.addWidget(self.domain_pack)
        self.apply_preset_btn = QPushButton(self)
        root.addWidget(self.apply_preset_btn)

        self.profile_heading = QLabel()
        self.profile_heading.setWordWrap(True)
        root.addWidget(self.profile_heading)
        split = QSplitter(Qt.Vertical, self)
        self.profile_table = QTableWidget(0, 4, self)
        configure_data_table(self.profile_table)
        self.profile_table.setMinimumHeight(96)
        self.fields_table = QTableWidget(0, 5, self)
        configure_data_table(self.fields_table)
        self.fields_table.setMinimumHeight(96)
        split.addWidget(self.profile_table)
        split.addWidget(self.fields_table)
        split.setStretchFactor(0, 1)
        split.setStretchFactor(1, 1)
        split.setMinimumHeight(180)
        root.addWidget(split, 2)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.set_icon(icon_step_data())
        self.chrome.title.setText(_step_title(1, "Data", self._lang))
        self.chrome.hint.setText(tr("Choose vector layers, then profile them before checks."))
        self.chrome.set_tip(tr("Tip · Data: select vector layers, then Profile & continue."))
        self.search.setPlaceholderText(tr("Search layers…"))
        self.search.setToolTip(tr("Tip · Data: select vector layers, then Profile & continue."))
        self.select_all_btn.setText(btn("Select all"))
        self.select_none_btn.setText(btn("Select none"))
        self.empty_layers.setText(tr("This project has no vector layers yet."))
        self.pack_label.setText(tr("Work domain template:"))
        current = self.domain_pack.currentData()
        self.domain_pack.blockSignals(True)
        self.domain_pack.clear()
        for label, data in (
            ("Custom", "custom"),
            ("Urban parcels", "parcels"),
            ("Land use", "land_use"),
            ("Roads", "roads"),
            ("Water network", "water"),
            ("Survey deliverable", "survey"),
        ):
            self.domain_pack.addItem(tr(label), data)
        if current:
            idx = self.domain_pack.findData(current)
            if idx >= 0:
                self.domain_pack.setCurrentIndex(idx)
        self.domain_pack.blockSignals(False)
        self.apply_preset_btn.setText(btn("Apply template rules"))
        self.apply_preset_btn.setToolTip(tr("Load inactive template rules for the selected layers."))
        self.profile_heading.setText(tr("Profile of selected layers"))
        self.profile_table.setHorizontalHeaderLabels(
            [tr("Layer"), tr("Geometry"), tr("CRS"), tr("Features")]
        )
        self.fields_table.setHorizontalHeaderLabels(
            [tr("Layer"), tr("Field"), tr("Type"), tr("Nulls"), tr("Distinct")]
        )
        self.banner.show_state(
            StateBanner.ROLE_EMPTY,
            tr("No profile yet. Select layers, then continue."),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Profile & continue"))


class RulesStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        self.chrome, root, self.banner, self.footer = _begin_step_shell(self)

        # Vertical stack with plain headings (no QGroupBox titles — they collide in RTL).
        self.manual_heading_label = _section_heading(self, icon=icon_step_rules())
        root.addWidget(self.manual_heading_label)
        self.manual_box = _section_frame(self)
        manual_l = QVBoxLayout(self.manual_box)
        manual_l.setContentsMargins(10, 10, 10, 10)
        manual_l.setSpacing(6)
        self.add_rule_btn = QPushButton(self)
        self.edit_rule_btn = QPushButton(self)
        self.dup_rule_btn = QPushButton(self)
        self.del_rule_btn = QPushButton(self)
        self.import_btn = QPushButton(self)
        self.export_btn = QPushButton(self)
        self.manual_actions = ButtonRow(self, columns=2)
        self.manual_actions.set_buttons(
            [
                self.add_rule_btn,
                self.edit_rule_btn,
                self.dup_rule_btn,
                self.del_rule_btn,
                self.import_btn,
                self.export_btn,
            ],
            2,
        )
        manual_l.addWidget(self.manual_actions)
        root.addWidget(self.manual_box)

        self.ai_heading_label = _section_heading(self, icon=icon_section_ai())
        root.addWidget(self.ai_heading_label)
        self.ai_box = _section_frame(self)
        ai_l = QVBoxLayout(self.ai_box)
        ai_l.setContentsMargins(10, 10, 10, 10)
        ai_l.setSpacing(8)
        self.spec_edit = QPlainTextEdit(self)
        self.spec_edit.setMinimumHeight(96)
        ai_l.addWidget(self.spec_edit, 1)
        self.show_payload_btn = QPushButton(self)
        self.extract_btn = QPushButton(self)
        self.approve_selected_btn = QPushButton(self)
        self.ai_actions = ButtonRow(self, columns=1)
        self.ai_actions.set_buttons(
            [self.show_payload_btn, self.extract_btn, self.approve_selected_btn], 1
        )
        ai_l.addWidget(self.ai_actions)
        root.addWidget(self.ai_box, 1)

        self.rules_table = QTableWidget(0, 7, self)
        configure_data_table(self.rules_table)
        self.rules_table.setMinimumHeight(130)
        root.addWidget(self.rules_table, 2)

        self.manual_heading = QLabel()
        self.manual_heading.setWordWrap(True)
        root.addWidget(self.manual_heading)
        self.manual_list = QPlainTextEdit(self)
        self.manual_list.setReadOnly(True)
        self.manual_list.setMinimumHeight(64)
        self.manual_list.setMaximumHeight(100)
        root.addWidget(self.manual_list)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.set_icon(icon_step_rules())
        self.chrome.title.setText(_step_title(2, "Rules", self._lang))
        self.chrome.hint.setText(
            tr("Add offline rules yourself, or optionally extract from a specification with your AI.")
        )
        self.chrome.set_tip(tr("Tip · Rules: enable at least one active rule (manual or AI)."))
        self.manual_heading_label.setText(tr("Manual rules (offline)"))
        self.ai_heading_label.setText(tr("Extract from specification"))
        self.add_rule_btn.setText(btn("Add rule"))
        self.edit_rule_btn.setText(btn("Edit"))
        self.dup_rule_btn.setText(btn("Duplicate"))
        self.del_rule_btn.setText(btn("Delete"))
        self.import_btn.setText(btn("Import…"))
        self.export_btn.setText(btn("Export…"))
        self.spec_edit.setPlaceholderText(
            tr("Paste structured specification text here (CRS, fields, topology, …).")
        )
        self.show_payload_btn.setText(btn("Show what would be sent"))
        self.extract_btn.setText(btn("Extract rules with AI…"))
        self.approve_selected_btn.setText(btn("Activate selected rules"))
        self.rules_table.setHorizontalHeaderLabels(
            [
                tr("Active"),
                tr("Type"),
                tr("Target"),
                tr("Parameters"),
                tr("Severity"),
                tr("Rule origin"),
                tr("Source clause"),
            ]
        )
        self.manual_heading.setText(tr("Manual checks (from AI / unmatched clauses)"))
        self.banner.show_state(
            StateBanner.ROLE_INFO,
            tr(
                "Manual rules work offline. AI suggestions stay off until you activate them. "
                "Set your own AI endpoint in Settings — nothing is sent without consent."
            ),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Continue to Check"))
        self.footer.primary_btn.setToolTip(
            tr("Requires at least one active rule and a completed Data profile.")
        )


class CheckStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        self.chrome, root, self.banner, self.footer = _begin_step_shell(self)

        filter_row = QHBoxLayout()
        self.filter_edit = QLineEdit(self)
        self.severity_filter = QComboBox(self)
        filter_row.addWidget(self.filter_edit, 1)
        filter_row.addWidget(self.severity_filter)
        root.addLayout(filter_row)

        self.summary = QLabel()
        self.summary.setWordWrap(True)
        root.addWidget(self.summary)

        split = QSplitter(Qt.Vertical, self)
        self.findings_table = QTableWidget(0, 6, self)
        configure_data_table(self.findings_table)
        self.findings_table.setMinimumHeight(120)
        split.addWidget(self.findings_table)
        detail_wrap = QWidget(self)
        detail_l = QVBoxLayout(detail_wrap)
        detail_l.setContentsMargins(0, 0, 0, 0)
        zoom_row = QHBoxLayout()
        self.zoom_btn = QPushButton(self)
        self.zoom_btn.setIcon(icon_zoom())
        zoom_row.addWidget(self.zoom_btn)
        zoom_row.addStretch(1)
        detail_l.addLayout(zoom_row)
        self.detail = QPlainTextEdit(self)
        self.detail.setReadOnly(True)
        _ltr(self.detail)
        self.detail.setMinimumHeight(80)
        detail_l.addWidget(self.detail)
        split.addWidget(detail_wrap)
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 2)
        split.setMinimumHeight(220)
        root.addWidget(split, 1)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.set_icon(icon_step_check())
        self.chrome.title.setText(_step_title(3, "Check", self._lang))
        self.chrome.hint.setText(tr("Run local checks on your machine, then review each finding."))
        self.chrome.set_tip(tr("Tip · Check: run local checks, then review findings."))
        self.filter_edit.setPlaceholderText(tr("Filter by rule, layer, or evidence…"))
        current = self.severity_filter.currentData()
        self.severity_filter.blockSignals(True)
        self.severity_filter.clear()
        self.severity_filter.addItem(tr("All severities"), "")
        for value in ("error", "warning", "info"):
            self.severity_filter.addItem(tr(value), value)
        if current is not None:
            idx = self.severity_filter.findData(current)
            if idx >= 0:
                self.severity_filter.setCurrentIndex(idx)
        self.severity_filter.blockSignals(False)
        self.findings_table.setHorizontalHeaderLabels(
            [
                tr("Severity"),
                tr("Rule"),
                tr("Layer"),
                tr("Feature"),
                tr("Evidence"),
                tr("Review status"),
            ]
        )
        self.zoom_btn.setText(btn("Zoom to feature"))
        self.summary.setText(tr("Summary: pass — | fail — | manual — | not checked —"))
        self.banner.show_state(
            StateBanner.ROLE_EMPTY,
            tr("No findings yet. Run checks, then click a row to see details."),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Run checks"))


class FixStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        self._output_custom = False
        self.chrome, root, self.banner, self.footer = _begin_step_shell(self)

        self.preview_persian_btn = QPushButton(self)
        self.preview_geom_btn = QPushButton(self)
        self.select_all_btn = QPushButton(self)
        self.select_none_btn = QPushButton(self)
        self.fix_actions = ButtonRow(self, columns=2)
        self.fix_actions.set_buttons(
            [
                self.preview_persian_btn,
                self.preview_geom_btn,
                self.select_all_btn,
                self.select_none_btn,
            ],
            2,
        )
        root.addWidget(self.fix_actions)

        self.counts = QLabel()
        self.counts.setWordWrap(True)
        root.addWidget(self.counts)
        self.preview_heading = QLabel()
        self.preview_heading.setWordWrap(True)
        root.addWidget(self.preview_heading)
        self.preview_table = QTableWidget(0, 6, self)
        configure_data_table(self.preview_table)
        self.preview_table.setMinimumHeight(110)
        root.addWidget(self.preview_table, 1)

        out_row = QHBoxLayout()
        out_row.setSpacing(8)
        self.output_path = QLabel()
        self.output_path.setWordWrap(True)
        self.browse_btn = QPushButton(self)
        self.browse_btn.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        out_row.addWidget(self.output_path, 1)
        out_row.addWidget(self.browse_btn, 0)
        root.addLayout(out_row)
        self.confirm = QCheckBox(self)
        root.addWidget(self.confirm)

        self.changelog_heading = QLabel()
        self.changelog_heading.setWordWrap(True)
        root.addWidget(self.changelog_heading)
        self.changelog = QTableWidget(0, 6, self)
        configure_data_table(self.changelog)
        self.changelog.setMinimumHeight(96)
        root.addWidget(self.changelog, 1)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.set_icon(icon_step_fix())
        self.chrome.title.setText(_step_title(4, "Fix", self._lang))
        self.chrome.hint.setText(
            tr("Fixes are written only to a new GeoPackage — your source layers stay untouched.")
        )
        self.chrome.set_tip(tr("Tip · Fix: preview changes; write only to a new GeoPackage copy."))
        self.preview_persian_btn.setText(btn("Preview Persian cleanup"))
        self.preview_geom_btn.setText(btn("Preview invalid geometry repair"))
        self.select_all_btn.setText(btn("Select all"))
        self.select_none_btn.setText(btn("Select none"))
        self.counts.setText(tr("Selected: 0 / 0"))
        self.preview_heading.setText(tr("Preview (before → after)"))
        self.preview_table.setHorizontalHeaderLabels(
            [tr("Use"), tr("Layer"), tr("Feature"), tr("Field"), tr("Old"), tr("New")]
        )
        if not getattr(self, "_output_custom", False):
            self.output_path.setText(tr("Output: (choose GeoPackage path)"))
        self.browse_btn.setText(btn("Browse…"))
        self.confirm.setText(tr("I confirm apply to a COPY only"))
        self.changelog_heading.setText(tr("Change log"))
        self.changelog.setHorizontalHeaderLabels(
            [tr("Feature"), tr("Field"), tr("Old"), tr("New"), tr("Rule"), tr("Timestamp")]
        )
        self.banner.show_state(
            StateBanner.ROLE_INFO,
            tr("Preview changes, confirm copy-only, then save a new GeoPackage."),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Apply fixes / continue"))
        self.footer.primary_btn.setToolTip(
            tr("Apply selected fixes, or continue to Report with none selected.")
        )
        self.footer.set_primary_enabled(
            False,
            tr("Select rows, choose an output path, and confirm copy-only first."),
        )


class ReportStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        self.chrome, root, self.banner, self.footer = _begin_step_shell(self)
        self.meta = QLabel()
        self.meta.setWordWrap(True)
        self.meta.setTextInteractionFlags(Qt.TextSelectableByMouse)
        root.addWidget(self.meta)

        self.refresh_btn = QPushButton(self)
        self.html_btn = QPushButton(self)
        self.csv_btn = QPushButton(self)
        self.official_btn = QPushButton(self)
        self.official_btn.setEnabled(False)
        self.open_export_btn = QPushButton(self)
        self.open_export_btn.setEnabled(False)
        self.report_actions = ButtonRow(self, columns=2)
        self.report_actions.set_buttons(
            [
                self.refresh_btn,
                self.html_btn,
                self.csv_btn,
                self.official_btn,
                self.open_export_btn,
            ],
            2,
        )
        root.addWidget(self.report_actions)

        self.export_path = QLabel()
        self.export_path.setWordWrap(True)
        root.addWidget(self.export_path)

        self.preview = QTableWidget(0, 5, self)
        configure_data_table(self.preview)
        self.preview.setMinimumHeight(160)
        root.addWidget(self.preview, 1)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.set_icon(icon_step_report())
        self.chrome.title.setText(_step_title(5, "Report", self._lang))
        self.chrome.hint.setText(
            tr("Checks stay on your computer. Free HTML/CSV is a working report — not an official seal.")
        )
        self.chrome.set_tip(tr("Tip · Report: export free HTML/CSV — not an official seal."))
        self.meta.setText(tr("Run checks to fill report metadata."))
        self.refresh_btn.setText(btn("Refresh from last check"))
        self.html_btn.setText(btn("Export HTML"))
        self.csv_btn.setText(btn("Export CSV"))
        self.official_btn.setText(btn("Official PDF/DOCX (coming soon)"))
        self.official_btn.setToolTip(
            tr("Official sealed PDF/DOCX is not available in this version yet.")
        )
        self.open_export_btn.setText(btn("Open saved file"))
        self.export_path.setText("")
        self.preview.setHorizontalHeaderLabels(
            [
                tr("Requirement"),
                tr("Source clause"),
                tr("Status"),
                tr("Evidence"),
                tr("Features"),
            ]
        )
        self.banner.show_state(
            StateBanner.ROLE_EMPTY,
            tr("Run checks first, then export free HTML or CSV."),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Export HTML"))


class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        scroll = _make_scroll_area(self)
        body = QWidget(scroll)
        root = QVBoxLayout(body)
        root.setContentsMargins(6, 6, 10, 16)
        root.setSpacing(10)
        _prepare_scroll_body(body, root)

        # Language — heading + framed content (no QGroupBox title).
        self.lang_heading = _section_heading(body, icon=icon_section_language())
        root.addWidget(self.lang_heading)
        self.lang_group = _section_frame(body)
        lang_form = QFormLayout(self.lang_group)
        lang_form.setContentsMargins(10, 10, 10, 10)
        lang_form.setHorizontalSpacing(12)
        lang_form.setVerticalSpacing(10)
        self.language = QComboBox(self)
        self.language.addItem("فارسی", "fa")
        self.language.addItem("English", "en")
        self.lang_label = QLabel()
        self.apply_lang_btn = QPushButton(self)
        self.apply_lang_btn.setIcon(icon_apply())
        self.apply_lang_btn.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        lang_row = QHBoxLayout()
        lang_row.setSpacing(8)
        lang_row.addWidget(self.language, 1)
        lang_row.addWidget(self.apply_lang_btn, 0)
        lang_form.addRow(self.lang_label, lang_row)
        root.addWidget(self.lang_group)

        # AI provider
        self.ai_heading = _section_heading(body, icon=icon_section_ai())
        root.addWidget(self.ai_heading)
        self.ai_group = _section_frame(body)
        ai_form = QFormLayout(self.ai_group)
        ai_form.setContentsMargins(10, 10, 10, 10)
        ai_form.setHorizontalSpacing(12)
        ai_form.setVerticalSpacing(10)
        self.ai_base_url = QLineEdit(self)
        self.ai_base_url.setPlaceholderText("https://… or http://localhost:11434/v1")
        _ltr(self.ai_base_url)
        self.base_url_label = QLabel()
        ai_form.addRow(self.base_url_label, self.ai_base_url)
        self.ai_model = QLineEdit(self)
        _ltr(self.ai_model)
        self.model_label = QLabel()
        ai_form.addRow(self.model_label, self.ai_model)
        self.key_label = QLabel()
        self.ai_key_status = QLabel()
        self.ai_key_status.setWordWrap(True)
        ai_form.addRow(self.key_label, self.ai_key_status)
        self._key_state = ""
        self._key_localhost = False
        self.save_ai_btn = QPushButton(self)
        self.save_ai_btn.setIcon(icon_save())
        self.store_key_btn = QPushButton(self)
        self.store_key_btn.setIcon(icon_key())
        self.test_ai_btn = QPushButton(self)
        self.test_ai_btn.setIcon(icon_plug())
        self.ai_actions = ButtonRow(self, columns=1)
        self.ai_actions.set_buttons(
            [self.save_ai_btn, self.store_key_btn, self.test_ai_btn], 1
        )
        ai_form.addRow(self.ai_actions)
        self.ai_note = QLabel()
        self.ai_note.setWordWrap(True)
        ai_form.addRow(self.ai_note)
        root.addWidget(self.ai_group)

        # Privacy
        self.privacy_heading = _section_heading(body, icon=icon_section_privacy())
        root.addWidget(self.privacy_heading)
        self.privacy_group = _section_frame(body)
        privacy_l = QVBoxLayout(self.privacy_group)
        privacy_l.setContentsMargins(10, 10, 10, 10)
        privacy_l.setSpacing(8)
        self.privacy_note = QLabel()
        self.privacy_note.setWordWrap(True)
        privacy_l.addWidget(self.privacy_note)
        root.addWidget(self.privacy_group)

        # Developer / local cloud API (checkbox always visible; fields when enabled)
        self.dev_heading = _section_heading(body)
        root.addWidget(self.dev_heading)
        self.dev_toggle_group = _section_frame(body)
        toggle_l = QVBoxLayout(self.dev_toggle_group)
        toggle_l.setContentsMargins(10, 10, 10, 10)
        toggle_l.setSpacing(8)
        self.dev_mode_cb = QCheckBox(self)
        toggle_l.addWidget(self.dev_mode_cb)
        self.dev_toggle_note = QLabel()
        self.dev_toggle_note.setWordWrap(True)
        toggle_l.addWidget(self.dev_toggle_note)
        root.addWidget(self.dev_toggle_group)
        self.dev_group = _section_frame(body)
        self.dev_group.setVisible(False)
        dev_form = QFormLayout(self.dev_group)
        dev_form.setContentsMargins(10, 10, 10, 10)
        dev_form.setHorizontalSpacing(12)
        dev_form.setVerticalSpacing(10)
        self.api_base_url = QLineEdit(self)
        _ltr(self.api_base_url)
        self.api_url_label = QLabel()
        self.save_api_btn = QPushButton(self)
        self.api_note = QLabel()
        self.api_note.setWordWrap(True)
        dev_form.addRow(self.api_url_label, self.api_base_url)
        dev_form.addRow(self.save_api_btn)
        dev_form.addRow(self.api_note)
        root.addWidget(self.dev_group)

        # About
        self.about_heading = _section_heading(body, icon=icon_section_about())
        root.addWidget(self.about_heading)
        self.about_group = _section_frame(body)
        about_l = QVBoxLayout(self.about_group)
        about_l.setContentsMargins(10, 10, 10, 10)
        self.about_label = QLabel()
        self.about_label.setWordWrap(True)
        about_l.addWidget(self.about_label)
        root.addWidget(self.about_group)

        scroll.setWidget(body)
        outer.addWidget(scroll, 1)
        self.banner = StateBanner(self)
        outer.addWidget(self.banner)
        self.retranslate_ui(self._lang)

    def set_key_state(self, state: str, *, localhost: bool = False) -> None:
        """Show where the AI key lives without ever displaying the key itself."""
        self._key_state = state or ""
        self._key_localhost = bool(localhost)
        tr = lambda s: _tr(s, self._lang)
        if self._key_state == KEY_STATE_STORED:
            text, color = tr("● Stored securely"), "#147a6f"
        elif self._key_state == KEY_STATE_SESSION:
            text, color = tr("● Temporary (until QGIS closes)"), "#b45309"
        elif self._key_localhost:
            text, color = tr("○ Not needed for a local server"), "#6b7280"
        else:
            text, color = tr("○ No key stored"), "#6b7280"
        self.ai_key_status.setText(text)
        self.ai_key_status.setStyleSheet(f"color: {color}; font-weight: 600;")
        self.store_key_btn.setText(
            _btn("Change API key…" if self._key_state else "Store API key securely…", self._lang)
        )

    def sync_developer_visibility(self, settings) -> None:
        enabled = is_developer_mode(settings)
        self.dev_toggle_group.setVisible(developer_ui_allowed(settings))
        self.dev_mode_cb.blockSignals(True)
        self.dev_mode_cb.setChecked(enabled)
        self.dev_mode_cb.blockSignals(False)
        self.dev_group.setVisible(enabled)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.lang_heading.setText(tr("Language and display"))
        self.lang_label.setText(tr("Interface language"))
        self.apply_lang_btn.setText(btn("Apply language"))
        self.ai_heading.setText(tr("Your AI provider"))
        self.base_url_label.setText(tr("Base URL"))
        self.model_label.setText(tr("Model"))
        self.ai_model.setPlaceholderText(tr("Model name (required for remote APIs)"))
        self.ai_base_url.setPlaceholderText("https://…  |  http://localhost:11434/v1")
        self.key_label.setText(tr("API key"))
        self.store_key_btn.setToolTip(
            tr("Opens a secure window. The key is encrypted by QGIS Authentication.")
        )
        self.test_ai_btn.setText(btn("Test connection"))
        self.test_ai_btn.setToolTip(tr("Checks URL, model and key without sending your data."))
        self.save_ai_btn.setText(btn("Save AI settings"))
        self.save_ai_btn.setToolTip(tr("Saves URL and model only."))
        self.ai_note.setText(
            tr("Order: save URL and model → store key (not needed for localhost) → test connection.")
        )
        self.set_key_state(self._key_state, localhost=self._key_localhost)
        self.privacy_heading.setText(tr("Privacy and consent"))
        self.privacy_note.setText(
            tr(
                "Nothing is sent until you review and allow once. Changing the AI host needs new consent."
            )
        )
        self.dev_heading.setText(tr("Developer — cloud API"))
        self.dev_mode_cb.setText(tr("Enable local / developer cloud API"))
        self.dev_toggle_note.setText(
            tr(
                "Turn this on to connect Account to your local web server "
                "(http://127.0.0.1:8765). Off for normal users until the cloud service is live."
            )
        )
        self.api_url_label.setText(tr("API base URL"))
        self.api_base_url.setPlaceholderText("http://127.0.0.1:8765/api/v1")
        self.save_api_btn.setText(btn("Save API URL"))
        self.api_note.setText(
            tr(
                "Default local URL is used if empty. Production must be HTTPS. "
                "Tokens stay bound to this origin."
            )
        )
        self.about_heading.setText(tr("About"))
        self.about_label.setText(
            tr(
                "GeoDoctor AI — free offline checks and fixes. Cloud account features appear when the service is online."
            )
        )


class AccountPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        scroll = _make_scroll_area(self)
        body = QWidget(scroll)
        root = QVBoxLayout(body)
        root.setContentsMargins(8, 8, 12, 20)
        root.setSpacing(10)
        _prepare_scroll_body(body, root)

        self._state = STATE_SIGNED_OUT
        self._code_total = 0

        self.heading = _section_heading(body, icon=icon_account())
        root.addWidget(self.heading)

        # Profile card: avatar, state title + pill, subtitle (status_label), primary action.
        self.profile_card = _account_card(body)
        profile_l = QVBoxLayout(self.profile_card)
        profile_l.setContentsMargins(12, 12, 12, 12)
        profile_l.setSpacing(10)
        top = QHBoxLayout()
        top.setSpacing(10)
        self.avatar = QLabel(self.profile_card)
        self.avatar.setFixedSize(40, 40)
        self.avatar.setAlignment(Qt.AlignCenter)
        self.avatar.setPixmap(icon_account(28).pixmap(28, 28))
        self.avatar.setStyleSheet(
            "background: rgba(20, 122, 111, 0.12); border-radius: 20px; border: none;"
        )
        top.addWidget(self.avatar, 0, Qt.AlignTop)
        text_col = QVBoxLayout()
        text_col.setSpacing(3)
        title_row = QHBoxLayout()
        title_row.setSpacing(6)
        self.title_label = QLabel(self.profile_card)
        self.title_label.setWordWrap(True)
        self.title_label.setStyleSheet("font-size: 11pt; font-weight: 600; border: none;")
        self.state_pill = QLabel(self.profile_card)
        title_row.addWidget(self.title_label, 1)
        title_row.addWidget(self.state_pill, 0, Qt.AlignTop)
        text_col.addLayout(title_row)
        self.status_label = QLabel(self.profile_card)
        self.status_label.setTextFormat(Qt.PlainText)
        self.status_label.setWordWrap(True)
        self.status_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.status_label.setStyleSheet(f"color: {muted_text_color()}; border: none;")
        text_col.addWidget(self.status_label)
        top.addLayout(text_col, 1)
        profile_l.addLayout(top)
        self.login_btn = QPushButton(self.profile_card)
        self.login_btn.setIcon(icon_sign_in())
        _style_primary(self.login_btn)
        profile_l.addWidget(self.login_btn)
        root.addWidget(self.profile_card)

        # Credits card (signed in only).
        self.credits_card = _account_card(body)
        credits_l = QVBoxLayout(self.credits_card)
        credits_l.setContentsMargins(12, 12, 12, 12)
        credits_l.setSpacing(6)
        credits_top = QHBoxLayout()
        credits_top.setSpacing(8)
        coin = QLabel(self.credits_card)
        coin.setPixmap(icon_credits(18).pixmap(18, 18))
        coin.setStyleSheet("border: none;")
        self.credits_caption = QLabel(self.credits_card)
        self.credits_caption.setStyleSheet(f"color: {muted_text_color()}; border: none;")
        credits_top.addWidget(coin, 0)
        credits_top.addWidget(self.credits_caption, 1)
        credits_l.addLayout(credits_top)
        self.balance_label = QLabel("—", self.credits_card)
        self.balance_label.setTextFormat(Qt.PlainText)
        self.balance_label.setStyleSheet("font-size: 20pt; font-weight: 700; border: none;")
        credits_l.addWidget(self.balance_label)
        self.credits_hint = QLabel(self.credits_card)
        self.credits_hint.setWordWrap(True)
        self.credits_hint.setStyleSheet(f"color: {muted_text_color()}; font-size: 8.5pt; border: none;")
        credits_l.addWidget(self.credits_hint)
        self.buy_btn = QPushButton(self.credits_card)
        self.buy_btn.setIcon(icon_credits())
        _style_primary(self.buy_btn)
        credits_l.addWidget(self.buy_btn)
        root.addWidget(self.credits_card)

        # Device-code panel (waiting for browser approval).
        self.code_panel = _account_card(body)
        code_l = QVBoxLayout(self.code_panel)
        code_l.setContentsMargins(12, 12, 12, 12)
        code_l.setSpacing(8)
        self.code_caption = QLabel(self.code_panel)
        self.code_caption.setStyleSheet(f"color: {muted_text_color()}; border: none;")
        code_l.addWidget(self.code_caption)
        self.code_value = QLabel("", self.code_panel)
        self.code_value.setTextFormat(Qt.PlainText)
        self.code_value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.code_value.setStyleSheet(
            "font-family: Consolas, 'DejaVu Sans Mono', monospace; font-size: 20pt; "
            "font-weight: 700; letter-spacing: 3px; padding: 10px; border-radius: 6px; "
            "background: rgba(20, 122, 111, 0.10); border: 1px dashed rgba(20, 122, 111, 0.55);"
        )
        _ltr(self.code_value)
        mark_centered(self.code_value)
        code_l.addWidget(self.code_value)
        self.countdown_bar = QProgressBar(self.code_panel)
        self.countdown_bar.setTextVisible(False)
        self.countdown_bar.setFixedHeight(4)
        self.countdown_bar.setRange(0, 100)
        self.countdown_bar.setStyleSheet(
            "QProgressBar { background: rgba(120, 120, 120, 0.25); border: none; border-radius: 2px; }"
            "QProgressBar::chunk { background: #147a6f; border-radius: 2px; }"
        )
        code_l.addWidget(self.countdown_bar)
        self.countdown_label = QLabel("", self.code_panel)
        self.countdown_label.setStyleSheet(f"color: {muted_text_color()}; font-size: 8.5pt; border: none;")
        code_l.addWidget(self.countdown_label)
        self.steps_label = QLabel(self.code_panel)
        self.steps_label.setWordWrap(True)
        self.steps_label.setStyleSheet("border: none;")
        code_l.addWidget(self.steps_label)
        self.verify_url_label = QLabel("", self.code_panel)
        self.verify_url_label.setTextFormat(Qt.PlainText)
        self.verify_url_label.setWordWrap(True)
        self.verify_url_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.verify_url_label.setStyleSheet(f"color: {muted_text_color()}; font-size: 8.5pt; border: none;")
        code_l.addWidget(self.verify_url_label)
        self.open_browser_btn = QPushButton(self.code_panel)
        self.open_browser_btn.setIcon(icon_browser())
        _style_primary(self.open_browser_btn)
        self.copy_code_btn = QPushButton(self.code_panel)
        self.copy_code_btn.setIcon(icon_copy())
        self.cancel_login_btn = QPushButton(self.code_panel)
        self.cancel_login_btn.setIcon(icon_cancel())
        self.cancel_login_btn.setFlat(True)
        self.cancel_login_btn.setCursor(Qt.PointingHandCursor)
        self.wait_actions = ButtonRow(self.code_panel, columns=2)
        self.wait_actions.set_buttons([self.open_browser_btn, self.copy_code_btn], 2)
        self.copy_code_btn.setMinimumHeight(30)
        code_l.addWidget(self.wait_actions)
        code_l.addWidget(self.cancel_login_btn)
        self.wait_hint = QLabel(self.code_panel)
        self.wait_hint.setWordWrap(True)
        self.wait_hint.setStyleSheet(f"color: {muted_text_color()}; font-size: 8.5pt; border: none;")
        code_l.addWidget(self.wait_hint)
        root.addWidget(self.code_panel)

        # Backward-compatible alias used by older controller paths
        self.user_code_label = self.code_value

        # Secondary actions when signed in.
        self.refresh_btn = QPushButton(self)
        self.refresh_btn.setIcon(icon_refresh())
        self.logout_btn = QPushButton(self)
        self.logout_btn.setIcon(icon_sign_out())
        self.account_actions = ButtonRow(body, columns=2)
        self.account_actions.set_buttons([self.refresh_btn, self.logout_btn], 2)
        root.addWidget(self.account_actions)

        # How it works / privacy (signed out only).
        self.intro_frame = _section_frame(body)
        intro_l = QVBoxLayout(self.intro_frame)
        intro_l.setContentsMargins(10, 10, 10, 10)
        intro_l.setSpacing(6)
        self.intro = QLabel()
        self.intro.setWordWrap(True)
        self.intro.setStyleSheet("font-weight: 600;")
        intro_l.addWidget(self.intro)
        self.steps_hint = QLabel()
        self.steps_hint.setWordWrap(True)
        intro_l.addWidget(self.steps_hint)
        self.privacy_hint = QLabel()
        self.privacy_hint.setWordWrap(True)
        self.privacy_hint.setStyleSheet(f"color: {muted_text_color()}; font-size: 8.5pt;")
        intro_l.addWidget(self.privacy_hint)
        root.addWidget(self.intro_frame)

        scroll.setWidget(body)
        outer.addWidget(scroll, 1)
        self.retranslate_ui(self._lang)
        self.set_signed_out()

    def set_device_session(
        self,
        *,
        user_code: str,
        verification_url: str,
        remaining_seconds: int,
        language: Optional[str] = None,
    ) -> None:
        lang = language or self._lang
        tr = lambda s: _tr(s, lang)
        self.code_value.setText(user_code)
        self.verify_url_label.setText(
            tr("Approval page: {url}").format(url=verification_url)
        )
        self._code_total = max(1, int(remaining_seconds))
        self.set_countdown(remaining_seconds, language=lang)

    def set_countdown(self, remaining_seconds: int, language: Optional[str] = None) -> None:
        lang = language or self._lang
        tr = lambda s: _tr(s, lang)
        sec = max(0, int(remaining_seconds))
        mins, rem = divmod(sec, 60)
        clock = f"{mins}:{rem:02d}"
        self.countdown_label.setText(
            tr("Code expires in {clock}").format(clock=localize_ui_number(clock, lang))
        )
        total = self._code_total or max(1, sec)
        self.countdown_bar.setValue(int(round(100 * min(sec, total) / total)))

    def set_balance(self, value) -> None:
        try:
            amount = int(value)
        except (TypeError, ValueError):
            self.balance_label.setText("—")
            return
        text = f"{amount:,}"
        if self._lang == "fa":
            text = text.replace(",", "\u066c")
        self.balance_label.setText(localize_ui_number(text, self._lang))

    def _apply_state(self) -> None:
        state = self._state
        tr = lambda s: _tr(s, self._lang)
        title, pill, fg, bg = {
            STATE_UNAVAILABLE: (
                "Cloud account is not available yet", "Unavailable", "#6b7280", "rgba(107,114,128,0.14)"
            ),
            STATE_SIGNED_OUT: ("Not signed in", "Offline", "#6b7280", "rgba(107,114,128,0.14)"),
            STATE_WAITING: ("Waiting for browser approval", "Waiting", "#b45309", "rgba(180,83,9,0.14)"),
            STATE_SIGNED_IN: ("Signed in", "Connected", "#147a6f", "rgba(20,122,111,0.14)"),
        }[state]
        self.title_label.setText(tr(title))
        self.state_pill.setText("● " + tr(pill))
        self.state_pill.setStyleSheet(
            f"color: {fg}; background: {bg}; border: none; border-radius: 9px; "
            "padding: 2px 8px; font-size: 8.5pt; font-weight: 600;"
        )
        signed_in = state == STATE_SIGNED_IN
        waiting = state == STATE_WAITING
        self.login_btn.setVisible(state in (STATE_SIGNED_OUT, STATE_UNAVAILABLE))
        self.login_btn.setEnabled(state == STATE_SIGNED_OUT)
        self.login_btn.setToolTip(
            tr("Enable local / developer cloud API in Settings, or wait for the public service.")
            if state == STATE_UNAVAILABLE
            else ""
        )
        self.credits_card.setVisible(signed_in)
        self.account_actions.setVisible(signed_in)
        self.refresh_btn.setVisible(signed_in)
        self.logout_btn.setVisible(signed_in)
        self.buy_btn.setVisible(signed_in)
        self.code_panel.setVisible(waiting)
        self.copy_code_btn.setVisible(waiting)
        self.open_browser_btn.setVisible(waiting)
        self.cancel_login_btn.setVisible(waiting)
        self.intro_frame.setVisible(state in (STATE_SIGNED_OUT, STATE_UNAVAILABLE))

    def set_unavailable(self) -> None:
        self._state = STATE_UNAVAILABLE
        self._clear_code()
        self._apply_state()

    def set_signed_out(self) -> None:
        self._state = STATE_SIGNED_OUT
        self._clear_code()
        self._apply_state()

    def set_waiting(self) -> None:
        self._state = STATE_WAITING
        self._apply_state()

    def set_signed_in(self) -> None:
        self._state = STATE_SIGNED_IN
        self._clear_code()
        self._apply_state()

    def _clear_code(self) -> None:
        self.code_value.setText("")
        self.verify_url_label.setText("")
        self.countdown_label.setText("")
        self.countdown_bar.setValue(0)
        self._code_total = 0

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.heading.setText(tr("Account"))
        self.intro.setText(tr("How sign-in works"))
        self.steps_hint.setText(
            tr(
                "1. Press Sign in — a one-time code appears here.\n"
                "2. Approve the code on the website.\n"
                "3. This panel signs in by itself."
            )
        )
        self.privacy_hint.setText(
            tr(
                "Your password is entered only on the website, never in QGIS. "
                "The access token is kept in QGIS Authentication. Offline features need no account."
            )
        )
        if self._state in (STATE_SIGNED_OUT, STATE_UNAVAILABLE):
            self.status_label.setText(
                tr("Not signed in. Free offline features work without an account.")
            )
        self.credits_caption.setText(tr("Credit balance"))
        self.credits_hint.setText(tr("Used only for paid cloud features. Offline checks stay free."))
        self.code_caption.setText(tr("Your one-time code"))
        self.steps_label.setText(
            tr(
                "1. Open the approval page and sign in.\n"
                "2. Check that the code matches, then approve.\n"
                "3. Come back — this panel updates automatically."
            )
        )
        self.wait_hint.setText(tr("Keep QGIS open. Never share this code with anyone."))
        self.login_btn.setText(btn("Sign in with browser"))
        self.refresh_btn.setText(btn("Refresh"))
        self.buy_btn.setText(btn("Buy credits"))
        self.logout_btn.setText(btn("Sign out"))
        self.copy_code_btn.setText(btn("Copy code"))
        self.open_browser_btn.setText(btn("Open approval page"))
        self.cancel_login_btn.setText(btn("Cancel"))
        self._apply_state()


class HelpPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        # Single scroller (QTextBrowser) — better FA RTL than QLabel rich text.
        self.body = QTextBrowser(self)
        self.body.setObjectName("geodoctorHelpBody")
        mark_rich_text_locale(self.body)
        self.body.setOpenExternalLinks(True)
        self.body.setOpenLinks(True)
        self.body.setReadOnly(True)
        self.body.setFrameShape(QFrame.NoFrame)
        self.body.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.body.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.body.document().setDocumentMargin(10)
        outer.addWidget(self.body, 1)
        self.retranslate_ui(self._lang)

    def _apply_help_direction(self, rtl: bool) -> None:
        direction = Qt.RightToLeft if rtl else Qt.LeftToRight
        align = Qt.AlignRight | Qt.AlignAbsolute if rtl else Qt.AlignLeft | Qt.AlignAbsolute
        self.setLayoutDirection(direction)
        self.body.setLayoutDirection(direction)
        doc = self.body.document()
        option = doc.defaultTextOption()
        option.setTextDirection(direction)
        option.setAlignment(align)
        doc.setDefaultTextOption(option)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        rtl = self._lang == "fa"
        html = t(
            "<h3>GeoDoctor AI — Help</h3>"
            "<p>Check spatial data against a client specification before you deliver. "
            "The free core runs on your computer.</p>"
            "<h4>Quick start</h4>"
            "<ol>"
            "<li><b>Data</b> — select vector layers and run Profile &amp; continue.</li>"
            "<li><b>Rules</b> — add offline rules, or optionally extract from a specification with your AI.</li>"
            "<li><b>Check</b> — run local checks and review each finding.</li>"
            "<li><b>Fix</b> — preview safe fixes; write only a new GeoPackage copy.</li>"
            "<li><b>Report</b> — export free HTML/CSV (working report, not an official seal).</li>"
            "</ol>"
            "<h4>AI (optional)</h4>"
            "<ul>"
            "<li>Set Base URL and Model in Settings.</li>"
            "<li>Remote hosts need an API key stored in QGIS Authentication.</li>"
            "<li>Permanent key path: Settings → Options → Authentication (unlock) → Store API key.</li>"
            "<li>Use Test connection before extract. Specification text is sent only after consent.</li>"
            "</ul>"
            "<h4>Privacy &amp; safety</h4>"
            "<ul>"
            "<li>Nothing leaves this PC until you review the payload and allow once.</li>"
            "<li>Keys are never stored in plain project settings, logs, or reports.</li>"
            "<li>Fixes never overwrite source layers — only a new GeoPackage.</li>"
            "</ul>"
            "<h4>Account (optional)</h4>"
            "<p>Sign-in uses a one-time browser code. The plugin never asks for your website password. "
            "Offline features work without an account.</p>"
            "<p>Sample data: <code>sample_data</code> in the plugin folder. Support: project homepage.</p>",
            self._lang,
        )
        self._apply_help_direction(rtl)
        self.body.setHtml(wrap_rich_text(html, self._lang))
        # Re-apply after setHtml — Qt may reset document option while parsing.
        self._apply_help_direction(rtl)
