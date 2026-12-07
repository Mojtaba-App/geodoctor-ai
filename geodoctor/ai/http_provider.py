# -*- coding: utf-8 -*-
"""OpenAI-compatible HTTP AI provider using the QGIS network stack."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from qgis.PyQt.QtCore import QByteArray, QEventLoop, QTimer, QUrl
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest
from qgis.core import QgsApplication, QgsNetworkAccessManager

from .errors import ProviderError
from .parse import parse_model_response
from .prompt import build_chat_messages


class UserHttpAIProvider:
    """Calls a user-configured OpenAI-compatible chat completions endpoint."""

    def __init__(
        self,
        base_url: str,
        model: str,
        api_key: Optional[str] = None,
        timeout_ms: int = 60000,
    ):
        self.base_url = (base_url or "").rstrip("/")
        self.model = model or "gpt-4o-mini"
        self.api_key = api_key or ""
        self.timeout_ms = timeout_ms

    def extract_rules(
        self,
        specification_text: str,
        fields: List[Dict[str, str]],
        locale: str,
    ) -> Dict[str, Any]:
        if not self.base_url:
            raise ProviderError("AI base URL is not configured")
        messages = build_chat_messages(specification_text, fields, locale)
        url = self.base_url
        if not url.endswith("/chat/completions"):
            # Accept either full path or host root
            if url.endswith("/v1"):
                url = url + "/chat/completions"
            elif "/chat/completions" not in url:
                url = url + "/v1/chat/completions"

        # No vendor-specific response_format — keeps Ollama/local OpenAI-compat working.
        body = {
            "model": self.model,
            "temperature": 0,
            "messages": messages,
        }
        raw = self._post_json(url, body)
        # OpenAI-style envelope or raw JSON ruleset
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
        request = QNetworkRequest(QUrl(url))
        request.setHeader(QNetworkRequest.ContentTypeHeader, "application/json")
        request.setAttribute(QNetworkRequest.RedirectPolicyAttribute, QNetworkRequest.NoLessSafeRedirectPolicy)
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

        payload = bytes(reply.readAll()).decode("utf-8", errors="replace")
        status = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)
        reply.deleteLater()
        if status and int(status) >= 400:
            raise ProviderError(f"AI HTTP {status}: {payload[:400]}")
        return payload
