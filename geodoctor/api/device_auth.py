# -*- coding: utf-8 -*-
"""Device-code login helper (poll until approved or expired)."""

from __future__ import annotations

import time
from typing import Callable, Optional

from ..core.api_config import resolve_verification_url
from .client import ApiError, GeoDoctorApiClient


def run_device_login(
    client: GeoDoctorApiClient,
    client_name: str,
    on_user_code: Callable[[str, str, int], None],
    should_cancel: Optional[Callable[[], bool]] = None,
    max_wait_seconds: int = 600,
) -> str:
    """Return access_token after browser approval.

    on_user_code(user_code, verification_url, expires_in)
    """
    issued = client.create_device_code(client_name)
    device_code = str(issued["device_code"])
    user_code = str(issued["user_code"])
    verification = resolve_verification_url(
        str(issued.get("verification_url") or "/device"),
        client.base_url,
    )
    if not verification:
        raise ApiError(
            "Device verification URL is missing or unsafe.",
            code="invalid_verification_url",
        )
    expires_in = int(issued.get("expires_in") or 600)
    interval = max(2, int(issued.get("interval") or 3))
    on_user_code(user_code, verification, expires_in)

    deadline = time.time() + min(max_wait_seconds, expires_in)
    while time.time() < deadline:
        if should_cancel and should_cancel():
            raise ApiError("Cancelled", code="cancelled")
        status, data = client.poll_device_code(device_code)
        if status == 202 or data.get("status") == "pending":
            try:
                from qgis.PyQt.QtWidgets import QApplication

                QApplication.processEvents()
            except Exception:
                pass
            time.sleep(interval)
            continue
        token = str(data.get("access_token") or "")
        if not token:
            raise ApiError("Empty token", code="empty_token")
        return token
    raise ApiError("Device code expired", code="expired")
