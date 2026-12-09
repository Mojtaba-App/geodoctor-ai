# -*- coding: utf-8 -*-
"""API client guard tests (no network required)."""

from __future__ import annotations

import unittest

from geodoctor.api.client import ApiError, GeoDoctorApiClient


class ApiClientFillInTests(unittest.TestCase):
    def test_empty_base_url(self):
        """Empty base URL must raise api_unavailable (service not yet configured)."""
        client = GeoDoctorApiClient("")
        with self.assertRaises(ApiError) as ctx:
            client.health()
        self.assertEqual(ctx.exception.code, "api_unavailable")

    def test_placeholder_base_url(self):
        """FILL_IN placeholder URL must raise invalid_api_url."""
        client = GeoDoctorApiClient("https://FILL_IN_DOMAIN.ir/api/v1")
        with self.assertRaises(ApiError) as ctx:
            client.health()
        self.assertEqual(ctx.exception.code, "invalid_api_url")

    def test_http_remote_rejected(self):
        client = GeoDoctorApiClient("http://evil.example/api/v1")
        with self.assertRaises(ApiError) as ctx:
            client.health()
        self.assertEqual(ctx.exception.code, "invalid_api_url")


if __name__ == "__main__":
    unittest.main()

