# -*- coding: utf-8 -*-
"""Main GeoDoctor dock widget with step flow and bilingual chrome."""

from __future__ import annotations

from qgis.PyQt.QtCore import QRect, QSize, Qt
from qgis.PyQt.QtWidgets import (
    QApplication,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from qgis.gui import QgsDockWidget

from ..core.i18n import normalize_language, resolve_ui_language, t
from .icons import (
    icon_account,
    icon_back,
    icon_flag_gb,
    icon_flag_ir,
    icon_help,
    icon_settings,
)
from .locale_layout import apply_locale_layout, mark_ltr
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
from .widgets import StatusStrip, WorkflowStepper


class GeoDoctorDock(QgsDockWidget):
    """Step-by-step dock: Data → Rules → Check → Fix → Report."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("GeoDoctorDock")
        self._language = resolve_ui_language()
        self.on_language_change = None
        self.on_step_request = None
        self.setMinimumWidth(320)
        self.setMinimumHeight(400)

        container = QWidget(self)
        container.setObjectName("GeoDoctorDockContents")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(4)

        header = QHBoxLayout()
        header.setSpacing(4)

        self.back_btn = QToolButton(self)
        self.back_btn.setAutoRaise(True)
        # Icon-only: text beside title caused "بازگشت تنظیمات" collision in FA.
        self.back_btn.setToolButtonStyle(Qt.ToolButtonIconOnly)
        self.back_btn.setVisible(False)
        self.back_btn.clicked.connect(self.show_workflow)
        header.addWidget(self.back_btn)
        self._refresh_back_icon()

        self.title_label = QLabel()
        self.title_label.setStyleSheet("font-weight: 600;")
        header.addWidget(self.title_label, 1)

        # Compact language switch (flags) — immediate apply; Settings combo stays in sync.
        self.lang_switch = QFrame(self)
        self.lang_switch.setObjectName("geodoctorLangSwitch")
        mark_ltr(self.lang_switch)
        lang_row = QHBoxLayout(self.lang_switch)
        lang_row.setContentsMargins(2, 0, 2, 0)
        lang_row.setSpacing(2)
        self.lang_fa_btn = QToolButton(self.lang_switch)
        self.lang_en_btn = QToolButton(self.lang_switch)
        for btn, icon in (
            (self.lang_fa_btn, icon_flag_ir()),
            (self.lang_en_btn, icon_flag_gb()),
        ):
            btn.setIcon(icon)
            btn.setText("")
            btn.setCheckable(True)
            btn.setAutoRaise(True)
            btn.setToolButtonStyle(Qt.ToolButtonIconOnly)
            btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            btn.setFixedSize(24, 20)
            btn.setIconSize(QSize(16, 10))
            lang_row.addWidget(btn)
        self._lang_group = QButtonGroup(self)
        self._lang_group.setExclusive(True)
        self._lang_group.addButton(self.lang_fa_btn)
        self._lang_group.addButton(self.lang_en_btn)
        self.lang_fa_btn.clicked.connect(lambda: self._request_language("fa"))
        self.lang_en_btn.clicked.connect(lambda: self._request_language("en"))
        header.addWidget(self.lang_switch)

        self.help_btn = QToolButton(self)
        self.help_btn.setIcon(icon_help())
        self.help_btn.setAutoRaise(True)
        self.account_btn = QToolButton(self)
        self.account_btn.setIcon(icon_account())
        self.account_btn.setAutoRaise(True)
        self.settings_btn = QToolButton(self)
        self.settings_btn.setIcon(icon_settings())
        self.settings_btn.setAutoRaise(True)
        header.addWidget(self.help_btn)
        header.addWidget(self.account_btn)
        header.addWidget(self.settings_btn)
        layout.addLayout(header)

        self.stepper = WorkflowStepper(container)
        layout.addWidget(self.stepper)

        self.data_step = DataStep(container)
        self.rules_step = RulesStep(container)
        self.check_step = CheckStep(container)
        self.fix_step = FixStep(container)
        self.report_step = ReportStep(container)

        self.tabs = QStackedWidget(container)
        self.tabs.addWidget(self.data_step)
        self.tabs.addWidget(self.rules_step)
        self.tabs.addWidget(self.check_step)
        self.tabs.addWidget(self.fix_step)
        self.tabs.addWidget(self.report_step)

        self.extra_stack = QStackedWidget(container)
        self.settings_page = SettingsPage(self.extra_stack)
        self.account_page = AccountPage(self.extra_stack)
        self.help_page = HelpPage(self.extra_stack)
        self.extra_stack.addWidget(self.settings_page)
        self.extra_stack.addWidget(self.account_page)
        self.extra_stack.addWidget(self.help_page)

        self.body_stack = QStackedWidget(container)
        self.body_stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.body_stack.addWidget(self.tabs)
        self.body_stack.addWidget(self.extra_stack)
        layout.addWidget(self.body_stack, 1)

        self.status_strip = StatusStrip(container)
        self.status_strip.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        layout.addWidget(self.status_strip)

        # Compatibility aliases used by older controller snippets
        self.progress = self.status_strip.progress
        self.cancel_btn = self.status_strip.cancel_btn

        self.setWidget(container)

        self.settings_btn.clicked.connect(lambda: self._show_extra(0))
        self.account_btn.clicked.connect(lambda: self._show_extra(1))
        self.help_btn.clicked.connect(lambda: self._show_extra(2))
        self.stepper.stepActivated.connect(self._on_stepper)
        self.settings_page.language.currentIndexChanged.connect(self._on_language_combo)
        self.settings_page.apply_lang_btn.clicked.connect(self._apply_language_from_settings)
        self.topLevelChanged.connect(lambda _floating: self.ensure_visible_on_screen())
        self.visibilityChanged.connect(self._on_visibility_changed)

        self.retranslate_ui()

    def tr(self, message: str) -> str:
        return t(message, self._language)

    def _request_language(self, language: str) -> None:
        lang = normalize_language(language)
        if not lang:
            self._sync_lang_buttons()
            return
        if lang == self._language:
            self._sync_lang_buttons()
            return
        if callable(self.on_language_change):
            self.on_language_change(lang)
        else:
            self.set_language(lang)

    def _sync_lang_buttons(self) -> None:
        self.lang_fa_btn.blockSignals(True)
        self.lang_en_btn.blockSignals(True)
        self.lang_fa_btn.setChecked(self._language == "fa")
        self.lang_en_btn.setChecked(self._language == "en")
        self.lang_fa_btn.blockSignals(False)
        self.lang_en_btn.blockSignals(False)

    def _on_language_combo(self, _index: int) -> None:
        # Combo alone does not apply — use Apply or the header switch.
        return

    def _apply_language_from_settings(self) -> None:
        lang = normalize_language(self.settings_page.language.currentData())
        if lang and callable(self.on_language_change):
            self.on_language_change(lang)
        elif lang:
            self.set_language(lang)

    def _on_stepper(self, index: int) -> None:
        if callable(self.on_step_request):
            self.on_step_request(index)
            return
        self.show_workflow()
        self.tabs.setCurrentIndex(index)

    def _on_visibility_changed(self, visible: bool) -> None:
        if visible:
            self.ensure_visible_on_screen()

    def ensure_visible_on_screen(self) -> None:
        """Keep floating dock inside the usable screen (above the Windows taskbar)."""
        if not self.isVisible():
            return
        app = QApplication.instance()
        if app is None:
            return

        # Prefer the screen under the dock / main window.
        center = self.mapToGlobal(self.rect().center())
        screen = app.screenAt(center)
        if screen is None and self.parentWidget() is not None:
            parent_center = self.parentWidget().mapToGlobal(
                self.parentWidget().rect().center()
            )
            screen = app.screenAt(parent_center)
        if screen is None:
            screen = app.primaryScreen()
        if screen is None:
            return

        avail = screen.availableGeometry()
        # Docked panels are managed by QGIS; only clamp floating windows.
        if not self.isFloating():
            # Still avoid absurd heights when the dock is tall on short screens.
            if self.height() > avail.height():
                self.setMaximumHeight(max(320, avail.height() - 8))
            return

        frame = self.frameGeometry() if hasattr(self, "frameGeometry") else self.geometry()
        geo = QRect(frame)
        if geo.width() > avail.width():
            geo.setWidth(avail.width() - 8)
        if geo.height() > avail.height():
            geo.setHeight(avail.height() - 8)
        x = min(max(geo.x(), avail.left()), avail.right() - geo.width() + 1)
        y = min(max(geo.y(), avail.top()), avail.bottom() - geo.height() + 1)
        geo.moveTo(x, y)
        self.setGeometry(geo)

    def _show_extra(self, index: int) -> None:
        self.extra_stack.setCurrentIndex(index)
        self.body_stack.setCurrentIndex(1)
        self.back_btn.setVisible(True)
        self.stepper.setVisible(False)
        self._refresh_chrome_titles()

    def show_workflow(self) -> None:
        self.body_stack.setCurrentIndex(0)
        self.back_btn.setVisible(False)
        self.stepper.setVisible(True)
        self._refresh_chrome_titles()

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

    def _refresh_back_icon(self) -> None:
        # Persian/RTL: chevron points right (= back). English/LTR: points left.
        self.back_btn.setIcon(icon_back(self._language))
        self.back_btn.setLayoutDirection(
            Qt.RightToLeft if self._language == "fa" else Qt.LeftToRight
        )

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
        self.back_btn.setText("")
        self._refresh_back_icon()
        self.settings_btn.setToolTip(self.tr("Settings"))
        self.account_btn.setToolTip(self.tr("Account"))
        self.help_btn.setToolTip(self.tr("Help"))
        self.lang_fa_btn.setToolTip(self.tr("Persian (فارسی)"))
        self.lang_en_btn.setToolTip(self.tr("English"))
        self.lang_switch.setToolTip(self.tr("Interface language"))
        self._sync_lang_buttons()
        self.status_strip.retranslate_ui(self._language)
        self.stepper.retranslate_ui(self._language)
        self._refresh_chrome_titles()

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

        # Retranslate can reset labels; re-apply FA right-align after text updates.
        self.set_layout_direction_for_language(self._language)

    def set_layout_direction_for_language(self, language: str) -> None:
        apply_locale_layout(self, language)
        widget = self.widget()
        if widget is not None:
            apply_locale_layout(widget, language)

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
        empty = listing.count() == 0
        self.data_step.empty_layers.setVisible(empty)
        self.data_step.layer_list.setVisible(not empty)
        self.set_layout_direction_for_language(self._language)
