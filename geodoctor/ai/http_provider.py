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
from .probe_text import short_server_message, should_try_chat_after_models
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

    def test_connection(self, is_cancelled=None, on_reply=None) -> dict:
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
            raw, status = self._request(
                "GET", models_endpoint, body=None, is_cancelled=is_cancelled, on_reply=on_reply
            )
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
        except ProviderError as exc:
            # A rejected key or a timeout is already an answer. Only a missing
            # /models route should spend another request on a chat probe.
            if not should_try_chat_after_models(exc.kind, exc.status):
                raise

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
        _raw, status = self._request(
            "POST", chat_url, body=body, is_cancelled=is_cancelled, on_reply=on_reply
        )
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
        is_cancelled=None,
        on_reply=None,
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
        raw, _status = self._request(
            "POST", url, body=body, is_cancelled=is_cancelled, on_reply=on_reply
        )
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
        self,
        method: str,
        url: str,
        body: Optional[Dict[str, Any]],
        is_cancelled=None,
        on_reply=None,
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
            request.setRawHeader(b"Authorization", QByteArray(token.encode("utf-8")))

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
        timed_out = {"v": False}

        def _on_timeout() -> None:
            timed_out["v"] = True
            reply.abort()

        timer.timeout.connect(_on_timeout)
        timer.timeout.connect(loop.quit)
        reply.finished.connect(loop.quit)
        if on_reply is not None:
            on_reply(reply)
        timer.start(self.timeout_ms)
        loop.exec_()

        try:
            payload = bytes(reply.readAll()).decode("utf-8", errors="replace")
            status = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)
            status_int = int(status) if status is not None else None
            final = reply.attribute(QNetworkRequest.RedirectionTargetAttribute)
            if _is_real_redirect(final):
                raise ProviderError(
                    "AI endpoint redirected; refusing to follow with credentials.",
                    kind="redirect",
                    status=status_int,
                )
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
                raise ProviderError(
                    "Refusing to read AI response from a different host.",
                    kind="redirect",
                    status=status_int,
                )
            if is_cancelled is not None and is_cancelled():
                raise ProviderError("cancelled", kind="cancelled", status=status_int)
            if timed_out["v"]:
                raise ProviderError(
                    "The server did not answer in time.",
                    kind="timeout",
                    status=status_int,
                )
            if reply.error() != QNetworkReply.NoError or (
                status_int is not None and status_int >= 400
            ):
                detail = short_server_message(payload) or (reply.errorString() or "").strip()
                kind = "http"
                if status_int in (401, 403) or _looks_like_auth(detail):
                    kind = "auth"
                elif status_int is None:
                    kind = "network"
                raise ProviderError(detail or "AI request failed", kind=kind, status=status_int)
            return payload, status_int
        finally:
            reply.deleteLater()


def _is_real_redirect(final) -> bool:
    """Ignore the empty redirect attribute Qt returns when nothing redirected."""
    if final is None:
        return False
    is_valid = getattr(final, "isValid", None)
    is_empty = getattr(final, "isEmpty", None)
    if callable(is_valid) and not is_valid():
        return False
    if callable(is_empty) and is_empty():
        return False
    return True


def _looks_like_auth(detail: str) -> bool:
    text = (detail or "").lower()
    return any(
        token in text
        for token in ("invalid token", "unauthorized", "authentication", "api key")
    )
