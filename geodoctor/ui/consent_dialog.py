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

from ..core.i18n import resolve_ui_language, t
from .locale_layout import apply_locale_layout, mark_ltr


class ConsentDialog(QDialog):
    def __init__(
        self,
        host: str,
        payload: dict,
        parent=None,
        *,
        allow_send: bool = True,
        language: str = "",
    ):
        super().__init__(parent)
        self._lang = language or resolve_ui_language()
        self._allow_send = allow_send
        self.setModal(True)
        self.resize(640, 480)

        layout = QVBoxLayout(self)
        self._notice = QLabel(self)
        self._notice.setWordWrap(True)
        layout.addWidget(self._notice)

        self._host_label = QLabel(self)
        self._host_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        mark_ltr(self._host_label)
        layout.addWidget(self._host_label)

        preview = QPlainTextEdit(self)
        preview.setReadOnly(True)
        mark_ltr(preview)
        preview.setPlainText(json.dumps(payload, ensure_ascii=False, indent=2))
        layout.addWidget(preview, 1)

        if allow_send:
            self._buttons = QDialogButtonBox(
                QDialogButtonBox.Cancel | QDialogButtonBox.Ok, parent=self
            )
            self._buttons.rejected.connect(self.reject)
            self._buttons.accepted.connect(self.accept)
        else:
            self._buttons = QDialogButtonBox(QDialogButtonBox.Close, parent=self)
            self._buttons.rejected.connect(self.reject)
            self._buttons.accepted.connect(self.accept)
        layout.addWidget(self._buttons)

        self.retranslate_ui(self._lang, host)

    def retranslate_ui(self, language: str, host: str = "") -> None:
        self._lang = language or resolve_ui_language()
        tr = lambda s: t(s, self._lang)
        self.setWindowTitle(
            tr("Consent to send data") if self._allow_send else tr("Outbound payload preview")
        )
        self._notice.setText(
            tr(
                "The following will leave this computer. "
                "Specification text may be confidential.\n"
                "No geometries, attribute values, or file paths are included. "
                "API keys are not shown."
            )
        )
        if host:
            self._host_label.setText(tr("Host: {h}").format(h=host))
        if self._allow_send:
            ok_btn = self._buttons.button(QDialogButtonBox.Ok)
            if ok_btn is not None:
                ok_btn.setText(tr("Allow once"))
        else:
            close_btn = self._buttons.button(QDialogButtonBox.Close)
            if close_btn is not None:
                close_btn.setText(tr("Close"))
        apply_locale_layout(self, self._lang)
