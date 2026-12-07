# -*- coding: utf-8 -*-
"""Consent dialog showing the exact outbound AI payload."""

from __future__ import annotations

import json

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QPlainTextEdit,
    QVBoxLayout,
)


class ConsentDialog(QDialog):
    def __init__(self, host: str, payload: dict, parent=None, *, allow_send: bool = True):
        super().__init__(parent)
        self.setWindowTitle(
            self.tr("Consent to send data") if allow_send else self.tr("Outbound payload preview")
        )
        self.setModal(True)
        self.resize(640, 480)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                self.tr(
                    "The following will leave this computer. Specification text may be confidential.\n"
                    "No geometries, attribute values, or file paths are included. API keys are not shown."
                )
            )
        )
        host_label = QLabel(self.tr("Host: {h}").format(h=host))
        host_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        host_label.setLayoutDirection(Qt.LeftToRight)
        layout.addWidget(host_label)
        preview = QPlainTextEdit(self)
        preview.setReadOnly(True)
        preview.setLayoutDirection(Qt.LeftToRight)
        preview.setPlainText(json.dumps(payload, ensure_ascii=False, indent=2))
        layout.addWidget(preview, 1)
        if allow_send:
            buttons = QDialogButtonBox(
                QDialogButtonBox.Cancel | QDialogButtonBox.Ok, parent=self
            )
            buttons.button(QDialogButtonBox.Ok).setText(self.tr("Allow once"))
            buttons.rejected.connect(self.reject)
            buttons.accepted.connect(self.accept)
        else:
            buttons = QDialogButtonBox(QDialogButtonBox.Close, parent=self)
            buttons.rejected.connect(self.reject)
            buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)
