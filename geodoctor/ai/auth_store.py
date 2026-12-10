# -*- coding: utf-8 -*-
"""Store/retrieve AI API keys via QgsAuthManager (never plain settings).

Falls back to a process-memory session key only when Auth Manager cannot
round-trip a key (common when the QGIS auth DB / master password is unset).
"""

from __future__ import annotations

from typing import Optional, Tuple

from qgis.core import QgsApplication, QgsAuthMethodConfig, QgsSettings

from ..core.settings_keys import KEY_AI_AUTHCFG
from .key_policy import KEY_STATE_NONE, KEY_STATE_SESSION, KEY_STATE_STORED

AUTH_CONFIG_NAME = "GeoDoctor AI provider key"

# Process-only fallback — never written to QgsSettings / project / disk by us.
_SESSION_API_KEY: str = ""


def get_session_api_key() -> str:
    return _SESSION_API_KEY


def set_session_api_key(api_key: str) -> None:
    global _SESSION_API_KEY
    _SESSION_API_KEY = api_key or ""


def clear_session_api_key() -> None:
    set_session_api_key("")


def get_authcfg_id(settings: Optional[QgsSettings] = None) -> str:
    settings = settings or QgsSettings()
    return str(settings.value(KEY_AI_AUTHCFG, "") or "").strip()


def clear_authcfg_id(settings: Optional[QgsSettings] = None) -> None:
    """Drop a stale authcfg pointer from plugin settings (not the auth DB itself)."""
    settings = settings or QgsSettings()
    settings.remove(KEY_AI_AUTHCFG)
    try:
        settings.sync()
    except Exception:
        pass


def _auth_manager():
    auth = QgsApplication.authManager()
    if auth is None:
        raise RuntimeError("QgsAuthManager is unavailable")
    try:
        if hasattr(auth, "isDisabled") and auth.isDisabled():
            raise RuntimeError("QGIS authentication system is disabled")
    except RuntimeError:
        raise
    except Exception:
        pass
    return auth


def _ensure_master_password(auth) -> None:
    """Prompt for the QGIS auth DB master password when needed."""
    try:
        if hasattr(auth, "masterPasswordIsSet") and auth.masterPasswordIsSet():
            return
    except Exception:
        pass
    try:
        if hasattr(auth, "setMasterPassword"):
            ok = auth.setMasterPassword(True)
            if ok is False:
                raise RuntimeError(
                    "QGIS master password is required. "
                    "Open Settings → Options → Authentication, set/unlock it, then retry."
                )
    except RuntimeError:
        raise
    except Exception:
        pass


def _config_known(auth, cfg_id: str) -> Optional[bool]:
    """Return True/False if enumerable; None if unknown (do not clear settings)."""
    if not cfg_id:
        return False
    try:
        ids = auth.configIds()
        if ids is not None:
            id_list = [str(x) for x in list(ids)]
            if not id_list:
                return None
            return cfg_id in id_list
    except Exception:
        pass
    try:
        available = auth.availableAuthMethodConfigs()
        if isinstance(available, dict):
            if not available:
                return None
            return cfg_id in available
    except Exception:
        pass
    return None


def _password_from_cfg(cfg: QgsAuthMethodConfig) -> str:
    pwd = str(cfg.config("password", "") or "")
    if pwd:
        return pwd
    try:
        mapping = cfg.configMap()
        if isinstance(mapping, dict):
            for key in ("password", "pass", "apikey", "api_key", "token"):
                if mapping.get(key):
                    return str(mapping.get(key) or "")
    except Exception:
        pass
    return ""


def _load_config(
    auth, cfg_id: str, full: bool = True
) -> Tuple[bool, QgsAuthMethodConfig]:
    """Load config; skip load only when id is positively unknown."""
    cfg = QgsAuthMethodConfig()
    known = _config_known(auth, cfg_id)
    if known is False:
        return False, cfg
    try:
        result = auth.loadAuthenticationConfig(cfg_id, cfg, full)
        ok = bool(result[0]) if isinstance(result, tuple) else bool(result)
        return ok, cfg
    except Exception:
        return False, QgsAuthMethodConfig()


def _read_key_direct(auth, cfg_id: str) -> str:
    """Read password for cfg_id without clearing settings pointers."""
    if not cfg_id:
        return ""
    ok, cfg = _load_config(auth, cfg_id, full=True)
    if not ok:
        return ""
    return _password_from_cfg(cfg)


def _store_config(auth, cfg: QgsAuthMethodConfig) -> str:
    """Handle QGIS storeAuthenticationConfig signature differences safely."""
    try:
        result = auth.storeAuthenticationConfig(cfg)
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(f"Failed to store authentication config: {exc}") from exc

    ok = False
    new_id = ""
    if isinstance(result, tuple):
        if len(result) >= 2:
            ok = bool(result[0])
            new_id = str(result[1] or "")
        elif len(result) == 1:
            ok = bool(result[0])
    else:
        ok = bool(result)

    if not new_id:
        try:
            new_id = str(cfg.id() or "")
        except Exception:
            new_id = ""
    if not ok:
        raise RuntimeError(
            "Failed to store authentication config. "
            "Set/unlock the QGIS Authentication master password, then retry."
        )
    if not new_id:
        raise RuntimeError("Auth config id missing after store")
    return new_id


def store_api_key(api_key: str, settings: Optional[QgsSettings] = None) -> str:
    """Create or update auth config; keep a session copy so Test works immediately."""
    settings = settings or QgsSettings()
    desired = api_key if api_key is not None else ""
    # Always keep a session copy so connection test works in this QGIS run even if
    # Auth Manager round-trip is flaky on the user's profile.
    set_session_api_key(desired)

    auth = _auth_manager()
    try:
        _ensure_master_password(auth)
    except RuntimeError as exc:
        # Session key still set — caller can continue with a warning.
        raise RuntimeError(
            f"{exc} A temporary in-memory key was kept for this QGIS session only."
        ) from exc

    cfg_id = get_authcfg_id(settings)
    cfg = QgsAuthMethodConfig()
    loaded = False
    if cfg_id:
        loaded, cfg = _load_config(auth, cfg_id, full=True)
        if not loaded:
            if _config_known(auth, cfg_id) is False:
                clear_authcfg_id(settings)
            cfg_id = ""
            cfg = QgsAuthMethodConfig()

    cfg.setName(AUTH_CONFIG_NAME)
    cfg.setMethod("Basic")
    cfg.setConfig("username", "api")
    cfg.setConfig("password", desired)

    persisted_id = ""
    if loaded and cfg_id:
        cfg.setId(cfg_id)
        try:
            updated = auth.updateAuthenticationConfig(cfg)
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(
                f"Failed to update authentication config: {exc}. "
                "A temporary in-memory key was kept for this QGIS session only."
            ) from exc
        if updated:
            persisted_id = cfg_id
        else:
            clear_authcfg_id(settings)
            cfg = QgsAuthMethodConfig()
            cfg.setName(AUTH_CONFIG_NAME)
            cfg.setMethod("Basic")
            cfg.setConfig("username", "api")
            cfg.setConfig("password", desired)

    if not persisted_id:
        try:
            persisted_id = _store_config(auth, cfg)
        except RuntimeError as exc:
            raise RuntimeError(
                f"{exc} A temporary in-memory key was kept for this QGIS session only."
            ) from exc
        settings.setValue(KEY_AI_AUTHCFG, persisted_id)
        try:
            settings.sync()
        except Exception:
            pass

    # Verify with a direct read — never via load_api_key() (that may clear pointers).
    read_back = _read_key_direct(auth, persisted_id)
    if desired and read_back != desired:
        # Keep session key; drop unreliable pointer so Test does not chase ghosts.
        clear_authcfg_id(settings)
        # Still success for this session — return empty cfg id to signal session-only.
        return ""

    return persisted_id


def load_api_key(settings: Optional[QgsSettings] = None) -> str:
    """Return API key from Auth Manager, else the in-memory session key."""
    settings = settings or QgsSettings()

    cfg_id = get_authcfg_id(settings)
    if cfg_id:
        try:
            auth = _auth_manager()
            try:
                _ensure_master_password(auth)
            except RuntimeError:
                auth = None
            if auth is not None:
                known = _config_known(auth, cfg_id)
                if known is False:
                    clear_authcfg_id(settings)
                else:
                    ok, cfg = _load_config(auth, cfg_id, full=True)
                    if ok:
                        pwd = _password_from_cfg(cfg)
                        if pwd:
                            set_session_api_key(pwd)
                            return pwd
                    # Do not clear on unknown/locked — keep pointer for later unlock.
        except RuntimeError:
            pass

    return get_session_api_key()


def has_stored_api_key(settings: Optional[QgsSettings] = None) -> bool:
    return bool(load_api_key(settings))


def api_key_storage_state(settings: Optional[QgsSettings] = None) -> str:
    """``stored`` / ``session`` / ``none`` without decrypting or prompting for the master password."""
    settings = settings or QgsSettings()
    cfg_id = get_authcfg_id(settings)
    if cfg_id:
        try:
            if _config_known(_auth_manager(), cfg_id) is not False:
                return KEY_STATE_STORED
        except RuntimeError:
            pass
    return KEY_STATE_SESSION if get_session_api_key() else KEY_STATE_NONE


def remove_api_key(settings: Optional[QgsSettings] = None) -> bool:
    """Forget the key: session copy, plugin pointer and the GeoDoctor auth config entry."""
    settings = settings or QgsSettings()
    clear_session_api_key()
    cfg_id = get_authcfg_id(settings)
    removed = True
    if cfg_id:
        try:
            auth = _auth_manager()
            if _config_known(auth, cfg_id) is not False:
                removed = bool(auth.removeAuthenticationConfig(cfg_id))
        except Exception:  # noqa: BLE001
            removed = False
        clear_authcfg_id(settings)
    return removed
