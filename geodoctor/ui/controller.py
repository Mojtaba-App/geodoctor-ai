# -*- coding: utf-8 -*-
"""Wire dock actions to profiling and checks (main-thread orchestration)."""

from __future__ import annotations

import dataclasses
import json
import os
import time
import uuid
from typing import Dict, List, Optional

from qgis.PyQt.QtCore import Qt, QTimer, QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import (
    QApplication,
    QFileDialog,
    QMessageBox,
    QTableWidgetItem,
)
from qgis.core import (
    Qgis,
    QgsApplication,
    QgsProject,
    QgsSettings,
    QgsVectorLayer,
    QgsWkbTypes,
)

from ..ai.auth_store import (
    api_key_storage_state,
    clear_authcfg_id,
    get_authcfg_id,
    get_session_api_key,
    load_api_key,
    remove_api_key,
    store_api_key,
)
from ..ai.errors import ProviderError
from ..ai.http_provider import UserHttpAIProvider
from ..ai.prompt import build_outbound_payload
from ..ai.url_policy import ai_host, is_localhost_endpoint, validate_ai_endpoint
from ..api.client import ApiError, GeoDoctorApiClient
from ..api.token_store import (
    clear_access_token,
    load_access_token,
    store_access_token,
    stored_token_origin,
)
from ..checks.runner import summarize_results
from ..checks.task import CheckTask, ProfileTask
from ..core.api_config import (
    LOCAL_DEV_API_BASE_URL,
    is_developer_mode,
    resolve_api_base_url,
    resolve_buy_credits_url,
    resolve_verification_url,
    validate_cloud_api_url,
)
from ..core.i18n import t
from ..core.persian import localize_ui_number
from ..core.layer_snapshot import WorkCancelled, build_layer_snapshot
from ..core.models import Finding, LayerProfile, LayerSnapshot, RuleResult
from ..core.settings_keys import (
    KEY_AI_BASE_URL,
    KEY_AI_CONSENTED_HOST,
    KEY_AI_MODEL,
    KEY_API_BASE_URL,
    KEY_DEV_MODE,
)
from ..fixes.apply_gpkg import apply_fixes_to_new_gpkg
from ..fixes.models import ChangeLogEntry, FixPreviewItem
from ..fixes.propose import propose_make_valid_fixes, propose_persian_cleanup_fixes
from ..report.builder import build_compliance_report
from ..report.csv_report import write_csv
from ..report.html_report import write_html
from ..rules.defaults import default_geometry_rules, domain_pack_rules
from ..rules.io import load_rules_file, save_rules_file
from ..rules.model import Rule
from .api_key_dialog import ACTION_REMOVE, ACTION_SAVE, ApiKeyDialog
from .bidi import isolate_ltr, ui_text
from .consent_dialog import ConsentDialog
from .dock import GeoDoctorDock
from .rule_editor_dialog import RuleEditorDialog
from .state_banner import StateBanner
from .steps import reveal_in_page
from ..core.version import PLUGIN_VERSION
from . import step_gate

DEVICE_POLL_TIMEOUT_SECONDS = 8
DEVICE_POLL_MAX_INTERVAL_SECONDS = 30
DEVICE_POLL_MAX_NETWORK_FAILURES = 3


class DockController:
    """Owns in-memory rules/findings and starts QgsTask jobs."""

    def __init__(self, iface, dock: GeoDoctorDock):
        self.iface = iface
        self.dock = dock
        self.rules: List[Rule] = []
        self.findings: List[Finding] = []
        self.rule_results: List[RuleResult] = []
        self.profiles: List[LayerProfile] = []
        self._snapshots: List[LayerSnapshot] = []
        self._active_task = None
        self.fix_previews: List[FixPreviewItem] = []
        self.changelog: List[ChangeLogEntry] = []
        self.output_gpkg_path: str = ""
        self.manual_checks: List[dict] = []
        self.last_export_path: str = ""

        # Stepper state flags
        self._data_done: bool = False
        self._check_done: bool = False
        self._fix_done: bool = False
        self._rules_changed_since_check: bool = False

        # Waiting-state context for device login (non-blocking QTimer poll)
        self._pending_user_code: str = ""
        self._pending_verification_url: str = ""
        self._device_code: str = ""
        self._device_deadline: float = 0.0
        self._device_cancel: bool = False
        self._device_net_failures: int = 0
        self._device_timer: Optional[QTimer] = None
        self._ui_locked = False
        self._snapshot_cancel = False
        self._probe_reply = None
        self._device_ui_timer: Optional[QTimer] = None

        # Stepper clicks go through gated navigation.
        dock.on_step_request = self.request_step

        # --- Data step ---
        data = dock.data_step
        data.select_all_btn.clicked.connect(lambda: data.layer_list.selectAll())
        data.select_none_btn.clicked.connect(lambda: data.layer_list.clearSelection())
        data.search.textChanged.connect(self._filter_layer_list)
        data.layer_list.itemSelectionChanged.connect(self._on_layers_selected)
        data.domain_pack.currentIndexChanged.connect(self._on_domain_pack_changed)
        data.apply_preset_btn.clicked.connect(self.apply_presets)
        data.footer.backClicked.connect(lambda: None)   # first step — back is a no-op
        data.footer.set_primary_enabled(True)
        data.footer.primaryClicked.connect(self.run_profiling)

        # --- Rules step ---
        rules = dock.rules_step
        rules.add_rule_btn.clicked.connect(self.add_rule)
        rules.edit_rule_btn.clicked.connect(self.edit_rule)
        rules.dup_rule_btn.clicked.connect(self.dup_rule)
        rules.del_rule_btn.clicked.connect(self.delete_rule)
        rules.import_btn.clicked.connect(self.import_rules)
        rules.export_btn.clicked.connect(self.export_rules)
        rules.show_payload_btn.clicked.connect(self.show_ai_payload)
        rules.extract_btn.clicked.connect(self.extract_rules_with_ai)
        rules.approve_selected_btn.clicked.connect(self.activate_selected_ai_rules)
        rules.rules_table.cellDoubleClicked.connect(self._on_rules_table_double_click)
        rules.rules_table.itemSelectionChanged.connect(self._on_rule_row_selected)
        rules.footer.backClicked.connect(lambda: self.request_step(0))
        rules.footer.primaryClicked.connect(self._continue_from_rules)

        # --- Check step ---
        check = dock.check_step
        check.footer.primaryClicked.connect(self.run_checks)
        check.footer.backClicked.connect(lambda: self.request_step(1))
        check.zoom_btn.clicked.connect(self._zoom_selected_finding)
        check.findings_table.itemSelectionChanged.connect(self._on_finding_selection)
        check.findings_table.cellDoubleClicked.connect(self.zoom_to_finding)
        check.filter_edit.textChanged.connect(self._apply_findings_filter)
        check.severity_filter.currentIndexChanged.connect(self._apply_findings_filter)

        # --- Fix step ---
        fix = dock.fix_step
        fix.preview_persian_btn.clicked.connect(self.preview_persian_fixes)
        fix.preview_geom_btn.clicked.connect(self.preview_geometry_fixes)
        fix.select_all_btn.clicked.connect(self._fix_select_all)
        fix.select_none_btn.clicked.connect(self._fix_select_none)
        fix.browse_btn.clicked.connect(self.browse_output_gpkg)
        fix.confirm.stateChanged.connect(self._update_apply_enabled)
        fix.preview_table.itemChanged.connect(self._update_fix_counts)
        fix.footer.primaryClicked.connect(self._fix_primary)
        fix.footer.backClicked.connect(lambda: self.request_step(2))

        # --- Report step ---
        report = dock.report_step
        report.refresh_btn.clicked.connect(self.refresh_report_preview)
        report.html_btn.clicked.connect(self.export_html_report)
        report.csv_btn.clicked.connect(self.export_csv_report)
        report.open_export_btn.clicked.connect(self._open_last_export)
        report.footer.primaryClicked.connect(self.export_html_report)
        report.footer.backClicked.connect(lambda: self.request_step(3))

        # --- Settings ---
        settings_page = dock.settings_page
        settings_page.save_ai_btn.clicked.connect(self.save_ai_settings)
        settings_page.store_key_btn.clicked.connect(self.store_ai_api_key)
        settings_page.test_ai_btn.clicked.connect(self.test_ai_connection)
        settings_page.save_api_btn.clicked.connect(self.save_api_settings)
        settings_page.dev_mode_cb.toggled.connect(self._on_developer_mode_toggled)
        settings_page.sync_developer_visibility(QgsSettings())
        self._load_ai_settings_into_ui()
        self._load_api_settings_into_ui()
        settings_page.ai_base_url.editingFinished.connect(self._refresh_ai_key_status)
        self._refresh_ai_key_status()

        # --- Account ---
        account = dock.account_page
        account.login_btn.clicked.connect(self.device_code_login)
        account.refresh_btn.clicked.connect(self.refresh_account)
        account.logout_btn.clicked.connect(self.account_logout)
        account.buy_btn.clicked.connect(self._open_buy_credits)
        account.copy_code_btn.clicked.connect(self._copy_user_code)
        account.open_browser_btn.clicked.connect(self._open_browser_for_code)
        account.cancel_login_btn.clicked.connect(self._cancel_device_login)
        self.refresh_account()

        # Status strip cancel
        dock.status_strip.cancelRequested.connect(self.cancel_task)

        self._update_stepper(0)
        self._refresh_nav_gates()

    # ----- translation helper -----

    def _t(self, source: str, **kwargs) -> str:
        lang = getattr(self.dock, "_language", None) or "en"
        result = t(source, lang)
        if kwargs:
            try:
                result = result.format(**kwargs)
            except (KeyError, ValueError):
                pass
        return ui_text(result, lang)

    def _digits(self, value) -> str:
        return localize_ui_number(value, self._lang())

    def _lang(self) -> str:
        return getattr(self.dock, "_language", "en") or "en"

    def _relayout(self) -> None:
        """Re-apply FA right-align after dynamic table/list updates."""
        self.dock.set_layout_direction_for_language(self._lang())

    # ----- navigation -----

    def _rules_ready(self) -> bool:
        return step_gate.rules_ready(self.rules)

    def _max_step(self) -> int:
        return step_gate.max_reachable_step(
            data_done=self._data_done,
            rules_ok=self._rules_ready(),
            check_done=self._check_done,
            rules_stale=self._rules_changed_since_check,
            fix_done=self._fix_done,
        )

    def request_step(self, index: int) -> None:
        """Open a workflow step only if prior steps are complete."""
        max_index = self._max_step()
        allowed, target = step_gate.clamp_step(index, max_index)
        if not allowed:
            reasons = {
                1: self._t("Complete Data first: select layers and run Profile & continue."),
                2: self._t("Complete Rules first: enable at least one active rule."),
                3: self._t("Complete Check first: run checks successfully."),
                4: self._t("Complete Fix first: apply selected fixes or continue without fixes."),
            }
            self._error(reasons.get(index, self._t("Complete the previous step first.")))
            target = max_index
        self._go_to_step(target)

    def _go_to_step(self, index: int) -> None:
        max_index = self._max_step()
        index = max(0, min(index, max_index))
        self.dock.show_workflow()
        changed = self.dock.tabs.currentIndex() != index
        self.dock.tabs.setCurrentIndex(index)
        self._update_stepper(index)
        self._refresh_nav_gates()
        if changed:
            self._scroll_step_to_start(index)

    def _step_page(self, index: int):
        pages = (
            self.dock.data_step,
            self.dock.rules_step,
            self.dock.check_step,
            self.dock.fix_step,
            self.dock.report_step,
        )
        if 0 <= index < len(pages):
            return pages[index]
        return None

    def _scroll_step_to_start(self, index: int) -> None:
        page = self._step_page(index)
        scroll = getattr(page, "scroll", None)
        if scroll is None:
            return
        bar = scroll.verticalScrollBar()
        QTimer.singleShot(0, lambda: bar.setValue(bar.minimum()))

    def _on_layers_selected(self) -> None:
        self._refresh_nav_gates()
        data = self.dock.data_step
        if data.layer_list.selectedItems():
            reveal_in_page(data, data.domain_pack)

    def _on_domain_pack_changed(self, _index: int) -> None:
        reveal_in_page(self.dock.data_step, self.dock.data_step.apply_preset_btn)

    def _on_rule_row_selected(self) -> None:
        rules = self.dock.rules_step
        if rules.rules_table.selectedItems():
            reveal_in_page(rules, rules.approve_selected_btn)

    def _continue_from_rules(self) -> None:
        if not self._data_done:
            self._error(self._t("Complete Data first: select layers and run Profile & continue."))
            return
        if not self._rules_ready():
            self._error(
                self._t(
                    "Enable at least one active rule before continuing to Check."
                )
            )
            return
        if not self.selected_vector_layers():
            self._error(self._t("Select one or more vector layers in the Data step."))
            return
        self._go_to_step(2)

    def _fix_primary(self) -> None:
        self._sync_preview_selection()
        selected = [f for f in self.fix_previews if f.selected]
        if selected:
            self.apply_fixes()
            return
        if not self._check_done or self._rules_changed_since_check:
            self._error(self._t("Complete Check first: run checks successfully."))
            return
        reply = QMessageBox.question(
            self.dock,
            self._t("GeoDoctor AI"),
            self._t(
                "No fixes selected. Continue to Report without writing a GeoPackage copy?"
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return
        self._fix_done = True
        self._go_to_step(4)

    # ----- stepper state management -----

    def _update_stepper(self, current: int) -> None:
        done = step_gate.done_steps(
            data_done=self._data_done,
            rules_ok=self._rules_ready(),
            check_done=self._check_done,
            rules_stale=self._rules_changed_since_check,
            fix_done=self._fix_done,
        )
        stale = step_gate.stale_steps(
            check_done=self._check_done,
            rules_stale=self._rules_changed_since_check,
        )
        blocked = step_gate.blocked_steps(self._max_step())
        self.dock.stepper.set_states(
            current, done=done, stale=stale, blocked=blocked
        )

    def _refresh_nav_gates(self) -> None:
        """Enable/disable primary actions from current completion state."""
        data = self.dock.data_step
        has_layers = bool(self.selected_vector_layers())
        data.footer.set_primary_enabled(
            has_layers,
            self._t("Select one or more vector layers in the Data step."),
        )
        rules = self.dock.rules_step
        rules_ok = self._rules_ready() and self._data_done and has_layers
        rules.footer.set_primary_enabled(
            rules_ok,
            self._t("Enable at least one active rule before continuing to Check."),
        )
        check = self.dock.check_step
        check.footer.set_primary_enabled(
            self._data_done and rules_ok,
            self._t("Complete Data and Rules before running checks."),
        )
        # Keep Fix apply gate from existing confirm/path logic.
        self._update_apply_enabled()
        current = self.dock.tabs.currentIndex()
        self._update_stepper(current)

    def _mark_rules_changed(self) -> None:
        """Call after any rule list mutation to stale check/fix/report steps."""
        self._rules_changed_since_check = True
        self._fix_done = False
        self._refresh_nav_gates()

    # ----- layer list filter -----

    def _filter_layer_list(self, text: str) -> None:
        listing = self.dock.data_step.layer_list
        needle = text.strip().lower()
        for i in range(listing.count()):
            item = listing.item(i)
            if item is not None:
                item.setHidden(bool(needle) and needle not in item.text().lower())

    # ----- selection helpers -----

    def selected_vector_layers(self) -> List[QgsVectorLayer]:
        listing = self.dock.data_step.layer_list
        layers: List[QgsVectorLayer] = []
        for item in listing.selectedItems():
            layer_id = item.data(Qt.UserRole)
            layer = QgsProject.instance().mapLayer(layer_id)
            if isinstance(layer, QgsVectorLayer) and layer.isValid():
                layers.append(layer)
        return layers

    def _build_snapshots(self) -> List[LayerSnapshot]:
        layers = self.selected_vector_layers()
        if not layers:
            raise ValueError(self._t("Select one or more vector layers in the Data step."))
        counts = [int(layer.featureCount()) for layer in layers]
        heavy = any(count < 0 or count >= 2000 for count in counts)
        known = sum(count for count in counts if count > 0)
        if heavy:
            self._snapshot_cancel = False
            self._set_busy(
                True,
                self._t("Reading layers…"),
                indeterminate=any(count < 0 for count in counts) or known <= 0,
            )
            QApplication.processEvents()
        snapshots: List[LayerSnapshot] = []
        done_base = 0
        for layer, count in zip(layers, counts):
            layer_name = layer.name()

            def on_progress(done: int, _total, base=done_base, name=layer_name) -> None:
                if not heavy:
                    return
                if known > 0:
                    self.dock.status_strip.set_progress(
                        int((base + done) * 100 / known),
                        self._t("Reading {layer}…").format(layer=name),
                    )
                QApplication.processEvents()

            snapshots.append(
                build_layer_snapshot(
                    layer,
                    on_progress=on_progress if heavy else None,
                    should_cancel=lambda: self._snapshot_cancel,
                )
            )
            if count > 0:
                done_base += count
        return snapshots

    # ----- rules -----

    def apply_presets(self) -> None:
        layers = self.selected_vector_layers()
        if not layers:
            self._error(self._t("Select vector layers first."))
            return
        if not self._data_done:
            self._error(
                self._t("Complete Data first: select layers and run Profile & continue.")
            )
            return
        pack = self.dock.data_step.domain_pack.currentData() or "custom"
        new_rules: List[Rule] = []
        for layer in layers:
            geom = QgsWkbTypes.geometryType(layer.wkbType())
            is_polygon = geom == QgsWkbTypes.PolygonGeometry
            is_line = geom == QgsWkbTypes.LineGeometry
            if pack == "custom":
                new_rules.extend(
                    default_geometry_rules(layer.name(), is_polygon, is_line)
                )
            else:
                new_rules.extend(
                    domain_pack_rules(pack, layer.name(), is_polygon, is_line)
                )
        self.rules = new_rules
        self._render_rules()
        self._mark_rules_changed()
        self._go_to_step(1)
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t(
                "Presets loaded. Inactive rules stay off until you enable them. "
                "Attribute presets need matching field names."
            ),
        )

    def add_rule(self) -> None:
        dlg = RuleEditorDialog(self.dock, language=self._lang())
        if dlg.exec_() == dlg.Accepted and dlg.result_rule:
            self.rules.append(dlg.result_rule)
            self._render_rules()
            self._mark_rules_changed()

    def edit_rule(self) -> None:
        rule = self._selected_rule()
        if rule is None:
            self._error(self._t("Select a rule row first."))
            return
        dlg = RuleEditorDialog(self.dock, rule=rule, language=self._lang())
        if dlg.exec_() == dlg.Accepted and dlg.result_rule:
            for i, r in enumerate(self.rules):
                if r.id == rule.id:
                    self.rules[i] = dlg.result_rule
                    break
            self._render_rules()
            self._mark_rules_changed()

    def dup_rule(self) -> None:
        rule = self._selected_rule()
        if rule is None:
            self._error(self._t("Select a rule row first."))
            return
        new_rule = dataclasses.replace(rule, id=f"dup-{uuid.uuid4().hex[:8]}")
        self.rules.append(new_rule)
        self._render_rules()
        self._mark_rules_changed()

    def delete_rule(self) -> None:
        rule = self._selected_rule()
        if rule is None:
            self._error(self._t("Select a rule row first."))
            return
        self.rules = [r for r in self.rules if r.id != rule.id]
        self._render_rules()
        self._mark_rules_changed()

    def import_rules(self) -> None:
        path, _filter = QFileDialog.getOpenFileName(
            self.dock, self._t("Import rule set"), "", "JSON (*.json)"
        )
        if not path:
            return
        try:
            loaded_rules, loaded_manual = load_rules_file(path)
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        # Merge by id — imported rules overwrite existing ones with the same id
        merged: Dict[str, Rule] = {r.id: r for r in self.rules}
        for rule in loaded_rules:
            merged[rule.id] = rule
        self.rules = list(merged.values())
        # Merge manual checks
        combined = {m["id"]: m for m in self.manual_checks}
        combined.update({m["id"]: m for m in loaded_manual})
        self.manual_checks = list(combined.values())
        self._render_rules()
        self._mark_rules_changed()
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t("Imported {n} rules from {f}.").format(
                n=len(loaded_rules), f=os.path.basename(path)
            ),
        )

    def export_rules(self) -> None:
        path, _filter = QFileDialog.getSaveFileName(
            self.dock, self._t("Export rule set"), "", "JSON (*.json)"
        )
        if not path:
            return
        if not path.lower().endswith(".json"):
            path += ".json"
        pack = self.dock.data_step.domain_pack.currentData() or "custom"
        try:
            save_rules_file(path, self.rules, self.manual_checks, domain_pack=pack)
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t("Exported {n} rules to {f}.").format(
                n=len(self.rules), f=os.path.basename(path)
            ),
        )

    def _selected_rule(self) -> Optional[Rule]:
        table = self.dock.rules_step.rules_table
        rows = {idx.row() for idx in table.selectedIndexes()}
        if not rows:
            return None
        row = min(rows)
        item = table.item(row, 0)
        if item is None:
            return None
        rule_id = item.data(Qt.UserRole)
        return next((r for r in self.rules if r.id == rule_id), None)

    def add_default_rules(self) -> None:
        """Add default geometry rules for selected layers (kept for backward compat)."""
        layers = self.selected_vector_layers()
        if not layers:
            self._error(self._t("Select vector layers first."))
            return
        for layer in layers:
            snap = build_layer_snapshot(layer)
            self.rules.extend(
                default_geometry_rules(layer.name(), snap.is_polygon, snap.is_line)
            )
        unique: Dict[str, Rule] = {r.id: r for r in self.rules}
        self.rules = list(unique.values())
        self._render_rules()
        self._mark_rules_changed()

    def _render_rules(self) -> None:
        """Render self.rules into the 7-column rules table."""
        table = self.dock.rules_step.rules_table
        table.setRowCount(0)
        for rule in self.rules:
            row = table.rowCount()
            table.insertRow(row)
            active_item = QTableWidgetItem(
                self._t("yes") if rule.active else self._t("no")
            )
            active_item.setData(Qt.UserRole, rule.id)
            table.setItem(row, 0, active_item)
            table.setItem(row, 1, QTableWidgetItem(self._t(rule.type)))
            table.setItem(row, 2, QTableWidgetItem(self._ltr_token(rule.target_layer or "*")))
            # Short JSON for parameters column (col 3). Values stay machine codes.
            params_text = json.dumps(rule.parameters or {}, ensure_ascii=False)
            if len(params_text) > 60:
                params_text = params_text[:57] + "…"
            table.setItem(row, 3, QTableWidgetItem(self._ltr_token(params_text)))
            table.setItem(row, 4, QTableWidgetItem(self._t(rule.severity)))
            table.setItem(row, 5, QTableWidgetItem(self._t(rule.origin)))
            table.setItem(row, 6, QTableWidgetItem(self._t(rule.source_clause) if rule.source_clause else ""))
        # Manual checks list
        manual_lines = [
            "- {id}: {clause} ({note})".format(
                id=item.get("id") or "",
                clause=self._t(item.get("source_clause") or ""),
                note=item.get("note") or "",
            )
            for item in self.manual_checks
        ]
        self.dock.rules_step.manual_list.setPlainText("\n".join(manual_lines))
        self._relayout()
        self._refresh_nav_gates()

    def refresh_localized_tables(self) -> None:
        """Redraw tables after a language change so codes show in the active language."""
        self._render_rules()
        self._render_findings()
        if self.rule_results:
            self.refresh_report_preview()

    def _ltr_token(self, text: str) -> str:
        """Keep Latin codes and JSON in order inside a Persian table."""
        if self._lang() != "fa" or not text:
            return text
        if any("\u0600" <= ch <= "\u06FF" for ch in text):
            return text
        return isolate_ltr(text)

    def _on_rules_table_double_click(self, row: int, column: int) -> None:
        """Col 0 double-click toggles active; any other column opens edit dialog."""
        if column == 0:
            self.toggle_rule_active(row, column)
        else:
            item = self.dock.rules_step.rules_table.item(row, 0)
            if item is None:
                return
            rule_id = item.data(Qt.UserRole)
            rule = next((r for r in self.rules if r.id == rule_id), None)
            if rule is None:
                return
            dlg = RuleEditorDialog(self.dock, rule=rule, language=self._lang())
            if dlg.exec_() == dlg.Accepted and dlg.result_rule:
                for i, r in enumerate(self.rules):
                    if r.id == rule_id:
                        self.rules[i] = dlg.result_rule
                        break
                self._render_rules()
                self._mark_rules_changed()

    def toggle_rule_active(self, row: int, column: int) -> None:
        if column != 0:
            return
        item = self.dock.rules_step.rules_table.item(row, 0)
        if item is None:
            return
        rule_id = item.data(Qt.UserRole)
        for rule in self.rules:
            if rule.id == rule_id:
                rule.active = not rule.active
                break
        self._render_rules()
        self._mark_rules_changed()

    def activate_selected_ai_rules(self) -> None:
        table = self.dock.rules_step.rules_table
        rows = {idx.row() for idx in table.selectedIndexes()}
        if not rows:
            self._error(self._t("Select AI-proposed rule rows first (then Activate)."))
            return
        changed = 0
        for row in rows:
            item = table.item(row, 0)
            if item is None:
                continue
            rule_id = item.data(Qt.UserRole)
            for rule in self.rules:
                if rule.id == rule_id and rule.origin == "ai_proposed" and not rule.active:
                    rule.active = True
                    changed += 1
        self._render_rules()
        self._mark_rules_changed()
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t("Activated {n} AI-proposed rules.").format(n=changed),
        )

    def _selected_field_schema(self) -> List[Dict[str, str]]:
        snapshots = self._snapshots or self._build_snapshots()
        self._snapshots = snapshots
        fields: List[Dict[str, str]] = []
        seen = set()
        for snap in snapshots:
            for field in snap.fields:
                key = (snap.layer_name, field.name)
                if key in seen:
                    continue
                seen.add(key)
                fields.append(
                    {
                        "layer": snap.layer_name,
                        "name": field.name,
                        "type": field.type_name,
                    }
                )
        return fields

    # ----- AI settings -----

    def _ai_settings(self) -> tuple:
        settings = QgsSettings()
        base = str(settings.value(KEY_AI_BASE_URL, "") or "").strip()
        model = str(settings.value(KEY_AI_MODEL, "") or "").strip()
        return base, model

    def _load_ai_settings_into_ui(self) -> None:
        base, model = self._ai_settings()
        self.dock.settings_page.ai_base_url.setText(base)
        self.dock.settings_page.ai_model.setText(model)

    # ----- API helpers -----

    def _api_base_url(self) -> str:
        return resolve_api_base_url(QgsSettings())

    def _api_client(self, timeout: int = 30) -> GeoDoctorApiClient:
        base = self._api_base_url()
        origin = stored_token_origin()
        token = load_access_token(required_origin=base) if base else ""
        return GeoDoctorApiClient(base, token, timeout=timeout, expected_origin=origin)

    def _load_api_settings_into_ui(self) -> None:
        raw = str(QgsSettings().value(KEY_API_BASE_URL, "") or "").strip()
        self.dock.settings_page.api_base_url.setText(raw)

    def save_api_settings(self) -> None:
        settings = QgsSettings()
        if not is_developer_mode(settings):
            self._error(self._t("Developer mode is required to override the cloud API URL."))
            return
        url = self.dock.settings_page.api_base_url.text().strip().rstrip("/")
        if not url:
            url = LOCAL_DEV_API_BASE_URL
            self.dock.settings_page.api_base_url.setText(url)
        err = validate_cloud_api_url(url)
        if err:
            self._error(err)
            return
        settings.setValue(KEY_API_BASE_URL, url)
        self.refresh_account()
        self.iface.messageBar().pushMessage(
            self._t("GeoDoctor AI"),
            self._t("API base URL saved. Tokens stay in Auth Manager."),
            level=Qgis.Info,
            duration=4,
        )

    def _on_developer_mode_toggled(self, checked: bool) -> None:
        settings = QgsSettings()
        settings.setValue(KEY_DEV_MODE, bool(checked))
        page = self.dock.settings_page
        page.dev_group.setVisible(bool(checked))
        if checked:
            current = str(settings.value(KEY_API_BASE_URL, "") or "").strip()
            if not current:
                settings.setValue(KEY_API_BASE_URL, LOCAL_DEV_API_BASE_URL)
                page.api_base_url.setText(LOCAL_DEV_API_BASE_URL)
            elif not page.api_base_url.text().strip():
                page.api_base_url.setText(current)
            self.iface.messageBar().pushMessage(
                self._t("GeoDoctor AI"),
                self._t("Local cloud API enabled. Account sign-in can use the local web server."),
                level=Qgis.Info,
                duration=5,
            )
        self.refresh_account()

    def _open_buy_credits(self) -> None:
        QDesktopServices.openUrl(QUrl(resolve_buy_credits_url(QgsSettings())))

    # ----- AI consent -----

    def _consented_host(self) -> str:
        return str(QgsSettings().value(KEY_AI_CONSENTED_HOST, "") or "").strip()

    def _save_consented_host(self, host: str) -> None:
        QgsSettings().setValue(KEY_AI_CONSENTED_HOST, host)

    # ----- AI actions -----

    def show_ai_payload(self) -> None:
        try:
            fields = self._selected_field_schema()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        spec = self.dock.rules_step.spec_edit.toPlainText()
        if not spec.strip():
            self._error(self._t("Paste a specification first."))
            return
        base, _model = self._ai_settings()
        locale = self.dock.settings_page.language.currentData() or "en"
        payload = build_outbound_payload(spec, fields, locale)
        host = ai_host(base) if base else self._t("(configure Base URL in Settings)")
        dialog = ConsentDialog(
            host,
            payload,
            self.dock,
            allow_send=False,
            language=self._lang(),
        )
        dialog.exec_()

    def extract_rules_with_ai(self) -> None:
        try:
            fields = self._selected_field_schema()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        spec = self.dock.rules_step.spec_edit.toPlainText()
        if not spec.strip():
            self._error(self._t("Paste a specification first."))
            return
        base, model = self._ai_settings()
        if not base:
            self._error(self._t("Set AI Base URL in Settings first."))
            return
        if not model:
            self._error(self._t("Set AI model name in Settings first."))
            return
        err = validate_ai_endpoint(base)
        if err:
            self._error(err)
            return
        host = ai_host(base)
        locale = self.dock.settings_page.language.currentData() or "en"
        payload = build_outbound_payload(spec, fields, locale)
        # Require (re-)consent whenever the host changes
        if host != self._consented_host():
            consent = ConsentDialog(host, payload, self.dock, language=self._lang())
            if consent.exec_() != consent.Accepted:
                self.dock.rules_step.banner.show_state(
                    StateBanner.ROLE_CANCELLED,
                    self._t("AI send cancelled — nothing left this computer."),
                )
                return
            self._save_consented_host(host)
        api_key = load_api_key()
        try:
            provider = UserHttpAIProvider(base_url=base, model=model, api_key=api_key)
        except ValueError as exc:
            self._error(str(exc))
            return
        self._ui_locked = True
        self._snapshot_cancel = False
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_LOADING,
            self._t("Calling your AI provider…"),
        )
        self._set_busy(True, self._t("Calling your AI provider…"), indeterminate=True)
        try:
            ruleset = provider.extract_rules(
                spec,
                fields,
                locale,
                is_cancelled=lambda: self._snapshot_cancel,
                on_reply=self._hold_probe,
            )
        except ProviderError as exc:
            self._unlock_ui()
            if exc.kind == "cancelled":
                self.dock.rules_step.banner.show_state(
                    StateBanner.ROLE_CANCELLED, self._t("Task cancelled.")
                )
                return
            self._error(str(exc), banner=self.dock.rules_step.banner)
            return
        except Exception as exc:  # noqa: BLE001
            self._unlock_ui()
            self._error(
                self._t("AI extraction failed: {e}").format(e=exc),
                banner=self.dock.rules_step.banner,
            )
            return
        self._unlock_ui()

        new_rules: List[Rule] = []
        for item in ruleset.get("rules") or []:
            if not isinstance(item, dict):
                continue
            rule_id = str(item.get("id") or "").strip()
            rule_type = str(item.get("type") or "").strip()
            if not rule_id or not rule_type:
                continue
            target = item.get("target") or {}
            layer = "*"
            if isinstance(target, dict):
                layer = str(target.get("layer") or "*")
            new_rules.append(
                Rule(
                    id=rule_id,
                    type=rule_type,
                    active=False,
                    severity=str(item.get("severity") or "error"),
                    target_layer=layer,
                    parameters=item.get("parameters")
                    if isinstance(item.get("parameters"), dict)
                    else {},
                    source_clause=str(item.get("source_clause") or ""),
                    origin="ai_proposed",
                )
            )
        self.manual_checks = list(ruleset.get("manual_checks") or [])
        # Merge by id — AI rules overwrite any existing rule with the same id
        merged = {r.id: r for r in self.rules}
        for rule in new_rules:
            merged[rule.id] = rule
        self.rules = list(merged.values())
        self._render_rules()
        self._mark_rules_changed()
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t(
                "AI proposed {n} inactive rules and {m} manual checks. "
                "Activate rules before Check."
            ).format(n=len(new_rules), m=len(self.manual_checks)),
        )

    # ----- task lifecycle -----

    def _set_busy(self, busy: bool, label: str = "", indeterminate: bool = False) -> None:
        if busy:
            self.dock.status_strip.set_busy(label, indeterminate=indeterminate)
        else:
            self._probe_reply = None
            self.dock.status_strip.set_idle()

    def _unlock_ui(self) -> None:
        self._ui_locked = False
        self._snapshot_cancel = False
        self._set_busy(False)

    def _hold_probe(self, reply) -> None:
        self._probe_reply = reply

    def cancel_task(self) -> None:
        self._snapshot_cancel = True
        reply = self._probe_reply
        if reply is not None:
            try:
                reply.abort()
            except RuntimeError:
                pass
        if self._active_task is not None:
            self._active_task.cancel()

    # ----- profiling -----

    def run_profiling(self) -> None:
        if self._active_task is not None or self._ui_locked:
            return
        self._ui_locked = True
        try:
            snapshots = self._build_snapshots()
        except WorkCancelled:
            self._unlock_ui()
            self.dock.data_step.banner.show_state(
                StateBanner.ROLE_CANCELLED, self._t("Task cancelled.")
            )
            return
        except Exception as exc:  # noqa: BLE001
            self._unlock_ui()
            self._error(str(exc))
            return
        self._snapshots = snapshots
        self._set_busy(True, self._t("Profiling…"))
        self.dock.data_step.banner.show_state(
            StateBanner.ROLE_LOADING, self._t("Profiling selected layers…")
        )
        task = ProfileTask(
            snapshots,
            on_completed=self._on_profile_done,
            on_failed=self._on_task_failed,
            on_canceled=self._on_task_canceled,
        )
        self._active_task = task
        task.progressChanged.connect(
            lambda p: self.dock.status_strip.set_progress(int(p))
        )
        QgsApplication.taskManager().addTask(task)

    def _on_profile_done(self, profiles: List[LayerProfile]) -> None:
        self._active_task = None
        self.profiles = profiles
        self._data_done = True
        self._unlock_ui()

        # Profile table: Layer | Geometry | CRS | Features
        table = self.dock.data_step.profile_table
        table.setRowCount(0)
        for profile in profiles:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(profile.layer_name))
            table.setItem(row, 1, QTableWidgetItem(profile.geometry_type))
            table.setItem(row, 2, QTableWidgetItem(profile.crs_authid))
            table.setItem(row, 3, QTableWidgetItem(self._digits(profile.feature_count)))

        # Fields table: Layer | Field | Type | Nulls | Distinct
        fields_table = self.dock.data_step.fields_table
        fields_table.setRowCount(0)
        for profile in profiles:
            for fs in profile.field_stats:
                frow = fields_table.rowCount()
                fields_table.insertRow(frow)
                fields_table.setItem(frow, 0, QTableWidgetItem(profile.layer_name))
                fields_table.setItem(frow, 1, QTableWidgetItem(fs.name))
                fields_table.setItem(frow, 2, QTableWidgetItem(fs.type_name))
                fields_table.setItem(frow, 3, QTableWidgetItem(self._digits(fs.null_count)))
                fields_table.setItem(frow, 4, QTableWidgetItem(self._digits(fs.distinct_count)))

        self._relayout()
        self.dock.data_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t(
                "Profiling complete. Field null/distinct stats computed in memory."
            ),
        )
        self._refresh_nav_gates()
        # Advance to rules step automatically
        self._go_to_step(1)

    # ----- checks -----

    def run_checks(self) -> None:
        if self._active_task is not None or self._ui_locked:
            return
        if not self._data_done:
            self._error(
                self._t("Complete Data first: select layers and run Profile & continue.")
            )
            return
        if not self.rules or not any(r.active for r in self.rules):
            self._error(
                self._t(
                    "No active rules. Use Data → Apply presets or Rules → Add rule first."
                )
            )
            return
        self._ui_locked = True
        try:
            snapshots = self._build_snapshots()
        except WorkCancelled:
            self._unlock_ui()
            self.dock.check_step.banner.show_state(
                StateBanner.ROLE_CANCELLED, self._t("Task cancelled.")
            )
            return
        except Exception as exc:  # noqa: BLE001
            self._unlock_ui()
            self._error(str(exc))
            return
        self._snapshots = snapshots
        self._set_busy(True, self._t("Checking…"))
        self.dock.check_step.banner.show_state(
            StateBanner.ROLE_LOADING, self._t("Running deterministic checks…")
        )
        task = CheckTask(
            snapshots,
            self.rules,
            on_completed=self._on_checks_done,
            on_failed=self._on_task_failed,
            on_canceled=self._on_task_canceled,
        )
        self._active_task = task
        task.progressChanged.connect(
            lambda p: self.dock.status_strip.set_progress(int(p))
        )
        QgsApplication.taskManager().addTask(task)

    def _on_checks_done(self, results: List[RuleResult]) -> None:
        self._active_task = None
        self.rule_results = results
        self.findings = []
        for result in results:
            self.findings.extend(result.findings)
        self._check_done = True
        self._fix_done = False
        self._rules_changed_since_check = False
        self._unlock_ui()
        self._render_findings()
        summary = {
            key: self._digits(value) for key, value in summarize_results(results).items()
        }
        self.dock.check_step.summary.setText(
            self._t(
                "Summary: pass {pass} | fail {fail} | manual {manual_check} | not checked {not_checked}"
            ).format(**summary)
        )
        self.dock.check_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t("Checks finished. Double-click a finding to zoom."),
        )
        self.refresh_report_preview()
        # Unlock Fix and move forward once checks are fresh.
        self._go_to_step(3)

    def _render_findings(self) -> None:
        table = self.dock.check_step.findings_table
        table.setRowCount(0)
        for finding in self.findings:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(self._t(finding.severity)))
            rule_name = finding.rule_type or finding.rule_id
            table.setItem(row, 1, QTableWidgetItem(self._t(rule_name) if finding.rule_type else rule_name))
            table.setItem(row, 2, QTableWidgetItem(self._ltr_token(finding.layer_name)))
            table.setItem(
                row,
                3,
                QTableWidgetItem(
                    "" if finding.feature_id is None else self._digits(finding.feature_id)
                ),
            )
            table.setItem(row, 4, QTableWidgetItem(str(finding.evidence.get("message", ""))))
            table.setItem(row, 5, QTableWidgetItem(self._t(finding.review_status)))
            table.item(row, 0).setData(Qt.UserRole, finding)
        self._relayout()

    def _apply_findings_filter(self) -> None:
        """Filter findings table rows by text and severity combo."""
        table = self.dock.check_step.findings_table
        text = self.dock.check_step.filter_edit.text().strip().lower()
        severity = self.dock.check_step.severity_filter.currentData() or ""
        for row in range(table.rowCount()):
            show = True
            if severity:
                sev_item = table.item(row, 0)
                finding = sev_item.data(Qt.UserRole) if sev_item is not None else None
                actual = finding.severity if isinstance(finding, Finding) else ""
                if actual != severity:
                    show = False
            if show and text:
                row_text = " ".join(
                    table.item(row, col).text() if table.item(row, col) else ""
                    for col in range(table.columnCount())
                ).lower()
                if text not in row_text:
                    show = False
            table.setRowHidden(row, not show)

    def _on_finding_selection(self) -> None:
        """Populate detail pane when a findings row is selected."""
        table = self.dock.check_step.findings_table
        rows = {idx.row() for idx in table.selectedIndexes()}
        if not rows:
            self.dock.check_step.detail.setPlainText("")
            return
        row = min(rows)
        item = table.item(row, 0)
        if item is None:
            return
        finding = item.data(Qt.UserRole)
        if not isinstance(finding, Finding):
            return
        lines = [
            f"rule_id: {finding.rule_id}",
            f"rule_type: {finding.rule_type}",
            f"layer: {finding.layer_name}",
            f"feature_id: {finding.feature_id}",
            f"severity: {finding.severity}",
            f"review_status: {finding.review_status}",
            "",
        ]
        for key, val in finding.evidence.items():
            lines.append(f"{key}: {val}")
        self.dock.check_step.detail.setPlainText("\n".join(lines))
        reveal_in_page(self.dock.check_step, self.dock.check_step.zoom_btn)

    def _zoom_selected_finding(self) -> None:
        """Zoom button handler — zoom to the currently selected finding."""
        table = self.dock.check_step.findings_table
        rows = {idx.row() for idx in table.selectedIndexes()}
        if not rows:
            self._error(self._t("Select a finding row first."))
            return
        self.zoom_to_finding(min(rows), 0)

    def zoom_to_finding(self, row: int, _column: int) -> None:
        item = self.dock.check_step.findings_table.item(row, 0)
        if item is None:
            return
        finding = item.data(Qt.UserRole)
        if not isinstance(finding, Finding) or finding.feature_id is None:
            return
        layer = QgsProject.instance().mapLayer(finding.layer_id)
        if not isinstance(layer, QgsVectorLayer):
            return
        layer.removeSelection()
        layer.selectByIds([int(finding.feature_id)])
        self.iface.mapCanvas().zoomToSelected(layer)
        self.iface.mapCanvas().refresh()

    def _on_task_failed(self, message: str) -> None:
        self._active_task = None
        self._unlock_ui()
        self._error(message)

    def _on_task_canceled(self) -> None:
        self._active_task = None
        self._unlock_ui()
        self.dock.check_step.banner.show_state(
            StateBanner.ROLE_CANCELLED,
            self._t("Task cancelled. Partial results were discarded."),
        )
        self.dock.data_step.banner.show_state(
            StateBanner.ROLE_CANCELLED,
            self._t("Task cancelled."),
        )

    def _error(self, message: str, banner=None) -> None:
        target = banner if banner is not None else self.dock.check_step.banner
        target.show_state(StateBanner.ROLE_ERROR, message)
        QMessageBox.warning(self.dock, self._t("GeoDoctor AI"), message)

    # ----- fixes -----

    def _ensure_snapshots(self) -> List[LayerSnapshot]:
        if self._snapshots:
            return self._snapshots
        snapshots = self._build_snapshots()
        self._snapshots = snapshots
        return snapshots

    def _fix_select_all(self) -> None:
        table = self.dock.fix_step.preview_table
        table.blockSignals(True)
        for row in range(table.rowCount()):
            item = table.item(row, 0)
            if item is not None:
                item.setCheckState(Qt.Checked)
                preview = item.data(Qt.UserRole)
                if isinstance(preview, FixPreviewItem):
                    preview.selected = True
        table.blockSignals(False)
        self._update_fix_counts()

    def _fix_select_none(self) -> None:
        table = self.dock.fix_step.preview_table
        table.blockSignals(True)
        for row in range(table.rowCount()):
            item = table.item(row, 0)
            if item is not None:
                item.setCheckState(Qt.Unchecked)
                preview = item.data(Qt.UserRole)
                if isinstance(preview, FixPreviewItem):
                    preview.selected = False
        table.blockSignals(False)
        self._update_fix_counts()

    def _update_fix_counts(self, *_args) -> None:
        table = self.dock.fix_step.preview_table
        total = table.rowCount()
        checked = sum(
            1
            for row in range(total)
            if table.item(row, 0) is not None
            and table.item(row, 0).checkState() == Qt.Checked
        )
        self.dock.fix_step.counts.setText(
            self._t("Selected: {n} / {t}").format(n=self._digits(checked), t=self._digits(total))
        )
        if checked:
            reveal_in_page(self.dock.fix_step, self.dock.fix_step.confirm)
        self._update_apply_enabled()

    def _update_apply_enabled(self, *_args) -> None:
        if not self._check_done or self._rules_changed_since_check:
            self.dock.fix_step.footer.set_primary_enabled(
                False,
                self._t("Complete Check first: run checks successfully."),
            )
            return
        table = self.dock.fix_step.preview_table
        has_checked = any(
            table.item(row, 0) is not None
            and table.item(row, 0).checkState() == Qt.Checked
            for row in range(table.rowCount())
        )
        if has_checked:
            confirmed = self.dock.fix_step.confirm.isChecked()
            has_path = bool(self.output_gpkg_path)
            enabled = confirmed and has_path
            self.dock.fix_step.footer.set_primary_enabled(
                enabled,
                ""
                if enabled
                else self._t(
                    "Select rows, choose an output path, and confirm copy-only first."
                ),
            )
            return
        # No rows selected → primary means continue to Report (with confirm dialog).
        self.dock.fix_step.footer.set_primary_enabled(True)

    def _run_preview(self, kind: str) -> None:
        """Build a fix preview, with a progress bar when the layer is large."""
        if self._ui_locked or self._active_task is not None:
            return
        self._ui_locked = True
        self._snapshot_cancel = False
        banner = self.dock.fix_step.banner
        try:
            snapshots = self._ensure_snapshots()
        except WorkCancelled:
            self._unlock_ui()
            banner.show_state(StateBanner.ROLE_CANCELLED, self._t("Task cancelled."))
            return
        except Exception as exc:  # noqa: BLE001
            self._unlock_ui()
            self._error(str(exc), banner=banner)
            return
        if kind == "geometry" and not self.findings:
            self._unlock_ui()
            self._error(self._t("Run checks first to find invalid geometries."), banner=banner)
            return
        total = sum(len(snapshot.features) for snapshot in snapshots)
        heavy = total >= 2000 or (kind == "geometry" and len(self.findings) >= 200)
        if heavy:
            banner.show_state(StateBanner.ROLE_LOADING, self._t("Preparing preview…"))
            self._set_busy(True, self._t("Preparing preview…"))
            QApplication.processEvents()

        def on_features(seen: int, layer_name: str) -> None:
            if not heavy or total <= 0:
                return
            self.dock.status_strip.set_progress(
                int(seen * 100 / total),
                self._t("Preparing preview of {layer}…").format(layer=layer_name),
            )
            QApplication.processEvents()

        def on_findings(seen: int, count: int) -> None:
            if not heavy:
                return
            self.dock.status_strip.set_progress(
                int(seen * 100 / max(count, 1)),
                self._t("Preparing preview…"),
            )
            QApplication.processEvents()

        try:
            if kind == "persian":
                self.fix_previews = propose_persian_cleanup_fixes(
                    snapshots,
                    on_progress=on_features if heavy else None,
                    should_cancel=lambda: self._snapshot_cancel,
                )
                message = self._t("Persian cleanup preview ready ({n} changes).").format(
                    n=len(self.fix_previews)
                )
            else:
                self.fix_previews = propose_make_valid_fixes(
                    snapshots,
                    self.findings,
                    on_progress=on_findings if heavy else None,
                    should_cancel=lambda: self._snapshot_cancel,
                )
                message = self._t(
                    "Invalid geometry repair preview ready ({n} geometries)."
                ).format(n=len(self.fix_previews))
        except WorkCancelled:
            self._unlock_ui()
            banner.show_state(StateBanner.ROLE_CANCELLED, self._t("Task cancelled."))
            return
        except Exception as exc:  # noqa: BLE001
            self._unlock_ui()
            self._error(str(exc), banner=banner)
            return
        self._unlock_ui()
        self._render_fix_previews()
        self.dock.tabs.setCurrentWidget(self.dock.fix_step)
        banner.show_state(StateBanner.ROLE_INFO, message)

    def preview_persian_fixes(self) -> None:
        self._run_preview("persian")

    def preview_geometry_fixes(self) -> None:
        self._run_preview("geometry")

    def _render_fix_previews(self) -> None:
        table = self.dock.fix_step.preview_table
        table.blockSignals(True)
        table.setRowCount(0)
        for item in self.fix_previews:
            row = table.rowCount()
            table.insertRow(row)
            check = QTableWidgetItem()
            check.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            check.setCheckState(Qt.Checked if item.selected else Qt.Unchecked)
            check.setData(Qt.UserRole, item)
            table.setItem(row, 0, check)
            table.setItem(row, 1, QTableWidgetItem(item.layer_name))
            table.setItem(row, 2, QTableWidgetItem(self._digits(item.feature_id)))
            table.setItem(row, 3, QTableWidgetItem(item.field))
            old_text = "" if item.old_value is None else str(item.old_value)
            new_text = "" if item.new_value is None else str(item.new_value)
            if len(old_text) > 80:
                old_text = old_text[:80] + "…"
            if len(new_text) > 80:
                new_text = new_text[:80] + "…"
            table.setItem(row, 4, QTableWidgetItem(old_text))
            table.setItem(row, 5, QTableWidgetItem(new_text))
        table.blockSignals(False)
        self._update_fix_counts()
        self._relayout()

    def browse_output_gpkg(self) -> None:
        path, _filter = QFileDialog.getSaveFileName(
            self.dock,
            self._t("New GeoPackage for fixed copy"),
            "",
            "GeoPackage (*.gpkg)",
        )
        if not path:
            return
        if not path.lower().endswith(".gpkg"):
            path += ".gpkg"
        self.output_gpkg_path = path
        self.dock.fix_step._output_custom = True
        self.dock.fix_step.output_path.setText(self._t("Output: {p}").format(p=path))
        self._update_apply_enabled()

    def _sync_preview_selection(self) -> None:
        table = self.dock.fix_step.preview_table
        for row in range(table.rowCount()):
            item = table.item(row, 0)
            if item is None:
                continue
            preview = item.data(Qt.UserRole)
            if isinstance(preview, FixPreviewItem):
                preview.selected = item.checkState() == Qt.Checked

    def apply_fixes(self) -> None:
        if not self.dock.fix_step.confirm.isChecked():
            self._error(self._t("Confirm that fixes will be applied to a COPY only."))
            return
        if not self.output_gpkg_path:
            self._error(self._t("Choose an output GeoPackage path first."))
            return
        layers = self.selected_vector_layers()
        if not layers:
            self._error(self._t("Select the source vector layers in the Data step."))
            return
        # Guard: never allow output to overwrite a source data provider file
        norm_out = os.path.normcase(os.path.normpath(self.output_gpkg_path))
        for layer in layers:
            src_uri = layer.dataProvider().dataSourceUri().split("|")[0].strip()
            if src_uri:
                try:
                    norm_src = os.path.normcase(os.path.normpath(src_uri))
                    if norm_out == norm_src:
                        self._error(
                            self._t(
                                "Output path is the same as a source layer. "
                                "Choose a different output path."
                            )
                        )
                        return
                except (ValueError, OSError):
                    pass
        # Confirm overwrite if the output file already exists
        if os.path.exists(self.output_gpkg_path):
            reply = QMessageBox.question(
                self.dock,
                self._t("GeoDoctor AI"),
                self._t("Output file already exists. Overwrite?"),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                return
        self._sync_preview_selection()
        selected = [f for f in self.fix_previews if f.selected]
        if not selected:
            self._error(self._t("No fixes selected."))
            return
        self._ui_locked = True
        self._snapshot_cancel = False
        self.dock.fix_step.banner.show_state(
            StateBanner.ROLE_LOADING, self._t("Writing the fixed copy…")
        )
        self._set_busy(True, self._t("Writing the fixed copy…"), indeterminate=True)
        QApplication.processEvents()

        def on_write(layer_name: str, _seen: int) -> None:
            self.dock.status_strip.progress.setFormat(
                self._t("Writing {layer}…").format(layer=layer_name)
            )
            QApplication.processEvents()

        try:
            path, changelog = apply_fixes_to_new_gpkg(
                layers,
                selected,
                self.output_gpkg_path,
                on_progress=on_write,
                should_cancel=lambda: self._snapshot_cancel,
            )
        except WorkCancelled:
            self._unlock_ui()
            self.dock.fix_step.banner.show_state(
                StateBanner.ROLE_CANCELLED, self._t("Task cancelled.")
            )
            return
        except Exception as exc:  # noqa: BLE001
            self._unlock_ui()
            self._error(str(exc), banner=self.dock.fix_step.banner)
            return
        self._unlock_ui()
        self.changelog = changelog
        self._fix_done = True
        self._render_changelog()
        self.dock.fix_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t("Wrote {n} changes to {p}. Source layer unchanged.").format(
                n=len(changelog), p=path
            ),
        )
        # Offer to add the fixed copy to the project
        reply = QMessageBox.question(
            self.dock,
            self._t("GeoDoctor AI"),
            self._t("Fixed copy saved to:\n{p}\n\nAdd the fixed layer to the project?").format(
                p=path
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            layer_name = os.path.splitext(os.path.basename(path))[0]
            QgsProject.instance().addMapLayer(
                QgsVectorLayer(path, layer_name, "ogr")
            )
        self._go_to_step(4)

    def _render_changelog(self) -> None:
        table = self.dock.fix_step.changelog
        table.setRowCount(0)
        for entry in self.changelog:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(self._digits(entry.feature_id)))
            table.setItem(row, 1, QTableWidgetItem(entry.field))
            table.setItem(
                row, 2,
                QTableWidgetItem("" if entry.old_value is None else str(entry.old_value)[:80])
            )
            table.setItem(
                row, 3,
                QTableWidgetItem("" if entry.new_value is None else str(entry.new_value)[:80])
            )
            table.setItem(row, 4, QTableWidgetItem(entry.rule))
            table.setItem(row, 5, QTableWidgetItem(entry.timestamp))
        self._relayout()

    # ----- report -----

    def _current_report(self):
        if not self.rule_results:
            raise ValueError(self._t("Run checks before exporting a report."))
        datasets = [
            {"name": snap.layer_name, "crs": snap.crs_authid or "undefined"}
            for snap in self._snapshots
        ]
        return build_compliance_report(
            self.rule_results,
            self.rules,
            plugin_version=PLUGIN_VERSION,
            qgis_version=Qgis.QGIS_VERSION,
            rule_set_version="1.0",
            datasets=datasets,
        )

    def _build_meta_text(self) -> str:
        """Return one-line meta string for the report meta label."""
        import datetime
        dataset_parts = [
            f"{snap.layer_name} ({snap.crs_authid or '—'})"
            for snap in self._snapshots
        ]
        date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        return (
            f"{self._t('Dataset')}: {', '.join(dataset_parts) or '—'}"
            f" | QGIS {Qgis.QGIS_VERSION}"
            f" | {self._t('Plugin')} {PLUGIN_VERSION}"
            f" | {date_str}"
        )

    def refresh_report_preview(self) -> None:
        try:
            report = self._current_report()
        except Exception as exc:  # noqa: BLE001
            self.dock.report_step.banner.show_state(StateBanner.ROLE_EMPTY, str(exc))
            return
        self.dock.report_step.meta.setText(self._build_meta_text())
        table = self.dock.report_step.preview
        table.setRowCount(0)
        for row_data in report.rows:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(self._t(row_data.requirement)))
            clause = getattr(row_data, "source_clause", "") or ""
            table.setItem(row, 1, QTableWidgetItem(self._t(clause) if clause else ""))
            table.setItem(row, 2, QTableWidgetItem(self._t(row_data.status)))
            table.setItem(row, 3, QTableWidgetItem(row_data.evidence[:200]))
            table.setItem(row, 4, QTableWidgetItem(row_data.affected_features))
        score = "—" if report.score is None else str(report.score)
        self.dock.report_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self._t("Report ready. Score={score}. Not an official certification.").format(
                score=score
            ),
        )
        self._relayout()

    def export_html_report(self) -> None:
        if not self._fix_done or not self._check_done or self._rules_changed_since_check:
            self._error(
                self._t("Complete Fix first: apply selected fixes or continue without fixes.")
            )
            return
        try:
            report = self._current_report()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        path, _filter = QFileDialog.getSaveFileName(
            self.dock, self._t("Export HTML report"), "", "HTML (*.html)"
        )
        if not path:
            return
        if not path.lower().endswith(".html"):
            path += ".html"
        locale = "fa" if self.dock.settings_page.language.currentData() == "fa" else "en"
        write_html(path, report, locale=locale)
        self.last_export_path = path
        self.dock.report_step.export_path.setText(path)
        self.dock.report_step.open_export_btn.setEnabled(True)
        QMessageBox.information(
            self.dock,
            self._t("GeoDoctor AI"),
            self._t("Saved:\n{p}").format(p=path),
        )

    def export_csv_report(self) -> None:
        if not self._fix_done or not self._check_done or self._rules_changed_since_check:
            self._error(
                self._t("Complete Fix first: apply selected fixes or continue without fixes.")
            )
            return
        try:
            report = self._current_report()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        path, _filter = QFileDialog.getSaveFileName(
            self.dock, self._t("Export CSV report"), "", "CSV (*.csv)"
        )
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"
        write_csv(path, report)
        self.last_export_path = path
        self.dock.report_step.export_path.setText(path)
        self.dock.report_step.open_export_btn.setEnabled(True)
        QMessageBox.information(
            self.dock,
            self._t("GeoDoctor AI"),
            self._t("Saved:\n{p}").format(p=path),
        )

    def _open_last_export(self) -> None:
        if self.last_export_path and os.path.exists(self.last_export_path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.last_export_path))
        else:
            self._error(self._t("No exported file found."))

    # ----- account -----

    def device_code_login(self) -> None:
        base = self._api_base_url()
        if not base:
            self._error(self._t("Cloud account services are not available yet."))
            return
        if self._device_timer is not None and self._device_timer.isActive():
            return
        account = self.dock.account_page
        client = self._api_client()
        try:
            issued = client.create_device_code(f"QGIS-GeoDoctor/{PLUGIN_VERSION}")
        except ApiError as exc:
            msg = self._friendly_api_error(exc)
            account.status_label.setText(msg)
            account.set_signed_out()
            self.refresh_account()
            self.iface.messageBar().pushMessage(
                self._t("GeoDoctor AI"),
                msg,
                level=Qgis.Warning,
                duration=8,
            )
            return

        user_code = str(issued.get("user_code") or "")
        verification = resolve_verification_url(
            str(issued.get("verification_url") or "/device"),
            base,
        )
        if not verification:
            self._error(self._t("Device verification URL is missing or unsafe."))
            return
        expires_in = int(issued.get("expires_in") or 600)
        interval = max(2, int(issued.get("interval") or 3))
        self._device_code = str(issued.get("device_code") or "")
        self._pending_user_code = user_code
        self._pending_verification_url = verification
        self._device_deadline = time.time() + max(30, expires_in)
        self._device_cancel = False
        self._device_net_failures = 0
        account.set_device_session(
            user_code=user_code,
            verification_url=verification,
            remaining_seconds=expires_in,
        )
        account.status_label.setText(
            self._t("Approve this code in your browser. This panel updates by itself.")
        )
        account.set_waiting()
        self._device_timer = QTimer(self.dock)
        self._device_timer.setInterval(interval * 1000)
        self._device_timer.timeout.connect(self._on_device_poll_tick)
        self._device_timer.start()
        self._device_ui_timer = QTimer(self.dock)
        self._device_ui_timer.setInterval(1000)
        self._device_ui_timer.timeout.connect(self._on_device_countdown_tick)
        self._device_ui_timer.start()

    def _friendly_api_error(self, exc: ApiError) -> str:
        code = (exc.code or "").lower()
        mapping = {
            "expired": self._t("This sign-in code expired (~10 min). Start sign-in again."),
            "already_consumed": self._t("This sign-in code was already used. Start again."),
            "unknown_device_code": self._t("Unknown sign-in code. Start sign-in again."),
            "rate_limited": self._t("Too many attempts. Wait a moment and try again."),
            "network_error": self._t("Cannot reach the account server. Check the local web server."),
            "invalid_verification_url": self._t("Device verification URL is missing or unsafe."),
            "redirect_blocked": self._t("The account server sent a redirect; request blocked for safety."),
            "origin_mismatch": self._t("Signed in to a different server. Sign out and sign in again."),
            "empty_token": self._t("Sign-in failed: empty token from server."),
            "cancelled": self._t("Sign-in cancelled."),
        }
        if code in mapping:
            return mapping[code]
        text = str(exc).strip()
        if text.lower() in mapping:
            return mapping[text.lower()]
        return text or self._t("Account request failed.")

    def _stop_device_timer(self) -> None:
        if self._device_timer is not None:
            self._device_timer.stop()
            try:
                self._device_timer.timeout.disconnect(self._on_device_poll_tick)
            except (TypeError, RuntimeError):
                pass
            self._device_timer.deleteLater()
            self._device_timer = None
        if self._device_ui_timer is not None:
            self._device_ui_timer.stop()
            try:
                self._device_ui_timer.timeout.disconnect(self._on_device_countdown_tick)
            except (TypeError, RuntimeError):
                pass
            self._device_ui_timer.deleteLater()
            self._device_ui_timer = None
        self._device_code = ""
        self._device_deadline = 0.0

    def _on_device_countdown_tick(self) -> None:
        if self._device_deadline <= 0:
            return
        remaining = int(self._device_deadline - time.time())
        self.dock.account_page.set_countdown(remaining)
        if remaining <= 0 and self._device_timer is not None:
            # Let the poll timer handle expiry messaging once.
            return

    def _on_device_poll_tick(self) -> None:
        account = self.dock.account_page
        if self._device_cancel:
            self._stop_device_timer()
            self._pending_user_code = ""
            self._pending_verification_url = ""
            account.set_signed_out()
            self.refresh_account()
            return
        if time.time() >= self._device_deadline:
            self._stop_device_timer()
            msg = self._t("This sign-in code expired (~10 min). Start sign-in again.")
            account.status_label.setText(msg)
            account.set_signed_out()
            self.refresh_account()
            self.iface.messageBar().pushMessage(
                self._t("GeoDoctor AI"),
                msg,
                level=Qgis.Warning,
                duration=8,
            )
            return
        base = self._api_base_url()
        if not base or not self._device_code:
            self._stop_device_timer()
            account.set_signed_out()
            self.refresh_account()
            return
        try:
            status, data = self._api_client(
                timeout=DEVICE_POLL_TIMEOUT_SECONDS
            ).poll_device_code(self._device_code)
        except ApiError as exc:
            code = (exc.code or "").lower()
            if code in {"slow_down", "rate_limited"} and self._device_timer is not None:
                # RFC 8628 §3.5: back off by 5 s and keep polling.
                current = self._device_timer.interval() // 1000
                self._device_timer.setInterval(
                    min(DEVICE_POLL_MAX_INTERVAL_SECONDS, current + 5) * 1000
                )
                return
            if code == "network_error":
                self._device_net_failures += 1
                if self._device_net_failures < DEVICE_POLL_MAX_NETWORK_FAILURES:
                    return
            self._stop_device_timer()
            msg = self._friendly_api_error(exc)
            account.status_label.setText(msg)
            account.set_signed_out()
            self.refresh_account()
            self.iface.messageBar().pushMessage(
                self._t("GeoDoctor AI"),
                msg,
                level=Qgis.Warning,
                duration=8,
            )
            return
        self._device_net_failures = 0
        if status == 202 or data.get("status") == "pending":
            return
        token = str(data.get("access_token") or "")
        self._stop_device_timer()
        if not token:
            msg = self._t("Sign-in failed: empty token from server.")
            account.status_label.setText(msg)
            account.set_signed_out()
            self.refresh_account()
            return
        store_access_token(token, origin=base)
        self._pending_user_code = ""
        self._pending_verification_url = ""
        account.set_signed_in()
        self.refresh_account()
        self.iface.messageBar().pushMessage(
            self._t("GeoDoctor AI"),
            self._t("Signed in."),
            level=Qgis.Success,
            duration=4,
        )

    def _copy_user_code(self) -> None:
        if not self._pending_user_code:
            return
        QApplication.clipboard().setText(self._pending_user_code)
        btn = self.dock.account_page.copy_code_btn
        btn.setText(self._t("Copied ✓"))
        label = ui_text(self._t("Copy code"), self._lang(), for_button=True)

        def _restore() -> None:
            try:
                btn.setText(label)
            except RuntimeError:
                pass

        QTimer.singleShot(2000, _restore)

    def _open_browser_for_code(self) -> None:
        raw = self._pending_verification_url or ""
        url = resolve_verification_url(raw, self._api_base_url())
        if url:
            QDesktopServices.openUrl(QUrl(url))

    def _cancel_device_login(self) -> None:
        self._device_cancel = True
        self._stop_device_timer()
        self._pending_user_code = ""
        self._pending_verification_url = ""
        self.dock.account_page.set_signed_out()
        self.refresh_account()

    def refresh_account(self) -> None:
        account = self.dock.account_page
        base = self._api_base_url()
        if self._device_timer is not None and self._device_timer.isActive():
            return
        if not base:
            account.set_unavailable()
            account.status_label.setText(
                self._t("Offline features work now. Cloud sign-in appears when the service is online.")
            )
            return
        token = load_access_token(required_origin=base)
        if not token:
            account.set_signed_out()
            account.status_label.setText(
                self._t("Not signed in. Free offline features work without an account.")
            )
            return
        account.set_signed_in()
        account.set_balance(None)
        account.status_label.setText(self._t("Loading account…"))
        try:
            me = self._api_client().me()
        except ApiError as exc:
            if exc.status == 401:
                clear_access_token()
                account.set_signed_out()
                account.status_label.setText(self._t("Your session ended. Sign in again."))
                return
            account.status_label.setText(self._friendly_api_error(exc))
            return
        email = str(me.get("email") or "").strip()
        account.status_label.setText(email or self._t("Account connected"))
        account.set_balance(me.get("credits_balance"))

    def account_logout(self) -> None:
        base = self._api_base_url()
        try:
            if base and load_access_token(required_origin=base):
                self._api_client().logout()
        except ApiError:
            pass
        clear_access_token()
        self.dock.account_page.set_signed_out()
        self.refresh_account()
        self._notify(self._t("Signed out."), Qgis.Info, 3)

    def save_ai_settings(self) -> None:
        base_url = self.dock.settings_page.ai_base_url.text().strip()
        model = self.dock.settings_page.ai_model.text().strip()
        err = validate_ai_endpoint(base_url)
        if err:
            QMessageBox.warning(self.dock, self._t("GeoDoctor AI"), err)
            return
        if base_url and not model:
            QMessageBox.warning(
                self.dock, self._t("GeoDoctor AI"), self._t("Set AI model name in Settings first.")
            )
            return
        settings = QgsSettings()
        settings.setValue(KEY_AI_BASE_URL, base_url)
        settings.setValue(KEY_AI_MODEL, model)
        # Host change invalidates prior consent.
        if base_url:
            host = ai_host(base_url)
            if host != self._consented_host():
                self._save_consented_host("")
        self._refresh_ai_key_status()
        self._notify(
            self._t("AI settings saved. The key stays in QGIS Authentication."), Qgis.Success, 4
        )

    def _refresh_ai_key_status(self) -> None:
        try:
            state = api_key_storage_state()
        except Exception:  # noqa: BLE001
            state = ""
        base_url = self.dock.settings_page.ai_base_url.text().strip()
        self.dock.settings_page.set_key_state(
            state, localhost=bool(base_url) and is_localhost_endpoint(base_url)
        )

    def _notify(self, message: str, level=Qgis.Info, duration: int = 5) -> None:
        self.iface.messageBar().pushMessage(
            self._t("GeoDoctor AI"), message, level=level, duration=duration
        )

    def store_ai_api_key(self) -> None:
        base_url = self.dock.settings_page.ai_base_url.text().strip()
        try:
            state = api_key_storage_state()
        except Exception:  # noqa: BLE001
            state = ""
        dialog = ApiKeyDialog(
            self.dock,
            host=ai_host(base_url) if base_url else "",
            key_state=state,
            localhost=bool(base_url) and is_localhost_endpoint(base_url),
            language=self._lang(),
        )
        if dialog.exec_() != dialog.Accepted:
            return
        if dialog.action == ACTION_REMOVE:
            self._remove_ai_api_key()
            return
        if dialog.action != ACTION_SAVE:
            return
        key = dialog.take_key()
        if not key:
            return
        auth_warning = False
        try:
            cfg_id = store_api_key(key)
        except Exception:  # noqa: BLE001
            # store_api_key keeps a session copy before raising when Auth Manager is locked.
            if get_session_api_key() == key:
                auth_warning = True
                cfg_id = ""
            else:
                QMessageBox.warning(
                    self.dock,
                    self._t("GeoDoctor AI"),
                    self._t(
                        "Could not save the key. Open QGIS Settings → Options → Authentication, "
                        "unlock it, then try again."
                    ),
                )
                self._refresh_ai_key_status()
                return
        finally:
            key = ""
        self._refresh_ai_key_status()
        if cfg_id:
            self._notify(
                self._t("API key saved securely. Next: Test connection."), Qgis.Success, 5
            )
        else:
            self._notify(
                self._t(
                    "Key saved for this QGIS session only. To keep it, unlock "
                    "Settings → Options → Authentication and save again."
                ),
                Qgis.Warning,
                10 if auth_warning else 8,
            )

    def _remove_ai_api_key(self) -> None:
        answer = QMessageBox.question(
            self.dock,
            self._t("Remove key"),
            self._t("Remove the stored AI API key from this computer?"),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        removed = remove_api_key()
        self._refresh_ai_key_status()
        if removed:
            self._notify(self._t("API key removed."), Qgis.Info, 4)
        else:
            self._notify(
                self._t("Key forgotten by GeoDoctor; remove the entry in QGIS Authentication if it remains."),
                Qgis.Warning,
                8,
            )

    def _connection_failure_text(self, exc: ProviderError, settings) -> str:
        if getattr(exc, "kind", "") == "auth":
            text = self._t(
                "The server answered, but rejected this API key. "
                "Copy it again from the provider and store it."
            )
            if not get_authcfg_id(settings):
                text += "\n\n" + self._t(
                    "This key is only kept for the current QGIS session. "
                    "Unlock Authentication and save it again if you want it next time."
                )
            return text
        if getattr(exc, "kind", "") == "timeout":
            return self._t(
                "The server did not answer in time. Check the address, then try again."
            )
        detail = str(exc).strip() or "—"
        return self._t("AI connection test failed: {e}").format(e=detail)

    def test_ai_connection(self) -> None:
        """Probe the configured provider without sending specification text."""
        base_url = self.dock.settings_page.ai_base_url.text().strip()
        model = self.dock.settings_page.ai_model.text().strip()
        page = self.dock.settings_page
        if not base_url:
            self._error(self._t("Set AI Base URL in Settings first."), banner=page.banner)
            return
        if not model:
            self._error(self._t("Set AI model name in Settings first."), banner=page.banner)
            return
        err = validate_ai_endpoint(base_url)
        if err:
            self._error(err, banner=page.banner)
            return
        # Persist URL/model before probing so extract uses the same values.
        settings = QgsSettings()
        settings.setValue(KEY_AI_BASE_URL, base_url)
        settings.setValue(KEY_AI_MODEL, model)
        api_key = load_api_key(settings)
        local = is_localhost_endpoint(base_url)
        if not api_key and not local:
            # If a dangling authcfg id remains with no readable/session key, guide clearly.
            if get_authcfg_id(settings):
                clear_authcfg_id(settings)
                self._error(
                    self._t("Saved key reference was invalid. Store the API key again, then retest."),
                    banner=page.banner,
                )
            else:
                self._error(
                    self._t("This host needs an API key. Store it securely, then retest."),
                    banner=page.banner,
                )
            return
        if self._ui_locked or self._active_task is not None:
            return
        try:
            provider = UserHttpAIProvider(
                base_url=base_url,
                model=model,
                api_key=api_key,
                timeout_ms=20000,
            )
        except ValueError as exc:
            self._error(str(exc), banner=self.dock.settings_page.banner)
            return
        self._ui_locked = True
        self._snapshot_cancel = False
        page = self.dock.settings_page
        page.test_ai_btn.setEnabled(False)
        page.banner.show_state(StateBanner.ROLE_LOADING, self._t("Testing connection…"))
        self._set_busy(True, self._t("Testing connection…"), indeterminate=True)
        QApplication.processEvents()
        try:
            result = provider.test_connection(
                is_cancelled=lambda: self._snapshot_cancel,
                on_reply=self._hold_probe,
            )
        except ProviderError as exc:
            self._unlock_ui()
            page.test_ai_btn.setEnabled(True)
            if exc.kind == "cancelled":
                page.banner.show_state(
                    StateBanner.ROLE_CANCELLED, self._t("Task cancelled.")
                )
                return
            self._error(self._connection_failure_text(exc, settings), banner=page.banner)
            return
        except Exception as exc:  # noqa: BLE001
            self._unlock_ui()
            page.test_ai_btn.setEnabled(True)
            self._error(
                self._t("AI connection test failed: {e}").format(e=exc),
                banner=page.banner,
            )
            return
        self._unlock_ui()
        page.test_ai_btn.setEnabled(True)
        from ..ai.connection_summary import format_connection_ok

        message = format_connection_ok(result, self._lang(), self._t)
        if not api_key:
            message += "\n\n" + self._t(
                "No API key is stored (OK for many local servers)."
            )
        QMessageBox.information(self.dock, self._t("GeoDoctor AI"), message)
