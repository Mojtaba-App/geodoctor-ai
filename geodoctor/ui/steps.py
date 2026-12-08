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
    QVBoxLayout,
    QWidget,
)

from ..core.api_config import is_developer_mode
from ..core.i18n import resolve_ui_language, t
from .bidi import ui_text
from .icons import icon_apply, icon_zoom
from .locale_layout import mark_centered, mark_ltr, wrap_rich_text
from .state_banner import StateBanner
from .widgets import ButtonRow, StepChrome, StepFooter, configure_data_table


def _ltr(widget) -> None:
    mark_ltr(widget)


def _tr(source: str, language: str, *, button: bool = False) -> str:
    """Translate then polish for labels or buttons."""
    return ui_text(t(source, language), language, for_button=button)


def _btn(source: str, language: str) -> str:
    return _tr(source, language, button=True)


def _section_heading(parent: QWidget) -> QLabel:
    """Plain section title — avoids QGroupBox title-over-content painting bugs."""
    label = QLabel(parent)
    label.setObjectName("geodoctorSectionHeading")
    label.setWordWrap(True)
    label.setStyleSheet("font-weight: 600; margin-top: 4px; margin-bottom: 2px;")
    return label


def _section_frame(parent: QWidget) -> QFrame:
    frame = QFrame(parent)
    frame.setFrameShape(QFrame.StyledPanel)
    frame.setObjectName("geodoctorSectionFrame")
    return frame


class DataStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.chrome = StepChrome(self)
        root.addWidget(self.chrome)

        self.search = QLineEdit(self)
        root.addWidget(self.search)
        self.select_all_btn = QPushButton(self)
        self.select_none_btn = QPushButton(self)
        self.layer_tools = ButtonRow(self, columns=2)
        self.layer_tools.set_buttons([self.select_all_btn, self.select_none_btn], 2)
        root.addWidget(self.layer_tools)

        self.layer_list = QListWidget(self)
        self.layer_list.setSelectionMode(QListWidget.MultiSelection)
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
        self.fields_table = QTableWidget(0, 5, self)
        configure_data_table(self.fields_table)
        split.addWidget(self.profile_table)
        split.addWidget(self.fields_table)
        split.setStretchFactor(0, 1)
        split.setStretchFactor(1, 1)
        root.addWidget(split, 2)

        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.footer = StepFooter(self)
        root.addWidget(self.footer)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.title.setText(tr("1 · Data"))
        self.chrome.hint.setText(tr("Select layers to profile and check."))
        self.search.setPlaceholderText(tr("Search layers…"))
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
        root = QVBoxLayout(self)
        root.setSpacing(10)
        self.chrome = StepChrome(self)
        root.addWidget(self.chrome)

        # Vertical stack with plain headings (no QGroupBox titles — they collide in RTL).
        self.manual_heading_label = _section_heading(self)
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

        self.ai_heading_label = _section_heading(self)
        root.addWidget(self.ai_heading_label)
        self.ai_box = _section_frame(self)
        ai_l = QVBoxLayout(self.ai_box)
        ai_l.setContentsMargins(10, 10, 10, 10)
        ai_l.setSpacing(8)
        self.spec_edit = QPlainTextEdit(self)
        self.spec_edit.setMinimumHeight(100)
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
        root.addWidget(self.rules_table, 2)

        self.manual_heading = QLabel()
        self.manual_heading.setWordWrap(True)
        root.addWidget(self.manual_heading)
        self.manual_list = QPlainTextEdit(self)
        self.manual_list.setReadOnly(True)
        self.manual_list.setMaximumHeight(90)
        root.addWidget(self.manual_list)

        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.footer = StepFooter(self)
        root.addWidget(self.footer)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.title.setText(tr("2 · Rules"))
        self.chrome.hint.setText(
            tr("Configure rules manually, or paste a specification for optional AI extraction.")
        )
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
                "Manual rules work offline. AI proposals stay inactive until you activate them. "
                "Configure your own AI endpoint in Settings."
            ),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Continue to Check"))


class CheckStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.chrome = StepChrome(self)
        root.addWidget(self.chrome)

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
        detail_l.addWidget(self.detail)
        split.addWidget(detail_wrap)
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 2)
        root.addWidget(split, 1)

        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.footer = StepFooter(self)
        root.addWidget(self.footer)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.title.setText(tr("3 · Check"))
        self.chrome.hint.setText(tr("Run deterministic checks and review findings."))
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
            tr("No findings yet. Run checks, then select a row for details."),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Run checks"))


class FixStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        self._output_custom = False
        root = QVBoxLayout(self)
        self.chrome = StepChrome(self)
        root.addWidget(self.chrome)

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
        root.addWidget(self.changelog, 1)

        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.footer = StepFooter(self)
        root.addWidget(self.footer)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.title.setText(tr("4 · Fix"))
        self.chrome.hint.setText(tr("Safe fixes write to a new GeoPackage only — never the source."))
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
            tr("Preview fixes, confirm copy-only, then write a new GeoPackage."),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Apply selected fixes"))
        self.footer.set_primary_enabled(
            False,
            tr("Select rows, choose an output path, and confirm copy-only first."),
        )


class ReportStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.chrome = StepChrome(self)
        root.addWidget(self.chrome)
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
        root.addWidget(self.preview, 1)

        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.footer = StepFooter(self)
        root.addWidget(self.footer)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.chrome.title.setText(tr("5 · Report"))
        self.chrome.hint.setText(
            tr("Checks run on your computer. This report is not an official certification.")
        )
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
            tr("Run checks first, then export free HTML/CSV."),
            self._lang,
        )
        self.footer.retranslate(btn("Back"), btn("Export HTML"))


class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        body = QWidget()
        root = QVBoxLayout(body)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(14)

        # Language — heading + framed content (no QGroupBox title).
        self.lang_heading = _section_heading(body)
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
        self.ai_heading = _section_heading(body)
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
        self.save_ai_btn = QPushButton(self)
        self.ai_actions = ButtonRow(self, columns=1)
        self.ai_actions.set_buttons([self.store_key_btn, self.save_ai_btn], 1)
        ai_form.addRow(self.ai_actions)
        self.ai_note = QLabel()
        self.ai_note.setWordWrap(True)
        ai_form.addRow(self.ai_note)
        root.addWidget(self.ai_group)

        # Privacy
        self.privacy_heading = _section_heading(body)
        root.addWidget(self.privacy_heading)
        self.privacy_group = _section_frame(body)
        privacy_l = QVBoxLayout(self.privacy_group)
        privacy_l.setContentsMargins(10, 10, 10, 10)
        privacy_l.setSpacing(8)
        self.privacy_note = QLabel()
        self.privacy_note.setWordWrap(True)
        privacy_l.addWidget(self.privacy_note)
        root.addWidget(self.privacy_group)

        # Developer (hidden unless enabled)
        self.dev_heading = _section_heading(body)
        self.dev_heading.setVisible(False)
        root.addWidget(self.dev_heading)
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
        self.about_heading = _section_heading(body)
        root.addWidget(self.about_heading)
        self.about_group = _section_frame(body)
        about_l = QVBoxLayout(self.about_group)
        about_l.setContentsMargins(10, 10, 10, 10)
        self.about_label = QLabel()
        self.about_label.setWordWrap(True)
        about_l.addWidget(self.about_label)
        root.addWidget(self.about_group)

        root.addStretch(1)
        scroll.setWidget(body)
        outer.addWidget(scroll)
        self.retranslate_ui(self._lang)

    def sync_developer_visibility(self, settings) -> None:
        visible = is_developer_mode(settings)
        self.dev_heading.setVisible(visible)
        self.dev_group.setVisible(visible)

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
        self.save_ai_btn.setText(btn("Save AI settings"))
        self.ai_note.setText(
            tr(
                "Optional key is stored securely by QGIS — never in plain settings, projects, logs, or reports. "
                "Local OpenAI-compatible servers may work without a key. "
                "Specification text may be confidential; consent is required before send."
            )
        )
        self.privacy_heading.setText(tr("Privacy and consent"))
        self.privacy_note.setText(
            tr(
                "Nothing is sent to a network endpoint until you review the payload and allow it once. "
                "Changing the AI host requires a new consent."
            )
        )
        self.dev_heading.setText(tr("Developer — cloud API override"))
        self.api_url_label.setText(tr("API base URL"))
        self.save_api_btn.setText(btn("Save API URL"))
        self.api_note.setText(
            tr("Developer mode only. Must be HTTPS. Tokens stay bound to this origin.")
        )
        self.about_heading.setText(tr("About"))
        self.about_label.setText(
            tr(
                "GeoDoctor AI — free offline core. Cloud account features activate when the service is online."
            )
        )


class AccountPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.intro = QLabel()
        self.intro.setWordWrap(True)
        root.addWidget(self.intro)
        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        root.addWidget(self.status_label)
        self.balance_label = QLabel()
        root.addWidget(self.balance_label)
        self.user_code_label = QLabel("")
        self.user_code_label.setWordWrap(True)
        self.user_code_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        root.addWidget(self.user_code_label)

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
        root.addStretch(1)
        self.set_signed_out()
        self.retranslate_ui(self._lang)

    def set_signed_out(self) -> None:
        self.copy_code_btn.setVisible(False)
        self.open_browser_btn.setVisible(False)
        self.cancel_login_btn.setVisible(False)
        self.refresh_btn.setVisible(False)
        self.buy_btn.setVisible(False)
        self.logout_btn.setVisible(False)
        self.login_btn.setVisible(True)
        self.user_code_label.setText("")

    def set_waiting(self) -> None:
        self.login_btn.setVisible(False)
        self.copy_code_btn.setVisible(True)
        self.open_browser_btn.setVisible(True)
        self.cancel_login_btn.setVisible(True)
        self.refresh_btn.setVisible(False)
        self.buy_btn.setVisible(False)
        self.logout_btn.setVisible(False)

    def set_signed_in(self) -> None:
        self.login_btn.setVisible(False)
        self.copy_code_btn.setVisible(False)
        self.open_browser_btn.setVisible(False)
        self.cancel_login_btn.setVisible(False)
        self.refresh_btn.setVisible(True)
        self.buy_btn.setVisible(True)
        self.logout_btn.setVisible(True)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: _tr(s, self._lang)
        btn = lambda s: _btn(s, self._lang)
        self.intro.setText(tr("Sign-in uses a one-time device code in your browser."))
        self.status_label.setText(tr("Not signed in. Offline free features need no account."))
        self.balance_label.setText(tr("Credits balance: —"))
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
        root = QVBoxLayout(self)
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        self.body = QLabel()
        self.body.setWordWrap(True)
        self.body.setTextFormat(Qt.RichText)
        self.body.setOpenExternalLinks(True)
        scroll.setWidget(self.body)
        root.addWidget(scroll)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        html = t(
            "<h3>GeoDoctor AI</h3>"
            "<p>Check spatial data against a client specification before delivery.</p>"
            "<p><b>Quick start</b></p>"
            "<ol>"
            "<li><b>Data</b> — select layers and profile them.</li>"
            "<li><b>Rules</b> — add manual rules or extract from a specification with your AI.</li>"
            "<li><b>Check</b> — run deterministic checks and review findings.</li>"
            "<li><b>Fix</b> — preview safe fixes and write a new GeoPackage.</li>"
            "<li><b>Report</b> — export free HTML/CSV (not an official certification).</li>"
            "</ol>"
            "<p>Works fully offline with manual rules. A sample GeoPackage is bundled under sample_data.</p>"
            "<p>Privacy: consent is required before any network send. Support and issues: project homepage.</p>",
            self._lang,
        )
        self.body.setText(wrap_rich_text(html, self._lang))
        self.body.setLayoutDirection(
            Qt.RightToLeft if self._lang == "fa" else Qt.LeftToRight
        )
        self.body.setAlignment(
            (Qt.AlignRight | Qt.AlignAbsolute | Qt.AlignTop)
            if self._lang == "fa"
            else (Qt.AlignLeft | Qt.AlignAbsolute | Qt.AlignTop)
        )
