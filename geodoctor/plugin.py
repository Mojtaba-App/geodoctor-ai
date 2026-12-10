# -*- coding: utf-8 -*-
"""QGIS plugin entry implementation for GeoDoctor AI."""

from __future__ import annotations

import os
import traceback

from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QMessageBox, QToolBar
from qgis.core import Qgis, QgsMessageLog, QgsProject, QgsSettings, QgsVectorLayer

from .core.i18n import (
    apply_ui_font,
    install_translator,
    normalize_language,
    register_bundled_fonts,
    resolve_ui_language,
    t,
    uninstall_translator,
)
from .core.settings_keys import KEY_FIRST_RUN_DONE, KEY_UI_LANGUAGE
from .ui.controller import DockController
from .ui.dock import GeoDoctorDock


class GeoDoctorPlugin:
    """Registers the dock and toolbar/menu actions."""

    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.actions = []
        self.menu = self.tr("&GeoDoctor AI")
        self.toolbar = None
        self.dock = None
        self.translator = None
        self.vazirmatn_family = None
        self.en_font_family = None
        self._language = "en"
        self.controller = None
        self._layer_added_slot = None
        self._layer_removed_slot = None

    def tr(self, message: str) -> str:
        return t(message, getattr(self, "_language", None))

    def initGui(self) -> None:
        try:
            self._init_gui_impl()
        except Exception:
            QgsMessageLog.logMessage(
                "GeoDoctor AI initGui failed:\n" + traceback.format_exc(),
                "GeoDoctor AI",
                level=Qgis.Critical,
            )
            raise

    def _init_gui_impl(self) -> None:
        self.vazirmatn_family, self.en_font_family = register_bundled_fonts()
        self._language = resolve_ui_language()
        self.translator = install_translator(self._language)

        icon_path = os.path.join(self.plugin_dir, "icon.png")
        icon = QIcon(icon_path) if os.path.exists(icon_path) else QIcon()

        self.dock = GeoDoctorDock(self.iface.mainWindow())
        self._apply_dock_font()
        self.iface.addDockWidget(Qt.RightDockWidgetArea, self.dock)
        self.dock.hide()
        self.dock.set_layout_direction_for_language(self._language)
        self.dock.set_language(self._language)
        self.dock.on_language_change = self.set_language
        self.dock.visibilityChanged.connect(self._on_dock_visibility)
        self.controller = DockController(self.iface, self.dock)

        # Reuse existing toolbar if a previous unload left one behind.
        main = self.iface.mainWindow()
        toolbar = main.findChild(QToolBar, "GeoDoctorAIToolbar") if main else None
        if toolbar is None:
            toolbar = self.iface.addToolBar("GeoDoctor AI")
            if toolbar is not None:
                toolbar.setObjectName("GeoDoctorAIToolbar")
        self.toolbar = toolbar

        open_action = QAction(icon, self.tr("Open GeoDoctor AI"), self.iface.mainWindow())
        open_action.triggered.connect(self.open_dock)
        open_action.setEnabled(True)
        if self.toolbar is not None:
            self.toolbar.addAction(open_action)
        self.iface.addPluginToMenu(self.menu, open_action)
        self.actions.append(open_action)

        self._refresh_layers()
        self._layer_added_slot = lambda _layers: self._refresh_layers()
        self._layer_removed_slot = lambda _ids: self._refresh_layers()
        QgsProject.instance().layersAdded.connect(self._layer_added_slot)
        QgsProject.instance().layersRemoved.connect(self._layer_removed_slot)

        # Defer dialog so plugin load is not blocked mid-initGui.
        QTimer.singleShot(0, self._maybe_first_run)

    def unload(self) -> None:
        try:
            if self._layer_added_slot is not None:
                QgsProject.instance().layersAdded.disconnect(self._layer_added_slot)
            if self._layer_removed_slot is not None:
                QgsProject.instance().layersRemoved.disconnect(self._layer_removed_slot)
        except Exception:
            pass
        self._layer_added_slot = None
        self._layer_removed_slot = None

        for action in self.actions:
            try:
                self.iface.removePluginMenu(self.menu, action)
            except Exception:
                pass
            if self.toolbar is not None:
                try:
                    self.toolbar.removeAction(action)
                except Exception:
                    pass
        if self.toolbar is not None:
            try:
                self.toolbar.clear()
                self.iface.mainWindow().removeToolBar(self.toolbar)
                self.toolbar.deleteLater()
            except Exception:
                pass
            self.toolbar = None
        if self.dock is not None:
            try:
                self.dock.visibilityChanged.disconnect(self._on_dock_visibility)
            except Exception:
                pass
            try:
                self.iface.removeDockWidget(self.dock)
                self.dock.deleteLater()
            except Exception:
                pass
            self.dock = None
        self.controller = None
        self.actions = []

    def open_dock(self) -> None:
        if self.dock is None:
            return
        self.dock.show()
        self.dock.raise_()
        self.dock.ensure_visible_on_screen()
        self._refresh_layers()

    def _apply_dock_font(self) -> None:
        if self.dock is None:
            return
        target = self.dock.widget() or self.dock
        apply_ui_font(
            self._language,
            self.vazirmatn_family,
            target,
            en_family=self.en_font_family,
        )
        # Keep the dock shell itself in sync for floating title chrome.
        self.dock.setFont(target.font())

    def set_language(self, language: str) -> None:
        lang = normalize_language(language)
        if not lang:
            return
        settings = QgsSettings()
        settings.setValue(KEY_UI_LANGUAGE, lang)
        self._language = lang
        uninstall_translator(self.translator)
        self.translator = install_translator(lang)
        if self.dock is not None:
            self.dock.set_layout_direction_for_language(lang)
            self.dock.set_language(lang)
            self._apply_dock_font()
            if self.controller is not None:
                try:
                    self.controller.refresh_localized_tables()
                    self.controller.refresh_account()
                except Exception:
                    pass
            self.iface.messageBar().pushMessage(
                self.tr("Language"),
                self.tr("Layout direction and labels updated."),
                level=Qgis.Success,
                duration=3,
            )

    def _on_dock_visibility(self, visible: bool) -> None:
        if visible:
            self._refresh_layers()
            if self.dock is not None:
                self.dock.ensure_visible_on_screen()

    def _refresh_layers(self) -> None:
        if self.dock is None:
            return
        labels = []
        for layer in QgsProject.instance().mapLayers().values():
            if not isinstance(layer, QgsVectorLayer):
                continue
            try:
                crs = layer.crs().authid() if layer.crs().isValid() else "undefined"
            except Exception:
                crs = "undefined"
            label = f"{layer.name()}  |  {crs}"
            labels.append((label, layer.id()))
        self.dock.refresh_project_layers(labels)

    def _maybe_first_run(self) -> None:
        try:
            settings = QgsSettings()
            already = settings.value(KEY_FIRST_RUN_DONE, False)
            if already in (True, "true", "True", 1, "1"):
                return
            settings.setValue(KEY_FIRST_RUN_DONE, True)
            QMessageBox.information(
                self.iface.mainWindow(),
                self.tr("Welcome to GeoDoctor AI"),
                self.tr(
                    "Use the dock flow: Data → Rules → Check → Fix → Report.\n"
                    "Free offline checks and reports need no account.\n"
                    "Source data is never modified; fixes write to a new GeoPackage."
                ),
            )
        except Exception:
            QgsMessageLog.logMessage(
                "GeoDoctor AI first-run dialog skipped:\n" + traceback.format_exc(),
                "GeoDoctor AI",
                level=Qgis.Info,
            )
