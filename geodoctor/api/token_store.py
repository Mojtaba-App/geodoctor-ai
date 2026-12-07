# -*- coding: utf-8 -*-
"""Store GeoDoctor API bearer tokens via QgsAuthManager (never plain settings)."""

from __future__ import annotations

from typing import Optional

from qgis.core import QgsApplication, QgsAuthMethodConfig, QgsSettings

from ..core.settings_keys import KEY_API_AUTHCFG

METHOD = "Basic"


def get_authcfg_id(settings: Optional[QgsSettings] = None) -> str:
    settings = settings or QgsSettings()
    return str(settings.value(KEY_API_AUTHCFG, "") or "")


def store_access_token(token: str, settings: Optional[QgsSettings] = None) -> str:
    """Persist opaque bearer token as Auth Manager password field."""
    settings = settings or QgsSettings()
    am = QgsApplication.authManager()
    cfg = QgsAuthMethodConfig()
    cfg_id = get_authcfg_id(settings)
    if cfg_id:
        am.loadAuthenticationConfig(cfg_id, cfg, True)
    cfg.setName("GeoDoctor API token")
    cfg.setMethod(METHOD)
    cfg.setConfig("username", "geodoctor")
    cfg.setConfig("password", token)
    if cfg_id and cfg.id():
        am.updateAuthenticationConfig(cfg)
        return cfg_id
    ok, new_id = am.storeAuthenticationConfig(cfg)
    if not ok or not new_id:
        raise RuntimeError("Failed to store API token in QgsAuthManager")
    settings.setValue(KEY_API_AUTHCFG, new_id)
    return new_id


def load_access_token(settings: Optional[QgsSettings] = None) -> str:
    settings = settings or QgsSettings()
    cfg_id = get_authcfg_id(settings)
    if not cfg_id:
        return ""
    am = QgsApplication.authManager()
    cfg = QgsAuthMethodConfig()
    if not am.loadAuthenticationConfig(cfg_id, cfg, True):
        return ""
    return str(cfg.config("password", "") or "")


def clear_access_token(settings: Optional[QgsSettings] = None) -> None:
    settings = settings or QgsSettings()
    cfg_id = get_authcfg_id(settings)
    if cfg_id:
        QgsApplication.authManager().removeAuthenticationConfig(cfg_id)
    settings.remove(KEY_API_AUTHCFG)
