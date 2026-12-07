# -*- coding: utf-8 -*-
"""Main GeoDoctor dock widget with step flow and bilingual chrome."""

from __future__ import annotations

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QStackedWidget,
    QTabWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from qgis.gui import QgsDockWidget

from ..core.i18n import normalize_language, resolve_ui_language, t
from .icons import icon_account, icon_back, icon_help, icon_settings
from .steps import (
    AccountPage,
    CheckStep,
    DataStep,
    FixStep,
    HelpPage,
    ReportStep,
    RulesStep,
    SettingsPage,
)


class GeoDoctorDock(QgsDockWidget):
    """Step-by-step dock: Data → Rules → Check → Fix → Report."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("GeoDoctorDock")
        self._language = resolve_ui_language()
        # Callable[[str], None] — avoid pyqtSignal on QgsDockWidget (breaks Plugin Reloader)
        self.on_language_change = None

        container = QWidget(self)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        header = QHBoxLayout()
        header.setSpacing(4)

        self.back_btn = QToolButton(self)
        self.back_btn.setIcon(icon_back())
        self.back_btn.setAutoRaise(True)
        self.back_btn.setVisible(False)
        self.back_btn.clicked.connect(self.show_workflow)
        header.addWidget(self.back_btn)

        self.title_label = QLabel()
        self.title_label.setStyleSheet("font-weight: 600; font-size: 14px;")
        header.addWidget(self.title_label, 1)

        self.lang_fa_btn = QToolButton(self)
        self.lang_en_btn = QToolButton(self)
        self.lang_fa_btn.setCheckable(True)
        self.lang_en_btn.setCheckable(True)
        self.lang_fa_btn.setAutoRaise(True)
        self.lang_en_btn.setAutoRaise(True)
        self.lang_fa_btn.setText("فا")
        self.lang_en_btn.setText("EN")
        self._lang_group = QButtonGroup(self)
        self._lang_group.setExclusive(True)
        self._lang_group.addButton(self.lang_fa_btn)
        self._lang_group.addButton(self.lang_en_btn)
        self.lang_fa_btn.clicked.connect(lambda: self._request_language("fa"))
        self.lang_en_btn.clicked.connect(lambda: self._request_language("en"))
        header.addWidget(self.lang_fa_btn)
        header.addWidget(self.lang_en_btn)

        self.settings_btn = QToolButton(self)
        self.settings_btn.setIcon(icon_settings())
        self.settings_btn.setAutoRaise(True)
        self.account_btn = QToolButton(self)
        self.account_btn.setIcon(icon_account())
        self.account_btn.setAutoRaise(True)
        self.help_btn = QToolButton(self)
        self.help_btn.setIcon(icon_help())
        self.help_btn.setAutoRaise(True)
        header.addWidget(self.settings_btn)
        header.addWidget(self.account_btn)
        header.addWidget(self.help_btn)
        layout.addLayout(header)

        self.tabs = QTabWidget(container)
        self.tabs.setDocumentMode(True)
        self.data_step = DataStep(self.tabs)
        self.rules_step = RulesStep(self.tabs)
        self.check_step = CheckStep(self.tabs)
        self.fix_step = FixStep(self.tabs)
        self.report_step = ReportStep(self.tabs)
        self.tabs.addTab(self.data_step, "")
        self.tabs.addTab(self.rules_step, "")
        self.tabs.addTab(self.check_step, "")
        self.tabs.addTab(self.fix_step, "")
        self.tabs.addTab(self.report_step, "")

        self.extra_stack = QStackedWidget(container)
        self.settings_page = SettingsPage(self.extra_stack)
        self.account_page = AccountPage(self.extra_stack)
        self.help_page = HelpPage(self.extra_stack)
        self.extra_stack.addWidget(self.settings_page)
        self.extra_stack.addWidget(self.account_page)
        self.extra_stack.addWidget(self.help_page)

        self.body_stack = QStackedWidget(container)
        self.body_stack.addWidget(self.tabs)
        self.body_stack.addWidget(self.extra_stack)
        layout.addWidget(self.body_stack, 1)

        footer = QHBoxLayout()
        self.progress = QProgressBar(container)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.cancel_btn = QPushButton(container)
        self.cancel_btn.setEnabled(False)
        footer.addWidget(self.progress, 1)
        footer.addWidget(self.cancel_btn)
        layout.addLayout(footer)

        self.setWidget(container)

        self.settings_btn.clicked.connect(lambda: self._show_extra(0))
        self.account_btn.clicked.connect(lambda: self._show_extra(1))
        self.help_btn.clicked.connect(lambda: self._show_extra(2))
        self.tabs.currentChanged.connect(lambda _i: self.show_workflow())
        self.settings_page.language.currentIndexChanged.connect(self._on_language_combo)
        self.settings_page.apply_lang_btn.clicked.connect(self._apply_language_from_settings)

        self.retranslate_ui()

    def tr(self, message: str) -> str:
        # Dock chrome uses catalog-aware t() for live bilingual updates.
        return t(message, self._language)

    def _request_language(self, language: str) -> None:
        lang = normalize_language(language)
        if not lang or lang == self._language:
            self._sync_lang_buttons()
            return
        if callable(self.on_language_change):
            self.on_language_change(lang)

    def _on_language_combo(self, _index: int) -> None:
        # Combo alone does not apply — user must press Apply (precise + no accidental switch).
        return

    def _apply_language_from_settings(self) -> None:
        lang = normalize_language(self.settings_page.language.currentData())
        if lang and callable(self.on_language_change):
            self.on_language_change(lang)

    def _show_extra(self, index: int) -> None:
        self.extra_stack.setCurrentIndex(index)
        self.body_stack.setCurrentIndex(1)
        self.back_btn.setVisible(True)
        self._refresh_chrome_titles()

    def show_workflow(self) -> None:
        self.body_stack.setCurrentIndex(0)
        self.back_btn.setVisible(False)
        self._refresh_chrome_titles()

    def _sync_lang_buttons(self) -> None:
        self.lang_fa_btn.blockSignals(True)
        self.lang_en_btn.blockSignals(True)
        self.lang_fa_btn.setChecked(self._language == "fa")
        self.lang_en_btn.setChecked(self._language == "en")
        self.lang_fa_btn.blockSignals(False)
        self.lang_en_btn.blockSignals(False)

    def _refresh_chrome_titles(self) -> None:
        if self.body_stack.currentIndex() == 1:
            page = self.extra_stack.currentIndex()
            if page == 0:
                self.title_label.setText(self.tr("Settings"))
            elif page == 1:
                self.title_label.setText(self.tr("Account"))
            else:
                self.title_label.setText(self.tr("Help"))
        else:
            self.title_label.setText(self.tr("GeoDoctor AI"))

    def set_language(self, language: str) -> None:
        lang = normalize_language(language)
        if not lang:
            return
        self._language = lang
        self.set_language_combo(lang)
        self._sync_lang_buttons()
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.setWindowTitle(self.tr("GeoDoctor AI"))
        self.back_btn.setToolTip(self.tr("Back to workflow"))
        self.back_btn.setText(self.tr("Back"))
        self.settings_btn.setToolTip(self.tr("Settings"))
        self.account_btn.setToolTip(self.tr("Account"))
        self.help_btn.setToolTip(self.tr("Help"))
        self.lang_fa_btn.setToolTip(self.tr("Persian (فارسی)"))
        self.lang_en_btn.setToolTip(self.tr("English"))
        self.cancel_btn.setText(self.tr("Cancel"))
        self.progress.setFormat(self.tr("Idle"))
        self.tabs.setTabText(0, self.tr("Data"))
        self.tabs.setTabText(1, self.tr("Rules"))
        self.tabs.setTabText(2, self.tr("Check"))
        self.tabs.setTabText(3, self.tr("Fix"))
        self.tabs.setTabText(4, self.tr("Report"))
        self._refresh_chrome_titles()
        self._sync_lang_buttons()

        for page in (
            self.data_step,
            self.rules_step,
            self.check_step,
            self.fix_step,
            self.report_step,
            self.settings_page,
            self.account_page,
            self.help_page,
        ):
            if hasattr(page, "retranslate_ui"):
                page.retranslate_ui(self._language)

    def set_layout_direction_for_language(self, language: str) -> None:
        direction = Qt.RightToLeft if language == "fa" else Qt.LeftToRight
        self.setLayoutDirection(direction)
        widget = self.widget()
        if widget is not None:
            widget.setLayoutDirection(direction)

    def set_language_combo(self, language: str) -> None:
        combo = self.settings_page.language
        for i in range(combo.count()):
            if combo.itemData(i) == language:
                combo.blockSignals(True)
                combo.setCurrentIndex(i)
                combo.blockSignals(False)
                break

    def refresh_project_layers(self, layer_labels) -> None:
        """Populate Data step list with (display, layer_id) pairs."""
        listing = self.data_step.layer_list
        listing.clear()
        for label, layer_id in layer_labels:
            listing.addItem(label)
            listing.item(listing.count() - 1).setData(Qt.UserRole, layer_id)
