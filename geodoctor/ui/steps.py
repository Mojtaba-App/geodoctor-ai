# -*- coding: utf-8 -*-
"""Step pages for the main dock (bilingual via catalog-aware retranslate)."""

from __future__ import annotations

from typing import Optional

from qgis.PyQt.QtCore import Qt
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
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTableWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ..core.api_config import is_developer_mode
from ..core.i18n import resolve_ui_language, t
from .bidi import ui_text
from .icons import (
    icon_account,
    icon_apply,
    icon_key,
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
from .widgets import ButtonRow, StepChrome, StepFooter, configure_data_table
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
            self.severity_filter.addItem(value, value)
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
        self.store_key_btn = QPushButton(self)
        self.store_key_btn.setIcon(icon_key())
        self.test_ai_btn = QPushButton(self)
        self.save_ai_btn = QPushButton(self)
        self.ai_actions = ButtonRow(self, columns=1)
        self.ai_actions.set_buttons(
            [self.store_key_btn, self.test_ai_btn, self.save_ai_btn], 1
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
        self.retranslate_ui(self._lang)

    def sync_developer_visibility(self, settings) -> None:
        enabled = is_developer_mode(settings)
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
        self.store_key_btn.setText(btn("Store API key securely…"))
        self.store_key_btn.setToolTip(
            tr(
                "Tip: Permanent save → QGIS menu Settings → Options → Authentication "
                "(unlock if asked) → then store the key here again."
            )
        )
        self.test_ai_btn.setText(btn("Test connection"))
        self.test_ai_btn.setToolTip(tr("Tip: save URL/model, store key if needed, then test."))
        self.save_ai_btn.setText(btn("Save AI settings"))
        self.ai_note.setText(
            tr(
                "Keys stay in QGIS Authentication (not plain settings/logs). "
                "Localhost often needs no key. Test connection before extract; send only after consent."
            )
        )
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

        self.heading = _section_heading(body, icon=icon_account())
        root.addWidget(self.heading)

        intro_frame = _section_frame(body)
        intro_l = QVBoxLayout(intro_frame)
        intro_l.setContentsMargins(10, 10, 10, 10)
        intro_l.setSpacing(6)
        self.intro = QLabel()
        self.intro.setWordWrap(True)
        intro_l.addWidget(self.intro)
        self.steps_hint = QLabel()
        self.steps_hint.setWordWrap(True)
        self.steps_hint.setObjectName("geodoctorMuted")
        intro_l.addWidget(self.steps_hint)
        self.privacy_hint = QLabel()
        self.privacy_hint.setWordWrap(True)
        intro_l.addWidget(self.privacy_hint)
        root.addWidget(intro_frame)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("font-weight: 600;")
        root.addWidget(self.status_label)

        self.balance_label = QLabel()
        self.balance_label.setWordWrap(True)
        root.addWidget(self.balance_label)

        # Waiting panel (device code) — structured, not a raw dump
        self.code_panel = _section_frame(body)
        self.code_panel.setVisible(False)
        code_l = QVBoxLayout(self.code_panel)
        code_l.setContentsMargins(10, 10, 10, 10)
        code_l.setSpacing(8)
        self.code_caption = QLabel()
        self.code_caption.setWordWrap(True)
        code_l.addWidget(self.code_caption)
        self.code_value = QLabel("")
        self.code_value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.code_value.setAlignment(Qt.AlignCenter)
        self.code_value.setStyleSheet(
            "font-size: 18pt; font-weight: 700; letter-spacing: 0.12em; padding: 8px;"
        )
        _ltr(self.code_value)
        code_l.addWidget(self.code_value)
        self.verify_url_label = QLabel("")
        self.verify_url_label.setWordWrap(True)
        self.verify_url_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        _ltr(self.verify_url_label)
        code_l.addWidget(self.verify_url_label)
        self.countdown_label = QLabel("")
        self.countdown_label.setWordWrap(True)
        code_l.addWidget(self.countdown_label)
        self.wait_hint = QLabel()
        self.wait_hint.setWordWrap(True)
        code_l.addWidget(self.wait_hint)
        root.addWidget(self.code_panel)

        # Backward-compatible alias used by older controller paths
        self.user_code_label = self.code_value

        wait_row = QHBoxLayout()
        self.copy_code_btn = QPushButton(self)
        self.open_browser_btn = QPushButton(self)
        self.cancel_login_btn = QPushButton(self)
        wait_row.addWidget(self.copy_code_btn)
        wait_row.addWidget(self.open_browser_btn)
        wait_row.addWidget(self.cancel_login_btn)
        root.addLayout(wait_row)

        row = QHBoxLayout()
        self.login_btn = QPushButton(self)
        self.refresh_btn = QPushButton(self)
        self.buy_btn = QPushButton(self)
        self.logout_btn = QPushButton(self)
        row.addWidget(self.login_btn)
        row.addWidget(self.refresh_btn)
        row.addWidget(self.buy_btn)
        row.addWidget(self.logout_btn)
        root.addLayout(row)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)
        self.set_signed_out()
        self.retranslate_ui(self._lang)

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
            tr("Open in browser: {url}").format(url=verification_url)
        )
        self.set_countdown(remaining_seconds, language=lang)

    def set_countdown(self, remaining_seconds: int, language: Optional[str] = None) -> None:
        lang = language or self._lang
        tr = lambda s: _tr(s, lang)
        sec = max(0, int(remaining_seconds))
        mins, rem = divmod(sec, 60)
        clock = f"{mins}:{rem:02d}"
        self.countdown_label.setText(
            tr("Code valid for {clock} ({sec}s)").format(
                clock=localize_ui_number(clock, lang),
                sec=localize_ui_number(sec, lang),
            )
        )

    def set_signed_out(self) -> None:
        self.copy_code_btn.setVisible(False)
        self.open_browser_btn.setVisible(False)
        self.cancel_login_btn.setVisible(False)
        self.refresh_btn.setVisible(False)
        self.buy_btn.setVisible(False)
        self.logout_btn.setVisible(False)
        self.login_btn.setVisible(True)
        self.code_panel.setVisible(False)
        self.code_value.setText("")
        self.verify_url_label.setText("")
        self.countdown_label.setText("")
        self.balance_label.setVisible(True)

    def set_waiting(self) -> None:
        self.login_btn.setVisible(False)
        self.copy_code_btn.setVisible(True)
        self.open_browser_btn.setVisible(True)
        self.cancel_login_btn.setVisible(True)
        self.refresh_btn.setVisible(False)
        self.buy_btn.setVisible(False)
        self.logout_btn.setVisible(False)
        self.code_panel.setVisible(True)
        self.balance_label.setVisible(False)

    def set_signed_in(self) -> None:
        self.login_btn.setVisible(False)
        self.copy_code_btn.setVisible(False)
        self.open_browser_btn.setVisible(False)
        self.cancel_login_btn.setVisible(False)
        self.refresh_btn.setVisible(True)
        self.buy_btn.setVisible(True)
        self.logout_btn.setVisible(True)
        self.code_panel.setVisible(False)
        self.balance_label.setVisible(True)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.heading.setText(tr("Account"))
        self.intro.setText(
            tr(
                "Cloud sign-in uses a one-time browser code. "
                "The plugin never asks for your password."
            )
        )
        self.steps_hint.setText(
            tr(
                "1) Start sign-in here  ·  2) Confirm the code on the website  ·  "
                "3) This panel updates automatically"
            )
        )
        self.privacy_hint.setText(
            tr("Your password stays in the browser. Tokens are stored in QGIS Authentication.")
        )
        self.status_label.setText(
            tr("Not signed in. Free offline features work without an account.")
        )
        self.balance_label.setText(tr("Account credits: —"))
        self.code_caption.setText(tr("One-time sign-in code"))
        self.wait_hint.setText(
            tr("Keep this panel open. After browser approval, access appears here.")
        )
        self.login_btn.setText(btn("Sign in"))
        self.refresh_btn.setText(btn("Refresh balance"))
        self.buy_btn.setText(btn("Buy credits"))
        self.logout_btn.setText(btn("Sign out"))
        self.copy_code_btn.setText(btn("Copy code"))
        self.open_browser_btn.setText(btn("Open browser"))
        self.cancel_login_btn.setText(btn("Cancel"))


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
