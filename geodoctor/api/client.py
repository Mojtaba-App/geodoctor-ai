# -*- coding: utf-8 -*-
"""HTTPS JSON client for GeoDoctor /api/v1 (no card data, no secrets in logs)."""

from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request
from typing import Any, Dict, Optional, Tuple


class ApiError(Exception):
    def __init__(self, message: str, status: int = 0, code: str = "api_error"):
        super().__init__(message)
        self.status = status
        self.code = code


class GeoDoctorApiClient:
    def __init__(self, base_url: str, access_token: str = "", timeout: int = 30):
        self.base_url = (base_url or "").rstrip("/")
        self.access_token = access_token or ""
        self.timeout = timeout

    def _url(self, path: str) -> str:
        if not self.base_url:
            raise ApiError(
                "FILL_IN: set API base URL in Settings (https://YOUR_DOMAIN/api/v1)",
                code="fill_in_api_url",
            )
        if "FILL_IN" in self.base_url:
            raise ApiError(
                "FILL_IN: replace placeholder API URL with your production HTTPS domain",
                code="fill_in_api_url",
            )
        return self.base_url + path

    def _request(
        self,
        method: str,
        path: str,
        body: Optional[dict] = None,
        auth: bool = False,
    ) -> Tuple[int, Dict[str, Any]]:
        data = None
        headers = {
            "Accept": "application/json",
            "User-Agent": "GeoDoctorAI-QGIS/0.7",
        }
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if auth:
            if not self.access_token:
                raise ApiError("Not signed in", status=401, code="unauthorized")
            headers["Authorization"] = f"Bearer {self.access_token}"
        req = urllib.request.Request(self._url(path), data=data, headers=headers, method=method)
        ctx = ssl.create_default_context()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=ctx) as resp:
                raw = resp.read().decode("utf-8") if resp.length != 0 else ""
                status = getattr(resp, "status", 200) or 200
                if not raw:
                    return status, {}
                parsed = json.loads(raw)
                return status, parsed if isinstance(parsed) else {}
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw) if raw else {}
            except json.JSONDecodeError:
                payload = {}
            err = payload.get("error") if isinstance(payload, dict) else None
            code = err.get("code", "http_error") if isinstance(err, dict) else "http_error"
            msg = err.get("message", str(e)) if isinstance(err, dict) else str(e)
            raise ApiError(msg, status=e.code, code=str(code)) from e
        except urllib.error.URLError as e:
            raise ApiError(f"Network error: {e.reason}", code="network_error") from e

    def health(self) -> dict:
        _status, data = self._request("GET", "/health")
        return data

    def create_device_code(self, client_name: str, client_version: str = "0.7.0") -> dict:
        _s, data = self._request(
            "POST",
            "/auth/device/code",
            {"client_name": client_name, "client_version": client_version},
        )
        return data

    def poll_device_code(self, device_code: str) -> Tuple[int, dict]:
        return self._request("POST", "/auth/device/poll", {"device_code": device_code})

    def logout(self) -> None:
        try:
            self._request("POST", "/auth/logout", {}, auth=True)
        except ApiError:
            pass

    def me(self) -> dict:
        _s, data = self._request("GET", "/account/me", auth=True)
        return data

    def create_job(self, job_type: str, payload: dict, idempotency_key: Optional[str] = None) -> dict:
        body: Dict[str, Any] = {"type": job_type, "payload": payload}
        if idempotency_key:
            body["idempotency_key"] = idempotency_key
        _s, data = self._request("POST", "/jobs", body, auth=True)
        return data

    def get_job(self, job_id: str) -> dict:
        _s, data = self._request("GET", f"/jobs/{job_id}", auth=True)
        return data

    def create_payment_order(self, pack_code: str) -> dict:
        _s, data = self._request("POST", "/payments/orders", {"pack_code": pack_code}, auth=True)
        return data
