# -*- coding: utf-8 -*-
"""Step pages for the main dock (bilingual via catalog-aware retranslate)."""

from __future__ import annotations

from typing import Optional

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from ..core.i18n import resolve_ui_language, t
from .icons import icon_apply
from .state_banner import StateBanner


def _ltr(widget) -> None:
    widget.setLayoutDirection(Qt.LeftToRight)


class DataStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.intro = QLabel()
        root.addWidget(self.intro)
        self.layer_list = QListWidget(self)
        self.layer_list.setSelectionMode(QListWidget.MultiSelection)
        _ltr(self.layer_list)
        root.addWidget(self.layer_list, 1)

        pack_row = QHBoxLayout()
        self.pack_label = QLabel()
        pack_row.addWidget(self.pack_label)
        self.domain_pack = QComboBox(self)
        pack_row.addWidget(self.domain_pack, 1)
        self.apply_preset_btn = QPushButton(self)
        pack_row.addWidget(self.apply_preset_btn)
        root.addLayout(pack_row)

        self.profile_btn = QPushButton(self)
        root.addWidget(self.profile_btn)

        self.profile_heading = QLabel()
        root.addWidget(self.profile_heading)
        self.profile_table = QTableWidget(0, 4, self)
        _ltr(self.profile_table)
        root.addWidget(self.profile_table, 1)

        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: t(s, self._lang)
        self.intro.setText(tr("Select project layers to include:"))
        self.pack_label.setText(tr("Domain pack preset:"))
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
        self.apply_preset_btn.setText(tr("Apply inactive presets"))
        self.profile_btn.setText(tr("Profile selected"))
        self.profile_heading.setText(tr("Profile summary"))
        self.profile_table.setHorizontalHeaderLabels(
            [tr("Layer"), tr("CRS"), tr("Geometry"), tr("Features")]
        )
        self.banner.show_state(
            StateBanner.ROLE_EMPTY,
            tr("No profile yet. Select layers, then run profiling."),
        )


class RulesStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.intro = QLabel()
        self.intro.setWordWrap(True)
        root.addWidget(self.intro)
        self.spec_edit = QPlainTextEdit(self)
        root.addWidget(self.spec_edit, 1)

        row = QHBoxLayout()
        self.show_payload_btn = QPushButton(self)
        self.extract_btn = QPushButton(self)
        self.add_rule_btn = QPushButton(self)
        self.approve_selected_btn = QPushButton(self)
        row.addWidget(self.show_payload_btn)
        row.addWidget(self.extract_btn)
        row.addWidget(self.add_rule_btn)
        row.addWidget(self.approve_selected_btn)
        root.addLayout(row)

        self.rules_table = QTableWidget(0, 5, self)
        _ltr(self.rules_table)
        root.addWidget(self.rules_table, 1)

        self.manual_heading = QLabel()
        root.addWidget(self.manual_heading)
        self.manual_list = QPlainTextEdit(self)
        self.manual_list.setReadOnly(True)
        self.manual_list.setMaximumHeight(90)
        root.addWidget(self.manual_list)

        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: t(s, self._lang)
        self.intro.setText(
            tr("Configure rules manually, or paste a specification for optional AI extraction.")
        )
        self.spec_edit.setPlaceholderText(
            tr("Paste structured specification text here (CRS, fields, topology, …).")
        )
        self.show_payload_btn.setText(tr("Show what would be sent"))
        self.extract_btn.setText(tr("Extract with AI…"))
        self.add_rule_btn.setText(tr("Add rule"))
        self.approve_selected_btn.setText(tr("Activate selected AI rules"))
        self.rules_table.setHorizontalHeaderLabels(
            [tr("Active"), tr("Type"), tr("Target"), tr("Severity"), tr("Origin")]
        )
        self.manual_heading.setText(tr("Manual checks (from AI / unmatched clauses)"))
        self.banner.show_state(
            StateBanner.ROLE_INFO,
            tr(
                "Manual rules work offline. AI proposals stay inactive until you activate them. "
                "Configure your own AI endpoint in Settings."
            ),
        )


class CheckStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.run_btn = QPushButton(self)
        root.addWidget(self.run_btn)

        self.findings_table = QTableWidget(0, 6, self)
        _ltr(self.findings_table)
        root.addWidget(self.findings_table, 1)

        self.summary = QLabel()
        root.addWidget(self.summary)

        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: t(s, self._lang)
        self.run_btn.setText(tr("Run checks"))
        self.findings_table.setHorizontalHeaderLabels(
            [
                tr("Severity"),
                tr("Rule"),
                tr("Layer"),
                tr("Feature"),
                tr("Evidence"),
                tr("Review"),
            ]
        )
        self.summary.setText(tr("Summary: pass — | fail — | manual — | not checked —"))
        self.banner.show_state(
            StateBanner.ROLE_EMPTY,
            tr("No findings yet. Double-click a finding later to zoom to the feature."),
        )


class FixStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        self._output_custom = False
        root = QVBoxLayout(self)
        self.intro = QLabel()
        self.intro.setWordWrap(True)
        root.addWidget(self.intro)
        prep = QHBoxLayout()
        self.preview_persian_btn = QPushButton(self)
        self.preview_geom_btn = QPushButton(self)
        prep.addWidget(self.preview_persian_btn)
        prep.addWidget(self.preview_geom_btn)
        root.addLayout(prep)
        self.preview_heading = QLabel()
        root.addWidget(self.preview_heading)
        self.preview_table = QTableWidget(0, 6, self)
        _ltr(self.preview_table)
        root.addWidget(self.preview_table, 1)
        out_row = QHBoxLayout()
        self.output_path = QLabel()
        self.browse_btn = QPushButton(self)
        out_row.addWidget(self.output_path, 1)
        out_row.addWidget(self.browse_btn)
        root.addLayout(out_row)
        self.confirm = QCheckBox(self)
        root.addWidget(self.confirm)
        self.apply_btn = QPushButton(self)
        root.addWidget(self.apply_btn)
        self.changelog_heading = QLabel()
        root.addWidget(self.changelog_heading)
        self.changelog = QTableWidget(0, 6, self)
        _ltr(self.changelog)
        root.addWidget(self.changelog, 1)
        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: t(s, self._lang)
        self.intro.setText(tr("Safe fixes write to a new GeoPackage only — never the source."))
        self.preview_persian_btn.setText(tr("Preview Persian cleanup"))
        self.preview_geom_btn.setText(tr("Preview makeValid for invalid geoms"))
        self.preview_heading.setText(tr("Preview (before → after)"))
        self.preview_table.setHorizontalHeaderLabels(
            [tr("Use"), tr("Layer"), tr("Feature"), tr("Field"), tr("Old"), tr("New")]
        )
        if not getattr(self, "_output_custom", False):
            self.output_path.setText(tr("Output: (choose GeoPackage path)"))
        self.browse_btn.setText(tr("Browse…"))
        self.confirm.setText(tr("I confirm apply to a COPY only"))
        self.apply_btn.setText(tr("Apply selected fixes"))
        self.changelog_heading.setText(tr("Change log"))
        self.changelog.setHorizontalHeaderLabels(
            [tr("Feature"), tr("Field"), tr("Old"), tr("New"), tr("Rule"), tr("Timestamp")]
        )
        self.banner.show_state(
            StateBanner.ROLE_INFO,
            tr("Preview fixes, confirm copy-only, then write a new GeoPackage."),
        )


class ReportStep(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.intro = QLabel()
        self.intro.setWordWrap(True)
        root.addWidget(self.intro)
        row = QHBoxLayout()
        self.refresh_btn = QPushButton(self)
        self.html_btn = QPushButton(self)
        self.csv_btn = QPushButton(self)
        self.official_btn = QPushButton(self)
        self.official_btn.setEnabled(False)
        row.addWidget(self.refresh_btn)
        row.addWidget(self.html_btn)
        row.addWidget(self.csv_btn)
        row.addWidget(self.official_btn)
        root.addLayout(row)
        self.preview = QTableWidget(0, 4, self)
        root.addWidget(self.preview, 1)
        self.banner = StateBanner(self)
        root.addWidget(self.banner)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: t(s, self._lang)
        self.intro.setText(
            tr("Checks run on your computer. This report is not an official certification.")
        )
        self.refresh_btn.setText(tr("Refresh from last check"))
        self.html_btn.setText(tr("Export HTML"))
        self.csv_btn.setText(tr("Export CSV"))
        self.official_btn.setText(tr("Official PDF/DOCX…"))
        self.official_btn.setToolTip(
            tr("FILL_IN: official sealed PDF after server pipeline + go/no-go + credits.")
        )
        self.preview.setHorizontalHeaderLabels(
            [tr("Requirement"), tr("Status"), tr("Evidence"), tr("Features")]
        )
        self.banner.show_state(
            StateBanner.ROLE_EMPTY,
            tr("Run checks first, then export free HTML/CSV."),
        )


class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        form = QFormLayout(self)
        self._form = form
        self.language = QComboBox(self)
        self.language.addItem("فارسی", "fa")
        self.language.addItem("English", "en")
        self.lang_label = QLabel()
        self.apply_lang_btn = QPushButton(self)
        self.apply_lang_btn.setIcon(icon_apply())
        lang_row = QHBoxLayout()
        lang_row.addWidget(self.language, 1)
        lang_row.addWidget(self.apply_lang_btn)
        form.addRow(self.lang_label, lang_row)

        self.ai_heading = QLabel()
        form.addRow(self.ai_heading)
        self.ai_base_url = QLineEdit(self)
        self.ai_base_url.setPlaceholderText("https://api.example.com/v1")
        _ltr(self.ai_base_url)
        self.base_url_label = QLabel()
        form.addRow(self.base_url_label, self.ai_base_url)
        self.ai_model = QLineEdit(self)
        self.ai_model.setPlaceholderText("gpt-4o-mini / llama3 / …")
        _ltr(self.ai_model)
        self.model_label = QLabel()
        form.addRow(self.model_label, self.ai_model)
        key_row = QHBoxLayout()
        self.store_key_btn = QPushButton(self)
        self.save_ai_btn = QPushButton(self)
        key_row.addWidget(self.store_key_btn)
        key_row.addWidget(self.save_ai_btn)
        form.addRow(key_row)
        self.ai_note = QLabel()
        self.ai_note.setWordWrap(True)
        form.addRow(self.ai_note)

        self.api_heading = QLabel()
        form.addRow(self.api_heading)
        self.api_base_url = QLineEdit(self)
        self.api_base_url.setPlaceholderText("https://FILL_IN_DOMAIN.ir/api/v1")
        _ltr(self.api_base_url)
        self.api_url_label = QLabel()
        form.addRow(self.api_url_label, self.api_base_url)
        self.save_api_btn = QPushButton(self)
        form.addRow(self.save_api_btn)
        self.api_note = QLabel()
        self.api_note.setWordWrap(True)
        form.addRow(self.api_note)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: t(s, self._lang)
        self.lang_label.setText(tr("Interface language"))
        self.apply_lang_btn.setText(tr("Apply language"))
        self.ai_heading.setText(tr("AI provider (your own / local OpenAI-compatible API)"))
        self.base_url_label.setText(tr("Base URL"))
        self.model_label.setText(tr("Model"))
        self.store_key_btn.setText(tr("Store API key in QgsAuthManager…"))
        self.save_ai_btn.setText(tr("Save AI settings"))
        self.ai_note.setText(
            tr(
                "API keys use QgsAuthManager — never plain settings, projects, logs, or reports. "
                "Specification text may be confidential; consent is required before send."
            )
        )
        self.api_heading.setText(tr("GeoDoctor cloud API (optional paid features)"))
        self.api_url_label.setText(tr("API base URL"))
        self.save_api_btn.setText(tr("Save API URL"))
        self.api_note.setText(
            tr(
                "FILL_IN: after purchasing the domain and deploying the private server, "
                "set the HTTPS API base here. Tokens use QgsAuthManager."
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
        row = QHBoxLayout()
        self.login_btn = QPushButton(self)
        self.refresh_btn = QPushButton(self)
        self.logout_btn = QPushButton(self)
        row.addWidget(self.login_btn)
        row.addWidget(self.refresh_btn)
        row.addWidget(self.logout_btn)
        root.addLayout(row)
        self.fill_in = QLabel()
        self.fill_in.setWordWrap(True)
        root.addWidget(self.fill_in)
        root.addStretch(1)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: t(s, self._lang)
        self.intro.setText(tr("Sign-in uses a one-time device code in your browser."))
        self.status_label.setText(tr("Not signed in. Offline free features need no account."))
        self.balance_label.setText(tr("Credits balance: —"))
        self.login_btn.setText(tr("Sign in with device code…"))
        self.refresh_btn.setText(tr("Refresh balance"))
        self.logout_btn.setText(tr("Sign out"))
        self.fill_in.setText(
            tr(
                "FILL_IN: set API base URL in Settings to https://YOUR_DOMAIN/api/v1 "
                "after the domain is live. Production payment stays server-gated."
            )
        )


class HelpPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._lang = resolve_ui_language()
        root = QVBoxLayout(self)
        self.body = QLabel()
        self.body.setWordWrap(True)
        self.body.setTextFormat(Qt.RichText)
        root.addWidget(self.body)
        root.addStretch(1)
        self.retranslate_ui(self._lang)

    def retranslate_ui(self, language: Optional[str] = None) -> None:
        self._lang = language or resolve_ui_language()
        self.body.setText(
            t(
                "<h3>GeoDoctor AI</h3>"
                "<p>Check spatial data against a client specification before delivery.</p>"
                "<p><b>Flow:</b> Data → Rules → Check → Fix → Report</p>"
                "<p>Works fully offline with manual rules. AI extraction and paid official reports are optional.</p>"
                "<p>Never modifies your source dataset. Fixes write to a new GeoPackage.</p>"
                "<p>Specification text may be confidential — consent is required before any network send.</p>",
                self._lang,
            )
        )
