# -*- coding: utf-8 -*-
"""OpenAI-compatible HTTP AI provider using the QGIS network stack."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

from qgis.PyQt.QtCore import QByteArray, QEventLoop, QTimer, QUrl
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest
from qgis.core import QgsNetworkAccessManager

from .endpoint_urls import EndpointUrlError, chat_completions_url, models_url
from .errors import ProviderError
from .parse import parse_model_response
from .prompt import build_chat_messages
from .url_policy import parse_ai_endpoint


class UserHttpAIProvider:
    """Calls a user-configured OpenAI-compatible chat completions endpoint.

    Supports hosted APIs (HTTPS + optional key) and local servers (localhost HTTP,
    often without a key).
    """

    def __init__(
        self,
        base_url: str,
        model: str,
        api_key: Optional[str] = None,
        timeout_ms: int = 60000,
    ):
        normalized, _host = parse_ai_endpoint(base_url)
        self.base_url = normalized
        self.model = (model or "").strip()
        self.api_key = api_key or ""
        self.timeout_ms = timeout_ms

    def test_connection(self) -> dict:
        """Probe the provider without sending specification text.

        Tries GET /v1/models first, then a tiny chat completion if needed.
        Returns a structured result for UI localization (see connection_summary).
        Raises ProviderError on failure.
        """
        from .connection_summary import connection_result

        if not self.model:
            raise ProviderError("AI model name is required")

        try:
            models_endpoint = models_url(self.base_url)
        except EndpointUrlError as exc:
            raise ProviderError(str(exc)) from exc
        try:
            raw, status = self._request("GET", models_endpoint, body=None)
            if status and int(status) < 400:
                names = self._parse_model_ids(raw)
                if names and self.model not in names:
                    preview = ", ".join(names[:8])
                    return connection_result(
                        kind="models_missing_model",
                        status=int(status),
                        model=self.model,
                        model_count=len(names),
                        preview=preview,
                    )
                if names:
                    return connection_result(
                        kind="models_ok",
                        status=int(status),
                        model=self.model,
                        model_count=len(names),
                    )
                return connection_result(
                    kind="models_empty",
                    status=int(status),
                    model=self.model,
                )
        except ProviderError:
            # Fall through to a minimal chat probe — some servers omit /models.
            pass

        try:
            chat_url = chat_completions_url(self.base_url)
        except EndpointUrlError as exc:
            raise ProviderError(str(exc)) from exc
        body = {
            "model": self.model,
            "temperature": 0,
            "max_tokens": 1,
            "messages": [{"role": "user", "content": "ping"}],
        }
        _raw, status = self._request("POST", chat_url, body=body)
        return connection_result(
            kind="chat_ok",
            status=int(status) if status is not None else 200,
            model=self.model,
        )

    @staticmethod
    def _parse_model_ids(raw: str) -> List[str]:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return []
        if not isinstance(data, dict):
            return []
        items = data.get("data")
        if not isinstance(items, list):
            return []
        names: List[str] = []
        for item in items:
            if isinstance(item, dict) and item.get("id"):
                names.append(str(item["id"]))
        return names

    def extract_rules(
        self,
        specification_text: str,
        fields: List[Dict[str, str]],
        locale: str,
    ) -> Dict[str, Any]:
        if not self.model:
            raise ProviderError("AI model name is required")
        messages = build_chat_messages(specification_text, fields, locale)
        try:
            url = chat_completions_url(self.base_url)
        except EndpointUrlError as exc:
            raise ProviderError(str(exc)) from exc
        body: Dict[str, Any] = {
            "model": self.model,
            "temperature": 0,
            "messages": messages,
        }
        raw, _status = self._request("POST", url, body=body)
        try:
            envelope = json.loads(raw)
        except json.JSONDecodeError:
            return parse_model_response(raw)

        if isinstance(envelope, dict) and "choices" in envelope:
            try:
                content = envelope["choices"][0]["message"]["content"]
            except (KeyError, IndexError, TypeError) as exc:
                raise ProviderError(f"Unexpected AI envelope: {exc}") from exc
            return parse_model_response(content)
        return parse_model_response(raw)

    def _request(
        self, method: str, url: str, body: Optional[Dict[str, Any]]
    ) -> Tuple[str, Optional[int]]:
        request_origin = f"{urlparse(url).scheme}://{urlparse(url).netloc}".lower()
        request = QNetworkRequest(QUrl(url))
        request.setHeader(QNetworkRequest.ContentTypeHeader, "application/json")
        # Never follow redirects that could leak Authorization to another host.
        manual = getattr(QNetworkRequest, "ManualRedirectPolicy", 0)
        request.setAttribute(QNetworkRequest.RedirectPolicyAttribute, manual)
        if self.api_key:
            token = self.api_key.strip()
            if not token.lower().startswith("bearer "):
                token = f"Bearer {token}"
            request.setRawHeader(b"Authorization", token.encode("utf-8"))

        nam = QgsNetworkAccessManager.instance()
        method_u = (method or "GET").upper()
        if method_u == "POST":
            data = QByteArray(json.dumps(body or {}).encode("utf-8"))
            reply = nam.post(request, data)
        elif method_u == "GET":
            reply = nam.get(request)
        else:
            raise ProviderError(f"Unsupported HTTP method: {method_u}")

        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(reply.abort)
        timer.timeout.connect(loop.quit)
        reply.finished.connect(loop.quit)
        timer.start(self.timeout_ms)
        loop.exec_()

        try:
            if reply.error() != QNetworkReply.NoError:
                err = reply.errorString()
                raise ProviderError(f"AI network error: {err}")

            # Block credentialed cross-host redirects (ManualRedirectPolicy should avoid them).
            final = reply.attribute(QNetworkRequest.RedirectionTargetAttribute)
            if final is not None:
                raise ProviderError(
                    "AI endpoint redirected; refusing to follow with credentials."
                )

            payload = bytes(reply.readAll()).decode("utf-8", errors="replace")
            status = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)
            reply_url = reply.url().toString() if reply.url() else url
            reply_origin = (
                f"{urlparse(reply_url).scheme}://{urlparse(reply_url).netloc}".lower()
            )
            if (
                self.api_key
                and reply_origin
                and request_origin
                and reply_origin != request_origin
            ):
                raise ProviderError("Refusing to read AI response from a different host.")
            status_int = int(status) if status is not None else None
            if status_int is not None and status_int >= 400:
                raise ProviderError(f"AI HTTP {status_int}: {payload[:400]}")
            return payload, status_int
        finally:
            reply.deleteLater()
