# -*- coding: utf-8 -*-
"""AIProvider adapters."""

from .errors import ProviderError
from .parse import normalize_ruleset, parse_model_response

__all__ = [
    "ProviderError",
    "UserHttpAIProvider",
    "normalize_ruleset",
    "parse_model_response",
]


def __getattr__(name: str):
    if name == "UserHttpAIProvider":
        from .http_provider import UserHttpAIProvider

        return UserHttpAIProvider
    raise AttributeError(name)
