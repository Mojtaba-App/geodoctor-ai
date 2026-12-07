# -*- coding: utf-8 -*-
"""API client FILL_IN guards (no network)."""

from __future__ import annotations

import unittest

from geodoctor.api.client import ApiError, GeoDoctorApiClient


class ApiClientFillInTests(unittest.TestCase):
    def test_empty_base_url(self):
        client = GeoDoctorApiClient("")
        with self.assertRaises(ApiError) as ctx:
            client.health()
        self.assertEqual(ctx.exception.code, "fill_in_api_url")

    def test_placeholder_base_url(self):
        client = GeoDoctorApiClient("https://FILL_IN_DOMAIN.ir/api/v1")
        with self.assertRaises(ApiError) as ctx:
            client.health()
        self.assertEqual(ctx.exception.code, "fill_in_api_url")


if __name__ == "__main__":
    unittest.main()
