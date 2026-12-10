# -*- coding: utf-8 -*-
"""Dialog for storing the user's AI provider key in QGIS Authentication."""

from __future__ import annotations

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from ..ai.key_policy import (
    API_KEY_MAX_LENGTH,
    KEY_STATE_SESSION,
    KEY_STATE_STORED,
    normalize_api_key_input,
)
from ..core.i18n import resolve_ui_language, t
from .icons import icon_key
from .locale_layout import apply_locale_layout, mark_ltr
from .widgets import muted_text_color

ACTION_SAVE = "save"
ACTION_REMOVE = "remove"

_ERROR_TEXT = {
    "whitespace": "The key must not contain spaces or line breaks.",
    "control_chars": "The key contains invisible characters. Copy it again from your provider.",
    "too_short": "This looks too short for an API key.",
    "too_long": "This is too long for an API key.",
}

_STATE_STYLE = {
    KEY_STATE_STORED: ("#147a6f", "rgba(20, 122, 111, 0.10)"),
    KEY_STATE_SESSION: ("#b45309", "rgba(180, 83, 9, 0.10)"),
}
_STATE_STYLE_NONE = ("#6b7280", "rgba(107, 114, 128, 0.10)")


class ApiKeyDialog(QDialog):
    """Never pre-fills or reveals an existing key; returns the new key once on accept."""

    def __init__(
        self,
        parent=None,
        *,
        host: str = "",
        key_state: str = "",
        localhost: bool = False,
        language: str = "",
    ):
        super().__init__(parent)
        self._lang = language or resolve_ui_language()
        self._key_state = key_state
        self._localhost = localhost
        self._host = host
        self.action = ""
        self._key = ""

        self.setModal(True)
        self.setMinimumWidth(420)
        self.setWindowTitle(self._tr("Store AI API key"))

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 14)
        root.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(12)
        icon = QLabel(self)
        icon.setPixmap(icon_key(32).pixmap(32, 32))
        icon.setFixedSize(36, 36)
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet(
            "background: rgba(20, 122, 111, 0.10); border-radius: 18px;"
        )
        header.addWidget(icon, 0, Qt.AlignTop)
        titles = QVBoxLayout()
        titles.setSpacing(2)
        self._title = QLabel(self)
        self._title.setStyleSheet("font-size: 11pt; font-weight: 600;")
        self._subtitle = QLabel(self)
        self._subtitle.setWordWrap(True)
        self._subtitle.setStyleSheet(f"color: {muted_text_color()};")
        titles.addWidget(self._title)
        titles.addWidget(self._subtitle)
        header.addLayout(titles, 1)
        root.addLayout(header)

        self._state_box = QFrame(self)
        self._state_box.setObjectName("geodoctorKeyState")
        state_l = QVBoxLayout(self._state_box)
        state_l.setContentsMargins(10, 8, 10, 8)
        state_l.setSpacing(2)
        self._state_label = QLabel(self._state_box)
        self._state_label.setWordWrap(True)
        self._state_label.setStyleSheet("font-weight: 600; background: transparent;")
        self._host_label = QLabel(self._state_box)
        self._host_label.setWordWrap(True)
        self._host_label.setStyleSheet("background: transparent;")
        self._host_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        state_l.addWidget(self._state_label)
        state_l.addWidget(self._host_label)
        root.addWidget(self._state_box)

        self._field_label = QLabel(self)
        self._field_label.setStyleSheet("font-weight: 600;")
        root.addWidget(self._field_label)
        self.key_edit = QLineEdit(self)
        self.key_edit.setEchoMode(QLineEdit.Password)
        self.key_edit.setMaxLength(API_KEY_MAX_LENGTH + 32)
        self.key_edit.setClearButtonEnabled(True)
        self.key_edit.setMinimumHeight(30)
        self.key_edit.setInputMethodHints(
            Qt.ImhHiddenText | Qt.ImhNoPredictiveText | Qt.ImhNoAutoUppercase | Qt.ImhSensitiveData
        )
        self.key_edit.setPlaceholderText("sk-…")
        mark_ltr(self.key_edit)
        root.addWidget(self.key_edit)

        row = QHBoxLayout()
        self.show_cb = QCheckBox(self)
        self.show_cb.toggled.connect(self._toggle_visible)
        row.addWidget(self.show_cb)
        row.addStretch(1)
        root.addLayout(row)

        self._error = QLabel(self)
        self._error.setWordWrap(True)
        self._error.setStyleSheet("color: #b91c1c;")
        self._error.setVisible(False)
        root.addWidget(self._error)

        self._tip = QLabel(self)
        self._tip.setWordWrap(True)
        self._tip.setStyleSheet(f"color: {muted_text_color()}; font-size: 8.5pt;")
        root.addWidget(self._tip)

        self._buttons = QDialogButtonBox(self)
        self.save_btn = self._buttons.addButton("", QDialogButtonBox.AcceptRole)
        self.save_btn.setDefault(True)
        self.cancel_btn = self._buttons.addButton("", QDialogButtonBox.RejectRole)
        self.remove_btn = QPushButton(self)
        self._buttons.addButton(self.remove_btn, QDialogButtonBox.DestructiveRole)
        self.remove_btn.setVisible(key_state in (KEY_STATE_STORED, KEY_STATE_SESSION))
        self._buttons.accepted.connect(self._on_save)
        self._buttons.rejected.connect(self.reject)
        self.remove_btn.clicked.connect(self._on_remove)
        root.addWidget(self._buttons)

        self.key_edit.textChanged.connect(self._validate)
        self._retranslate()
        self._validate()
        self.key_edit.setFocus()

    def _tr(self, source: str) -> str:
        return t(source, self._lang)

    def _retranslate(self) -> None:
        tr = self._tr
        self._title.setText(tr("Store AI API key"))
        self._subtitle.setText(
            tr("Encrypted by QGIS Authentication on this computer. Never saved in projects, settings or logs.")
        )
        if self._key_state == KEY_STATE_STORED:
            state = tr("A key is already stored securely. Saving replaces it.")
        elif self._key_state == KEY_STATE_SESSION:
            state = tr("A temporary key is active until QGIS closes.")
        else:
            state = tr("No key stored yet.")
        fg, bg = _STATE_STYLE.get(self._key_state, _STATE_STYLE_NONE)
        self._state_box.setStyleSheet(
            f"QFrame#geodoctorKeyState {{ background: {bg}; border-left: 3px solid {fg}; "
            "border-radius: 6px; }"
        )
        self._state_label.setText(state)
        host = self._host or tr("not set")
        host_line = tr("Provider: {host}").format(host=host)
        if self._localhost:
            host_line += "  ·  " + tr("Local servers usually need no key.")
        self._host_label.setText(host_line)
        self._field_label.setText(tr("API key"))
        self.show_cb.setText(tr("Show key"))
        self._tip.setText(
            tr(
                "If QGIS asks for a master password, it protects all saved credentials on this computer. "
                "GeoDoctor never sees it."
            )
        )
        self.save_btn.setText(tr("Save securely"))
        self.cancel_btn.setText(tr("Cancel"))
        self.remove_btn.setText(tr("Remove key"))
        apply_locale_layout(self, self._lang)

    def _toggle_visible(self, checked: bool) -> None:
        self.key_edit.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)

    def _validate(self) -> bool:
        key, err = normalize_api_key_input(self.key_edit.text())
        if err == "empty":
            self._error.setVisible(False)
            self.save_btn.setEnabled(False)
            return False
        if err:
            self._error.setText(self._tr(_ERROR_TEXT.get(err, "Invalid key.")))
            self._error.setVisible(True)
            self.save_btn.setEnabled(False)
            return False
        self._error.setVisible(False)
        self.save_btn.setEnabled(True)
        return bool(key)

    def _on_save(self) -> None:
        key, err = normalize_api_key_input(self.key_edit.text())
        if err:
            self._validate()
            return
        self._key = key
        self.action = ACTION_SAVE
        self.key_edit.clear()
        self.accept()

    def _on_remove(self) -> None:
        self.action = ACTION_REMOVE
        self.key_edit.clear()
        self.accept()

    def take_key(self) -> str:
        """Return the accepted key once and drop the dialog's reference."""
        key, self._key = self._key, ""
        return key

    def reject(self) -> None:  # noqa: D401
        self.key_edit.clear()
        super().reject()
