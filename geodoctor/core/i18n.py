# -*- coding: utf-8 -*-
"""Translation and font helpers — whitelist languages only (fa|en)."""

from __future__ import annotations

import os
from typing import Optional

from ..i18n.catalog_fa import FA
from .settings_keys import KEY_UI_LANGUAGE

ALLOWED_LANGUAGES = frozenset({"fa", "en"})


def plugin_root() -> str:
    return os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))


def normalize_language(value: object) -> Optional[str]:
    """Return 'fa'/'en' or None — rejects anything outside the whitelist."""
    if value is None:
        return None
    lang = str(value).strip().lower().replace("_", "-")
    if lang in ALLOWED_LANGUAGES:
        return lang
    if lang.startswith("fa"):
        return "fa"
    if lang.startswith("en"):
        return "en"
    return None


def resolve_ui_language(settings=None) -> str:
    """Return 'fa' or 'en' for the plugin UI."""
    from qgis.PyQt.QtCore import QLocale
    from qgis.core import QgsSettings

    settings = settings or QgsSettings()
    stored = normalize_language(settings.value(KEY_UI_LANGUAGE, ""))
    if stored:
        return stored
    system = settings.value("locale/userLocale", QLocale().name()) or ""
    return normalize_language(system) or "en"


def t(source: str, language: Optional[str] = None, **kwargs) -> str:
    """Translate UI string for the active (or given) language.

    Uses the Persian catalog for fa; English source otherwise.
    Optional .qm translators still install for Qt widgets that call tr().
    """
    lang = language or resolve_ui_language()
    text = source
    if lang == "fa":
        text = FA.get(source, source)
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    return text


def install_translator(language: str):
    """Load compiled .qm for the UI language if present."""
    from qgis.PyQt.QtCore import QCoreApplication, QTranslator

    language = normalize_language(language) or "en"
    qm_path = os.path.join(plugin_root(), "i18n", f"geodoctor_{language}.qm")
    if not os.path.exists(qm_path):
        return None
    translator = QTranslator()
    if translator.load(qm_path):
        QCoreApplication.installTranslator(translator)
        return translator
    return None


def uninstall_translator(translator) -> None:
    if translator is not None:
        from qgis.PyQt.QtCore import QCoreApplication

        QCoreApplication.removeTranslator(translator)


def register_vazirmatn() -> Optional[str]:
    """Register bundled Vazirmatn and return the family name if successful."""
    from qgis.PyQt.QtGui import QFontDatabase

    fonts_dir = os.path.join(plugin_root(), "fonts", "Vazirmatn")
    family = None
    if not os.path.isdir(fonts_dir):
        return None
    for name in (
        "Vazirmatn-Regular.ttf",
        "Vazirmatn-Medium.ttf",
        "Vazirmatn-Bold.ttf",
    ):
        path = os.path.join(fonts_dir, name)
        if not os.path.isfile(path):
            continue
        try:
            font_id = QFontDatabase.addApplicationFont(path)
        except Exception:
            continue
        if font_id != -1:
            families = QFontDatabase.applicationFontFamilies(font_id)
            if families:
                family = families[0]
    return family


def apply_ui_font(
    language: str,
    vazirmatn_family: Optional[str],
    widget=None,
) -> None:
    """Apply Vazirmatn to the plugin dock only — never change the global QGIS font."""
    from qgis.PyQt.QtGui import QFont

    if widget is None:
        return
    if language == "fa" and vazirmatn_family:
        widget.setFont(QFont(vazirmatn_family, 10))
    else:
        # Restore a neutral UI font for English without touching QGIS global font.
        widget.setFont(QFont())
