# -*- coding: utf-8 -*-
"""Translation and font helpers — whitelist languages only (fa|en)."""

from __future__ import annotations

import os
from typing import Optional, Tuple

from ..i18n.catalog_fa import FA
from .settings_keys import KEY_UI_LANGUAGE

ALLOWED_LANGUAGES = frozenset({"fa", "en"})

# Compact dock UI (pt). Keep in sync with ButtonRow / StepFooter min heights.
UI_POINT_SIZE = 9

# Bundled UI fonts (OFL) — never touch the global QGIS application font beyond the dock.
_FONT_CACHE: dict = {"fa": None, "en": None, "loaded": False}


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


def _register_family(subdir: str, filenames: Tuple[str, ...]) -> Optional[str]:
    from qgis.PyQt.QtGui import QFontDatabase

    fonts_dir = os.path.join(plugin_root(), "fonts", subdir)
    if not os.path.isdir(fonts_dir):
        return None
    family = None
    for name in filenames:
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


def register_bundled_fonts() -> Tuple[Optional[str], Optional[str]]:
    """Load OFL fonts shipped with the plugin. Returns (vazirmatn, ibm_plex_sans)."""
    if _FONT_CACHE["loaded"]:
        return _FONT_CACHE["fa"], _FONT_CACHE["en"]

    vazir = _register_family(
        "Vazirmatn",
        (
            "Vazirmatn-Regular.ttf",
            "Vazirmatn-Medium.ttf",
            "Vazirmatn-SemiBold.ttf",
            "Vazirmatn-Bold.ttf",
        ),
    )
    plex = _register_family(
        "IBMPlexSans",
        (
            "IBMPlexSans-Regular.ttf",
            "IBMPlexSans-Medium.ttf",
            "IBMPlexSans-SemiBold.ttf",
            "IBMPlexSans-Bold.ttf",
        ),
    )
    _FONT_CACHE["fa"] = vazir
    _FONT_CACHE["en"] = plex
    _FONT_CACHE["loaded"] = True
    return vazir, plex


def register_vazirmatn() -> Optional[str]:
    """Backward-compatible: register fonts and return Vazirmatn family."""
    vazir, _plex = register_bundled_fonts()
    return vazir


def ui_font_family(language: str, vazirmatn_family: Optional[str] = None, en_family: Optional[str] = None) -> Optional[str]:
    vazir, plex = register_bundled_fonts()
    if language == "fa":
        return vazirmatn_family or vazir
    return en_family or plex


def apply_ui_font(
    language: str,
    vazirmatn_family: Optional[str] = None,
    widget=None,
    en_family: Optional[str] = None,
) -> None:
    """Apply bundled UI font to the plugin dock only — never change the global QGIS font."""
    from qgis.PyQt.QtGui import QFont
    from qgis.PyQt.QtWidgets import QWidget

    if widget is None:
        return

    lang = normalize_language(language) or "en"
    family = ui_font_family(lang, vazirmatn_family, en_family)
    # Compact dock typography — readable in narrow side panels.
    point_size = UI_POINT_SIZE
    font = QFont()
    if family:
        font = QFont(family, point_size)
        font.setStyleHint(QFont.SansSerif)
        font.setHintingPreference(QFont.PreferFullHinting)
        # Force family via stylesheet so EN does not keep a prior FA face on children.
        safe = family.replace("\\", "\\\\").replace('"', '\\"')
        widget.setStyleSheet(
            f'QWidget {{ font-family: "{safe}"; font-size: {point_size}pt; }}'
        )
    else:
        widget.setStyleSheet("")

    widget.setFont(font)
    # Propagate to children so labels/buttons/tables do not keep the previous face.
    if isinstance(widget, QWidget):
        for child in widget.findChildren(QWidget):
            child.setFont(font)
