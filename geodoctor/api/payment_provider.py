# -*- coding: utf-8 -*-
"""PaymentProvider interface placeholder for server parity docs / future client hooks."""

from __future__ import annotations

from typing import Protocol


class PaymentProvider(Protocol):
    """Server-side concept mirrored here only as a typing boundary.

    Card data never passes through the plugin. Purchases open the system browser.
    """

    def gateway_name(self) -> str:
        ...
