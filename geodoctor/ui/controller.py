# -*- coding: utf-8 -*-
"""Wire dock actions to profiling and checks (main-thread orchestration)."""

from __future__ import annotations

from typing import Dict, List, Optional

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QFileDialog, QInputDialog, QLineEdit, QMessageBox, QTableWidgetItem
from qgis.core import Qgis, QgsApplication, QgsProject, QgsSettings, QgsVectorLayer

from ..ai.auth_store import load_api_key, store_api_key
from ..ai.errors import ProviderError
from ..ai.http_provider import UserHttpAIProvider
from ..ai.prompt import build_outbound_payload
from ..checks.runner import summarize_results
from ..checks.task import CheckTask, ProfileTask
from ..core.layer_snapshot import build_layer_snapshot
from ..core.models import Finding, LayerProfile, LayerSnapshot, RuleResult
from ..api.client import ApiError, GeoDoctorApiClient
from ..api.device_auth import run_device_login
from ..api.token_store import clear_access_token, load_access_token, store_access_token
from ..core.i18n import t
from ..core.settings_keys import KEY_AI_BASE_URL, KEY_AI_MODEL, KEY_API_BASE_URL
from ..fixes.apply_gpkg import apply_fixes_to_new_gpkg
from ..fixes.models import ChangeLogEntry, FixPreviewItem
from ..fixes.propose import propose_make_valid_fixes, propose_persian_cleanup_fixes
from ..report.builder import build_compliance_report
from ..report.csv_report import write_csv
from ..report.html_report import write_html
from ..rules.defaults import default_geometry_rules, domain_pack_rules
from ..rules.model import Rule
from .consent_dialog import ConsentDialog
from .dock import GeoDoctorDock
from .state_banner import StateBanner

PLUGIN_VERSION = "0.7.1"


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

        data = dock.data_step
        data.profile_btn.setEnabled(True)
        data.profile_btn.setToolTip("")
        data.apply_preset_btn.setEnabled(True)
        data.apply_preset_btn.setToolTip("")
        data.profile_btn.clicked.connect(self.run_profiling)
        data.apply_preset_btn.clicked.connect(self.apply_presets)

        rules = dock.rules_step
        rules.add_rule_btn.setEnabled(True)
        rules.add_rule_btn.setToolTip(self._t("Add default geometry rules for selected layers"))
        rules.add_rule_btn.clicked.connect(self.add_default_rules)
        rules.show_payload_btn.clicked.connect(self.show_ai_payload)
        rules.extract_btn.clicked.connect(self.extract_rules_with_ai)
        rules.approve_selected_btn.clicked.connect(self.activate_selected_ai_rules)
        rules.rules_table.cellDoubleClicked.connect(self.toggle_rule_active)

        check = dock.check_step
        check.run_btn.setEnabled(True)
        check.run_btn.setToolTip("")
        check.run_btn.clicked.connect(self.run_checks)
        check.findings_table.cellDoubleClicked.connect(self.zoom_to_finding)

        fix = dock.fix_step
        fix.preview_persian_btn.clicked.connect(self.preview_persian_fixes)
        fix.preview_geom_btn.clicked.connect(self.preview_geometry_fixes)
        fix.browse_btn.clicked.connect(self.browse_output_gpkg)
        fix.apply_btn.clicked.connect(self.apply_fixes)

        report = dock.report_step
        report.refresh_btn.clicked.connect(self.refresh_report_preview)
        report.html_btn.clicked.connect(self.export_html_report)
        report.csv_btn.clicked.connect(self.export_csv_report)

        settings = dock.settings_page
        settings.save_ai_btn.clicked.connect(self.save_ai_settings)
        settings.store_key_btn.clicked.connect(self.store_ai_api_key)
        settings.save_api_btn.clicked.connect(self.save_api_settings)
        self._load_ai_settings_into_ui()
        self._load_api_settings_into_ui()

        account = dock.account_page
        account.login_btn.clicked.connect(self.device_code_login)
        account.refresh_btn.clicked.connect(self.refresh_account)
        account.logout_btn.clicked.connect(self.account_logout)
        self.refresh_account()

        dock.cancel_btn.clicked.connect(self.cancel_task)

    def _t(self, source: str, **kwargs) -> str:
        lang = getattr(self.dock, "_language", None)
        return t(source, lang, **kwargs)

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
            raise ValueError(self.dock.tr("Select one or more vector layers in the Data step."))
        return [build_layer_snapshot(layer) for layer in layers]

    # ----- rules -----

    def apply_presets(self) -> None:
        layers = self.selected_vector_layers()
        if not layers:
            self._error(self.dock.tr("Select vector layers first."))
            return
        pack = self.dock.data_step.domain_pack.currentData() or "custom"
        new_rules: List[Rule] = []
        for layer in layers:
            snap = build_layer_snapshot(layer)
            if pack == "custom":
                new_rules.extend(
                    default_geometry_rules(layer.name(), snap.is_polygon, snap.is_line)
                )
            else:
                new_rules.extend(
                    domain_pack_rules(pack, layer.name(), snap.is_polygon, snap.is_line)
                )
        self.rules = new_rules
        self._render_rules()
        self.dock.tabs.setCurrentWidget(self.dock.rules_step)
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr(
                "Presets loaded. Inactive rules stay off until you enable them. "
                "Attribute presets need matching field names."
            ),
        )

    def add_default_rules(self) -> None:
        layers = self.selected_vector_layers()
        if not layers:
            self._error(self.dock.tr("Select vector layers first."))
            return
        for layer in layers:
            snap = build_layer_snapshot(layer)
            self.rules.extend(
                default_geometry_rules(layer.name(), snap.is_polygon, snap.is_line)
            )
        # de-duplicate by id
        unique: Dict[str, Rule] = {r.id: r for r in self.rules}
        self.rules = list(unique.values())
        self._render_rules()

    def _render_rules(self) -> None:
        table = self.dock.rules_step.rules_table
        table.setRowCount(0)
        for rule in self.rules:
            row = table.rowCount()
            table.insertRow(row)
            active_item = QTableWidgetItem("yes" if rule.active else "no")
            active_item.setData(Qt.UserRole, rule.id)
            table.setItem(row, 0, active_item)
            table.setItem(row, 1, QTableWidgetItem(rule.type))
            table.setItem(row, 2, QTableWidgetItem(rule.target_layer))
            table.setItem(row, 3, QTableWidgetItem(rule.severity))
            table.setItem(row, 4, QTableWidgetItem(rule.origin))
        manual_lines = []
        for item in self.manual_checks:
            manual_lines.append(
                f"- {item.get('id')}: {item.get('source_clause')} ({item.get('note') or ''})"
            )
        self.dock.rules_step.manual_list.setPlainText("\n".join(manual_lines))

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

    def activate_selected_ai_rules(self) -> None:
        table = self.dock.rules_step.rules_table
        rows = {idx.row() for idx in table.selectedIndexes()}
        if not rows:
            self._error(self.dock.tr("Select AI-proposed rule rows first (then Activate)."))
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
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr("Activated {n} AI-proposed rules.").format(n=changed),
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

    def _ai_settings(self) -> tuple:
        settings = QgsSettings()
        base = str(settings.value(KEY_AI_BASE_URL, "") or "").strip()
        model = str(settings.value(KEY_AI_MODEL, "gpt-4o-mini") or "gpt-4o-mini").strip()
        return base, model

    def _load_ai_settings_into_ui(self) -> None:
        base, model = self._ai_settings()
        self.dock.settings_page.ai_base_url.setText(base)
        self.dock.settings_page.ai_model.setText(model)

    def _api_base_url(self) -> str:
        return str(QgsSettings().value(KEY_API_BASE_URL, "") or "").strip()

    def _api_client(self) -> GeoDoctorApiClient:
        return GeoDoctorApiClient(self._api_base_url(), load_access_token())

    def _load_api_settings_into_ui(self) -> None:
        self.dock.settings_page.api_base_url.setText(self._api_base_url())

    def save_api_settings(self) -> None:
        url = self.dock.settings_page.api_base_url.text().strip().rstrip("/")
        QgsSettings().setValue(KEY_API_BASE_URL, url)
        self.iface.messageBar().pushMessage(
            self.dock.tr("GeoDoctor AI"),
            self.dock.tr("API base URL saved. Tokens stay in Auth Manager."),
            level=Qgis.Info,
            duration=4,
        )

    def device_code_login(self) -> None:
        client = self._api_client()
        account = self.dock.account_page

        def on_code(user_code: str, verification_url: str, expires_in: int) -> None:
            account.user_code_label.setText(
                self.dock.tr("User code: {code}\nOpen: {url}\nExpires in {sec}s").format(
                    code=user_code, url=verification_url, sec=expires_in
                )
            )
            account.status_label.setText(
                self.dock.tr("Approve this code in the browser, then wait…")
            )

        try:
            token = run_device_login(
                client,
                client_name=f"QGIS-GeoDoctor/{PLUGIN_VERSION}",
                on_user_code=on_code,
            )
            store_access_token(token)
            account.user_code_label.setText("")
            self.refresh_account()
            self.iface.messageBar().pushMessage(
                self.dock.tr("GeoDoctor AI"),
                self.dock.tr("Signed in."),
                level=Qgis.Success,
                duration=4,
            )
        except ApiError as exc:
            account.status_label.setText(str(exc))
            self.iface.messageBar().pushMessage(
                self.dock.tr("GeoDoctor AI"),
                str(exc),
                level=Qgis.Warning,
                duration=8,
            )

    def refresh_account(self) -> None:
        account = self.dock.account_page
        token = load_access_token()
        if not token:
            account.status_label.setText(
                self.dock.tr("Not signed in. Offline free features need no account.")
            )
            account.balance_label.setText(self.dock.tr("Credits balance: —"))
            return
        try:
            me = self._api_client().me()
            account.status_label.setText(
                self.dock.tr("Signed in as {email}").format(email=me.get("email", "—"))
            )
            account.balance_label.setText(
                self.dock.tr("Credits balance: {n}").format(n=me.get("credits_balance", "—"))
            )
        except ApiError as exc:
            account.status_label.setText(str(exc))
            account.balance_label.setText(self.dock.tr("Credits balance: —"))

    def account_logout(self) -> None:
        client = self._api_client()
        try:
            if load_access_token():
                client.logout()
        except ApiError:
            pass
        clear_access_token()
        self.dock.account_page.user_code_label.setText("")
        self.refresh_account()

    def save_ai_settings(self) -> None:
        settings = QgsSettings()
        settings.setValue(KEY_AI_BASE_URL, self.dock.settings_page.ai_base_url.text().strip())
        settings.setValue(KEY_AI_MODEL, self.dock.settings_page.ai_model.text().strip())
        QMessageBox.information(
            self.dock,
            self.dock.tr("GeoDoctor AI"),
            self.dock.tr("AI endpoint settings saved (URL/model only; keys stay in Auth Manager)."),
        )

    def store_ai_api_key(self) -> None:
        key, ok = QInputDialog.getText(
            self.dock,
            self.dock.tr("Store API key"),
            self.dock.tr("API key (stored with QgsAuthManager, not in plain settings):"),
            QLineEdit.Password,
        )
        if not ok or not key.strip():
            return
        try:
            store_api_key(key.strip())
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        QMessageBox.information(
            self.dock,
            self.dock.tr("GeoDoctor AI"),
            self.dock.tr("API key stored in QgsAuthManager."),
        )

    def show_ai_payload(self) -> None:
        try:
            fields = self._selected_field_schema()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        spec = self.dock.rules_step.spec_edit.toPlainText()
        if not spec.strip():
            self._error(self.dock.tr("Paste a specification first."))
            return
        locale = self.dock.settings_page.language.currentData() or "en"
        payload = build_outbound_payload(spec, fields, locale)
        base, _model = self._ai_settings()
        dialog = ConsentDialog(
            base or "(configure Base URL in Settings)",
            payload,
            self.dock,
            allow_send=False,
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
            self._error(self.dock.tr("Paste a specification first."))
            return
        base, model = self._ai_settings()
        if not base:
            self._error(self.dock.tr("Set AI Base URL in Settings first."))
            return
        locale = self.dock.settings_page.language.currentData() or "en"
        payload = build_outbound_payload(spec, fields, locale)
        consent = ConsentDialog(base, payload, self.dock)
        if consent.exec_() != consent.Accepted:
            self.dock.rules_step.banner.show_state(
                StateBanner.ROLE_CANCELLED,
                self.dock.tr("AI send cancelled — nothing left this computer."),
            )
            return
        api_key = load_api_key()
        provider = UserHttpAIProvider(base_url=base, model=model, api_key=api_key)
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_LOADING,
            self.dock.tr("Calling your AI provider…"),
        )
        QgsApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            ruleset = provider.extract_rules(spec, fields, locale)
        except ProviderError as exc:
            QgsApplication.restoreOverrideCursor()
            self._error(str(exc))
            return
        except Exception as exc:  # noqa: BLE001
            QgsApplication.restoreOverrideCursor()
            self._error(self.dock.tr("AI extraction failed: {e}").format(e=exc))
            return
        finally:
            try:
                QgsApplication.restoreOverrideCursor()
            except Exception:
                pass

        new_rules: List[Rule] = []
        for item in ruleset.get("rules") or []:
            new_rules.append(
                Rule(
                    id=item["id"],
                    type=item["type"],
                    active=False,
                    severity=item.get("severity", "error"),
                    target_layer=(item.get("target") or {}).get("layer", "*"),
                    parameters=item.get("parameters") or {},
                    source_clause=item.get("source_clause") or "",
                    origin="ai_proposed",
                )
            )
        self.manual_checks = list(ruleset.get("manual_checks") or [])
        # Merge by id
        merged = {r.id: r for r in self.rules}
        for rule in new_rules:
            merged[rule.id] = rule
        self.rules = list(merged.values())
        self._render_rules()
        self.dock.rules_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr(
                "AI proposed {n} inactive rules and {m} manual checks. Activate rules before Check."
            ).format(n=len(new_rules), m=len(self.manual_checks)),
        )

    # ----- tasks -----

    def _set_busy(self, busy: bool, label: str = "") -> None:
        self.dock.cancel_btn.setEnabled(busy)
        self.dock.progress.setValue(0 if busy else self.dock.progress.value())
        self.dock.progress.setFormat(label if busy else self.dock.tr("Idle"))
        self.dock.data_step.profile_btn.setEnabled(not busy)
        self.dock.check_step.run_btn.setEnabled(not busy)

    def cancel_task(self) -> None:
        if self._active_task is not None:
            self._active_task.cancel()

    def run_profiling(self) -> None:
        if self._active_task is not None:
            return
        try:
            snapshots = self._build_snapshots()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        self._snapshots = snapshots
        self._set_busy(True, self.dock.tr("Profiling…"))
        self.dock.data_step.banner.show_state(
            StateBanner.ROLE_LOADING, self.dock.tr("Profiling selected layers…")
        )

        task = ProfileTask(
            snapshots,
            on_completed=self._on_profile_done,
            on_failed=self._on_task_failed,
            on_canceled=self._on_task_canceled,
        )
        self._active_task = task
        task.progressChanged.connect(lambda p: self.dock.progress.setValue(int(p)))
        QgsApplication.taskManager().addTask(task)

    def _on_profile_done(self, profiles: List[LayerProfile]) -> None:
        self._active_task = None
        self.profiles = profiles
        self._set_busy(False)
        table = self.dock.data_step.profile_table
        table.setRowCount(0)
        for profile in profiles:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(profile.layer_name))
            table.setItem(row, 1, QTableWidgetItem(profile.crs_authid))
            table.setItem(row, 2, QTableWidgetItem(profile.geometry_type))
            table.setItem(row, 3, QTableWidgetItem(str(profile.feature_count)))
        self.dock.data_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr("Profiling complete. Field null/distinct stats computed in memory."),
        )
        self.dock.progress.setFormat(self.dock.tr("Idle"))

    def run_checks(self) -> None:
        if self._active_task is not None:
            return
        if not self.rules or not any(r.active for r in self.rules):
            self._error(
                self.dock.tr(
                    "No active rules. Use Data → Apply presets or Rules → Add rule first."
                )
            )
            return
        try:
            snapshots = self._build_snapshots()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        self._snapshots = snapshots
        self._set_busy(True, self.dock.tr("Checking…"))
        self.dock.check_step.banner.show_state(
            StateBanner.ROLE_LOADING, self.dock.tr("Running deterministic checks…")
        )
        task = CheckTask(
            snapshots,
            self.rules,
            on_completed=self._on_checks_done,
            on_failed=self._on_task_failed,
            on_canceled=self._on_task_canceled,
        )
        self._active_task = task
        task.progressChanged.connect(lambda p: self.dock.progress.setValue(int(p)))
        QgsApplication.taskManager().addTask(task)

    def _on_checks_done(self, results: List[RuleResult]) -> None:
        self._active_task = None
        self.rule_results = results
        self.findings = []
        for result in results:
            self.findings.extend(result.findings)
        self._set_busy(False)
        self._render_findings()
        summary = summarize_results(results)
        self.dock.check_step.summary.setText(
            self.dock.tr(
                "Summary: pass {pass} | fail {fail} | manual {manual_check} | not checked {not_checked}"
            ).format(**summary)
        )
        self.dock.check_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr("Checks finished. Double-click a finding to zoom."),
        )
        self.dock.progress.setFormat(self.dock.tr("Idle"))
        self.dock.tabs.setCurrentWidget(self.dock.check_step)
        self.refresh_report_preview()

    def _render_findings(self) -> None:
        table = self.dock.check_step.findings_table
        table.setRowCount(0)
        for finding in self.findings:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(finding.severity))
            table.setItem(row, 1, QTableWidgetItem(finding.rule_type or finding.rule_id))
            table.setItem(row, 2, QTableWidgetItem(finding.layer_name))
            table.setItem(
                row,
                3,
                QTableWidgetItem("" if finding.feature_id is None else str(finding.feature_id)),
            )
            table.setItem(row, 4, QTableWidgetItem(str(finding.evidence.get("message", ""))))
            table.setItem(row, 5, QTableWidgetItem(finding.review_status))
            table.item(row, 0).setData(Qt.UserRole, finding)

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
        self._set_busy(False)
        self.dock.progress.setFormat(self.dock.tr("Idle"))
        self._error(message)

    def _on_task_canceled(self) -> None:
        self._active_task = None
        self._set_busy(False)
        self.dock.progress.setFormat(self.dock.tr("Idle"))
        self.dock.check_step.banner.show_state(
            StateBanner.ROLE_CANCELLED,
            self.dock.tr("Task cancelled. Partial results were discarded."),
        )
        self.dock.data_step.banner.show_state(
            StateBanner.ROLE_CANCELLED,
            self.dock.tr("Task cancelled."),
        )

    def _error(self, message: str) -> None:
        self.dock.check_step.banner.show_state(StateBanner.ROLE_ERROR, message)
        QMessageBox.warning(self.dock, self.dock.tr("GeoDoctor AI"), message)

    # ----- fixes -----

    def _ensure_snapshots(self) -> List[LayerSnapshot]:
        if self._snapshots:
            return self._snapshots
        snapshots = self._build_snapshots()
        self._snapshots = snapshots
        return snapshots

    def preview_persian_fixes(self) -> None:
        try:
            snapshots = self._ensure_snapshots()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        self.fix_previews = propose_persian_cleanup_fixes(snapshots)
        self._render_fix_previews()
        self.dock.tabs.setCurrentWidget(self.dock.fix_step)
        self.dock.fix_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr("Persian cleanup preview ready ({n} changes).").format(
                n=len(self.fix_previews)
            ),
        )

    def preview_geometry_fixes(self) -> None:
        try:
            snapshots = self._ensure_snapshots()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        if not self.findings:
            self._error(self.dock.tr("Run checks first to find invalid geometries."))
            return
        self.fix_previews = propose_make_valid_fixes(snapshots, self.findings)
        self._render_fix_previews()
        self.dock.tabs.setCurrentWidget(self.dock.fix_step)
        self.dock.fix_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr("makeValid preview ready ({n} geometries).").format(
                n=len(self.fix_previews)
            ),
        )

    def _render_fix_previews(self) -> None:
        table = self.dock.fix_step.preview_table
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
            table.setItem(row, 2, QTableWidgetItem(str(item.feature_id)))
            table.setItem(row, 3, QTableWidgetItem(item.field))
            old_text = "" if item.old_value is None else str(item.old_value)
            new_text = "" if item.new_value is None else str(item.new_value)
            if len(old_text) > 80:
                old_text = old_text[:80] + "…"
            if len(new_text) > 80:
                new_text = new_text[:80] + "…"
            table.setItem(row, 4, QTableWidgetItem(old_text))
            table.setItem(row, 5, QTableWidgetItem(new_text))

    def browse_output_gpkg(self) -> None:
        path, _filter = QFileDialog.getSaveFileName(
            self.dock,
            self.dock.tr("New GeoPackage for fixed copy"),
            "",
            "GeoPackage (*.gpkg)",
        )
        if not path:
            return
        if not path.lower().endswith(".gpkg"):
            path += ".gpkg"
        self.output_gpkg_path = path
        self.dock.fix_step._output_custom = True
        self.dock.fix_step.output_path.setText(
            self._t("Output: {p}", p=path)
        )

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
            self._error(self.dock.tr("Confirm that fixes will be applied to a COPY only."))
            return
        if not self.output_gpkg_path:
            self._error(self.dock.tr("Choose an output GeoPackage path first."))
            return
        self._sync_preview_selection()
        selected = [f for f in self.fix_previews if f.selected]
        if not selected:
            self._error(self.dock.tr("No fixes selected."))
            return
        layers = self.selected_vector_layers()
        if not layers:
            self._error(self.dock.tr("Select the source vector layers in the Data step."))
            return
        try:
            path, changelog = apply_fixes_to_new_gpkg(
                layers, selected, self.output_gpkg_path
            )
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        self.changelog = changelog
        self._render_changelog()
        self.dock.fix_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr("Wrote {n} changes to {p}. Source layer unchanged.").format(
                n=len(changelog), p=path
            ),
        )
        QMessageBox.information(
            self.dock,
            self.dock.tr("GeoDoctor AI"),
            self.dock.tr("Fixed copy saved to:\n{p}").format(p=path),
        )

    def _render_changelog(self) -> None:
        table = self.dock.fix_step.changelog
        table.setRowCount(0)
        for entry in self.changelog:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(str(entry.feature_id)))
            table.setItem(row, 1, QTableWidgetItem(entry.field))
            table.setItem(row, 2, QTableWidgetItem("" if entry.old_value is None else str(entry.old_value)[:80]))
            table.setItem(row, 3, QTableWidgetItem("" if entry.new_value is None else str(entry.new_value)[:80]))
            table.setItem(row, 4, QTableWidgetItem(entry.rule))
            table.setItem(row, 5, QTableWidgetItem(entry.timestamp))

    # ----- report -----

    def _current_report(self):
        if not self.rule_results:
            raise ValueError(self.dock.tr("Run checks before exporting a report."))
        datasets = []
        for snap in self._snapshots:
            datasets.append({"name": snap.layer_name, "crs": snap.crs_authid or "undefined"})
        return build_compliance_report(
            self.rule_results,
            self.rules,
            plugin_version=PLUGIN_VERSION,
            qgis_version=Qgis.QGIS_VERSION,
            rule_set_version="1.0",
            datasets=datasets,
        )

    def refresh_report_preview(self) -> None:
        try:
            report = self._current_report()
        except Exception as exc:  # noqa: BLE001
            self.dock.report_step.banner.show_state(StateBanner.ROLE_EMPTY, str(exc))
            return
        table = self.dock.report_step.preview
        table.setRowCount(0)
        for row_data in report.rows:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(row_data.requirement))
            table.setItem(row, 1, QTableWidgetItem(row_data.status))
            table.setItem(row, 2, QTableWidgetItem(row_data.evidence[:200]))
            table.setItem(row, 3, QTableWidgetItem(row_data.affected_features))
        score = "—" if report.score is None else str(report.score)
        self.dock.report_step.banner.show_state(
            StateBanner.ROLE_INFO,
            self.dock.tr("Report ready. Score={score}. Not an official certification.").format(
                score=score
            ),
        )

    def export_html_report(self) -> None:
        try:
            report = self._current_report()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        path, _filter = QFileDialog.getSaveFileName(
            self.dock, self.dock.tr("Export HTML report"), "", "HTML (*.html)"
        )
        if not path:
            return
        if not path.lower().endswith(".html"):
            path += ".html"
        locale = "fa" if self.dock.settings_page.language.currentData() == "fa" else "en"
        write_html(path, report, locale=locale)
        QMessageBox.information(
            self.dock, self.dock.tr("GeoDoctor AI"), self.dock.tr("Saved:\n{p}").format(p=path)
        )

    def export_csv_report(self) -> None:
        try:
            report = self._current_report()
        except Exception as exc:  # noqa: BLE001
            self._error(str(exc))
            return
        path, _filter = QFileDialog.getSaveFileName(
            self.dock, self.dock.tr("Export CSV report"), "", "CSV (*.csv)"
        )
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"
        write_csv(path, report)
        QMessageBox.information(
            self.dock, self.dock.tr("GeoDoctor AI"), self.dock.tr("Saved:\n{p}").format(p=path)
        )
