# -*- coding: utf-8 -*-
"""Store/retrieve AI API keys via QgsAuthManager (never plain settings)."""

from __future__ import annotations

from typing import Optional

from qgis.core import QgsApplication, QgsAuthMethodConfig, QgsSettings

from ..core.settings_keys import KEY_AI_AUTHCFG

AUTH_CONFIG_NAME = "GeoDoctor AI provider key"


def get_authcfg_id(settings: Optional[QgsSettings] = None) -> str:
    settings = settings or QgsSettings()
    return str(settings.value(KEY_AI_AUTHCFG, "") or "")


def store_api_key(api_key: str, settings: Optional[QgsSettings] = None) -> str:
    """Create or update a Basic auth config holding the API key as password."""
    settings = settings or QgsSettings()
    auth = QgsApplication.authManager()
    if auth is None:
        raise RuntimeError("QgsAuthManager is unavailable")

    cfg_id = get_authcfg_id(settings)
    cfg = QgsAuthMethodConfig()
    loaded = False
    if cfg_id:
        try:
            result = auth.loadAuthenticationConfig(cfg_id, cfg, True)
            loaded = bool(result[0]) if isinstance(result, tuple) else bool(result)
        except Exception:
            loaded = False
            cfg = QgsAuthMethodConfig()

    cfg.setName(AUTH_CONFIG_NAME)
    cfg.setMethod("Basic")
    cfg.setConfig("username", "api")
    cfg.setConfig("password", api_key)

    if loaded and cfg_id:
        cfg.setId(cfg_id)
        if not auth.updateAuthenticationConfig(cfg):
            raise RuntimeError("Failed to update authentication config")
        return cfg_id

    # storeAuthenticationConfig signatures vary by QGIS build
    try:
        ok, new_id = auth.storeAuthenticationConfig(cfg)
    except (TypeError, ValueError):
        ok = auth.storeAuthenticationConfig(cfg)
        new_id = cfg.id()
    if not ok:
        raise RuntimeError("Failed to store authentication config")
    new_id = new_id or cfg.id()
    if not new_id:
        raise RuntimeError("Auth config id missing after store")
    settings.setValue(KEY_AI_AUTHCFG, new_id)
    return new_id


def load_api_key(settings: Optional[QgsSettings] = None) -> str:
    settings = settings or QgsSettings()
    cfg_id = get_authcfg_id(settings)
    if not cfg_id:
        return ""
    auth = QgsApplication.authManager()
    if auth is None:
        return ""
    cfg = QgsAuthMethodConfig()
    try:
        result = auth.loadAuthenticationConfig(cfg_id, cfg, True)
        ok = bool(result[0]) if isinstance(result, tuple) else bool(result)
    except Exception:
        return ""
    if not ok:
        return ""
    return str(cfg.config("password", "") or "")
