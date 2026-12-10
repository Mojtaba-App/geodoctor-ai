# -*- coding: utf-8 -*-
"""Cloud API URL policy for production HTTPS and local loopback HTTP."""

from __future__ import annotations

import unittest

from geodoctor.core.api_config import (
    LOCAL_DEV_API_BASE_URL,
    PUBLIC_WEBSITE_URL,
    resolve_api_base_url,
    resolve_buy_credits_url,
    resolve_verification_url,
    validate_cloud_api_url,
    website_base_from_api_url,
)


class _FakeSettings:
    def __init__(self, values: dict):
        self._values = values

    def value(self, key, default=None):
        return self._values.get(key, default)


class CloudApiUrlPolicyTests(unittest.TestCase):
    def test_empty_ok(self):
        self.assertIsNone(validate_cloud_api_url(""))

    def test_https_ok(self):
        self.assertIsNone(validate_cloud_api_url("https://example.ir/api/v1"))

    def test_fill_in_rejected(self):
        self.assertIsNotNone(validate_cloud_api_url("https://FILL_IN_DOMAIN.ir/api/v1"))

    def test_http_remote_rejected(self):
        err = validate_cloud_api_url("http://evil.example/api/v1")
        self.assertIsNotNone(err)
        self.assertIn("HTTPS", err)

    def test_http_lan_rejected(self):
        self.assertIsNotNone(validate_cloud_api_url("http://192.168.1.10:8765/api/v1"))
        self.assertIsNotNone(validate_cloud_api_url("http://10.0.0.5/api/v1"))

    def test_http_loopback_ok(self):
        self.assertIsNone(validate_cloud_api_url(LOCAL_DEV_API_BASE_URL))
        self.assertIsNone(validate_cloud_api_url("http://localhost:8765/api/v1"))
        self.assertIsNone(validate_cloud_api_url("http://[::1]:8765/api/v1"))

    def test_credentials_rejected(self):
        self.assertIsNotNone(validate_cloud_api_url("https://user:pass@example.ir/api/v1"))

    def test_ftp_rejected(self):
        self.assertIsNotNone(validate_cloud_api_url("ftp://127.0.0.1/api/v1"))

    def test_website_base_from_api(self):
        self.assertEqual(
            website_base_from_api_url("http://127.0.0.1:8765/api/v1"),
            "http://127.0.0.1:8765",
        )
        self.assertEqual(
            website_base_from_api_url("https://Example.IR/api/v1"),
            "https://example.ir",
        )
        self.assertEqual(website_base_from_api_url(""), "")

    def test_buy_credits_local_vs_placeholder(self):
        from geodoctor.core.settings_keys import KEY_API_BASE_URL, KEY_DEV_MODE

        local = _FakeSettings(
            {
                KEY_DEV_MODE: True,
                KEY_API_BASE_URL: LOCAL_DEV_API_BASE_URL,
            }
        )
        self.assertEqual(
            resolve_buy_credits_url(local),
            "http://127.0.0.1:8765/dashboard/purchases",
        )
        off = _FakeSettings({KEY_DEV_MODE: False, KEY_API_BASE_URL: LOCAL_DEV_API_BASE_URL})
        self.assertEqual(resolve_buy_credits_url(off), PUBLIC_WEBSITE_URL)

    def test_developer_mode_defaults_to_local_api(self):
        from geodoctor.core.settings_keys import KEY_DEV_MODE

        on = _FakeSettings({KEY_DEV_MODE: True})
        self.assertEqual(resolve_api_base_url(on), LOCAL_DEV_API_BASE_URL.rstrip("/"))
        off = _FakeSettings({KEY_DEV_MODE: False})
        self.assertEqual(resolve_api_base_url(off), "")

    def test_verification_url_absolute_and_same_origin(self):
        api = "http://127.0.0.1:8765/api/v1"
        self.assertEqual(
            resolve_verification_url("/device", api),
            "http://127.0.0.1:8765/device",
        )
        self.assertEqual(
            resolve_verification_url("http://127.0.0.1:8765/device", api),
            "http://127.0.0.1:8765/device",
        )
        # Open-redirect attempt → forced back to local /device
        self.assertEqual(
            resolve_verification_url("https://evil.example/phish", api),
            "http://127.0.0.1:8765/device",
        )

    def test_developer_ui_hidden_in_release(self):
        from geodoctor.core.api_config import developer_ui_allowed
        from geodoctor.core.settings_keys import KEY_DEV_MODE

        off = _FakeSettings({KEY_DEV_MODE: False})
        self.assertFalse(developer_ui_allowed(off, environ={}))
        self.assertFalse(developer_ui_allowed(off, environ={"GEODOCTOR_DEV": "0"}))
        self.assertTrue(developer_ui_allowed(off, environ={"GEODOCTOR_DEV": "1"}))
        on = _FakeSettings({KEY_DEV_MODE: True})
        self.assertTrue(developer_ui_allowed(on, environ={}))


if __name__ == "__main__":
    unittest.main()
