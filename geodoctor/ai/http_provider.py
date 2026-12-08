# -*- coding: utf-8 -*-
"""OpenAI-compatible HTTP AI provider using the QGIS network stack."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from qgis.PyQt.QtCore import QByteArray, QEventLoop, QTimer, QUrl
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest
from qgis.core import QgsNetworkAccessManager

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

    def extract_rules(
        self,
        specification_text: str,
        fields: List[Dict[str, str]],
        locale: str,
    ) -> Dict[str, Any]:
        if not self.model:
            raise ProviderError("AI model name is required")
        messages = build_chat_messages(specification_text, fields, locale)
        url = self.base_url
        if not url.endswith("/chat/completions"):
            if url.endswith("/v1"):
                url = url + "/chat/completions"
            elif "/chat/completions" not in url:
                url = url + "/v1/chat/completions"

        body: Dict[str, Any] = {
            "model": self.model,
            "temperature": 0,
            "messages": messages,
        }
        raw = self._post_json(url, body)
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

    def _post_json(self, url: str, body: Dict[str, Any]) -> str:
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
        data = QByteArray(json.dumps(body).encode("utf-8"))
        reply = nam.post(request, data)

        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(reply.abort)
        timer.timeout.connect(loop.quit)
        reply.finished.connect(loop.quit)
        timer.start(self.timeout_ms)
        loop.exec_()

        if reply.error() != QNetworkReply.NoError:
            err = reply.errorString()
            reply.deleteLater()
            raise ProviderError(f"AI network error: {err}")

        # Block credentialed cross-host redirects (ManualRedirectPolicy should avoid them).
        final = reply.attribute(QNetworkRequest.RedirectionTargetAttribute)
        if final is not None:
            reply.deleteLater()
            raise ProviderError("AI endpoint redirected; refusing to follow with credentials.")

        payload = bytes(reply.readAll()).decode("utf-8", errors="replace")
        status = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)
        reply_url = reply.url().toString() if reply.url() else url
        reply_origin = f"{urlparse(reply_url).scheme}://{urlparse(reply_url).netloc}".lower()
        if self.api_key and reply_origin and request_origin and reply_origin != request_origin:
            reply.deleteLater()
            raise ProviderError("Refusing to read AI response from a different host.")
        reply.deleteLater()
        if status and int(status) >= 400:
            raise ProviderError(f"AI HTTP {status}: {payload[:400]}")
        return payload
