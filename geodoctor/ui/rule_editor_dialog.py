# -*- coding: utf-8 -*-
"""Create / edit a single whitelist rule."""

from __future__ import annotations

import json
import uuid
from typing import Optional

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QVBoxLayout,
)

from ..ai.prompt import ALLOWED_RULE_TYPES
from ..core.i18n import t
from ..rules.model import Rule
from .locale_layout import apply_locale_layout, mark_ltr


class RuleEditorDialog(QDialog):
    def __init__(self, parent=None, rule: Optional[Rule] = None, language: str = "en"):
        super().__init__(parent)
        self._lang = language
        self._rule = rule
        self.setWindowTitle(t("Edit rule", language) if rule else t("Add rule", language))
        self.setModal(True)
        self.resize(480, 420)
        root = QVBoxLayout(self)
        form = QFormLayout()
        self.id_edit = QLineEdit(self)
        mark_ltr(self.id_edit)
        self.type_combo = QComboBox(self)
        for rule_type in ALLOWED_RULE_TYPES:
            self.type_combo.addItem(t(rule_type, language), rule_type)
        self.active_cb = QCheckBox(t("Active", language), self)
        self.severity = QComboBox(self)
        for value in ("error", "warning", "info"):
            self.severity.addItem(t(value, language), value)
        self.target = QLineEdit(self)
        self.target.setPlaceholderText("*")
        mark_ltr(self.target)
        self.params = QPlainTextEdit(self)
        self.params.setPlaceholderText('{"expected_authid": "EPSG:32639"}')
        mark_ltr(self.params)
        self.source = QPlainTextEdit(self)
        self.origin = QComboBox(self)
        for value in ("manual", "preset", "ai_proposed"):
            self.origin.addItem(t(value, language), value)

        form.addRow(t("Id", language), self.id_edit)
        form.addRow(t("Type", language), self.type_combo)
        form.addRow(self.active_cb)
        form.addRow(t("Severity", language), self.severity)
        form.addRow(t("Target", language), self.target)
        form.addRow(t("Parameters (JSON)", language), self.params)
        form.addRow(t("Source clause", language), self.source)
        form.addRow(t("Rule origin", language), self.origin)
        root.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Cancel | QDialogButtonBox.Ok, parent=self)
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

        if rule:
            self.id_edit.setText(rule.id)
            idx = self.type_combo.findData(rule.type)
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)
            self.active_cb.setChecked(rule.active)
            sidx = self.severity.findData(rule.severity)
            if sidx >= 0:
                self.severity.setCurrentIndex(sidx)
            self.target.setText(rule.target_layer or "*")
            self.params.setPlainText(json.dumps(rule.parameters or {}, ensure_ascii=False, indent=2))
            self.source.setPlainText(rule.source_clause or "")
            oidx = self.origin.findData(rule.origin or "manual")
            if oidx >= 0:
                self.origin.setCurrentIndex(oidx)
        else:
            self.id_edit.setText(f"manual-{uuid.uuid4().hex[:8]}")
            self.active_cb.setChecked(True)
            self.params.setPlainText("{}")
            self.origin.setCurrentIndex(self.origin.findData("manual"))

        self.result_rule: Optional[Rule] = None
        apply_locale_layout(self, self._lang)

    def _accept(self) -> None:
        rule_id = self.id_edit.text().strip()
        if not rule_id:
            QMessageBox.warning(self, t("GeoDoctor AI", self._lang), t("Rule id is required.", self._lang))
            return
        raw_params = self.params.toPlainText().strip() or "{}"
        try:
            params = json.loads(raw_params)
        except json.JSONDecodeError as exc:
            QMessageBox.warning(
                self,
                t("GeoDoctor AI", self._lang),
                t("Parameters must be valid JSON: {e}", self._lang).format(e=exc),
            )
            return
        if not isinstance(params, dict):
            QMessageBox.warning(
                self,
                t("GeoDoctor AI", self._lang),
                t("Parameters JSON must be an object.", self._lang),
            )
            return
        self.result_rule = Rule(
            id=rule_id[:80],
            type=str(self.type_combo.currentData()),
            active=self.active_cb.isChecked(),
            severity=str(self.severity.currentData()),
            target_layer=(self.target.text().strip() or "*"),
            parameters=params,
            source_clause=self.source.toPlainText().strip()[:2000],
            origin=str(self.origin.currentData() or "manual"),
        )
        self.accept()
