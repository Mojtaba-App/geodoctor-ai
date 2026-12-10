# -*- coding: utf-8 -*-
"""AI provider errors."""


class ProviderError(Exception):
    """Raised when the AI provider is unavailable or returns unusable data."""

    def __init__(self, message: str = "", kind: str = "error", status: int = None):
        super().__init__(message)
        self.kind = kind
        self.status = status
