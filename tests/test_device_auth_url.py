# -*- coding: utf-8 -*-
"""Device-login verification URL hardening (no network)."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock

from geodoctor.api.client import ApiError
from geodoctor.api.device_auth import run_device_login


class DeviceAuthUrlTests(unittest.TestCase):
    def test_rejects_unsafe_verification_url(self):
        client = MagicMock()
        client.base_url = ""
        client.create_device_code.return_value = {
            "device_code": "abc",
            "user_code": "ABCD1234",
            "verification_url": "https://evil.example/device",
            "expires_in": 60,
            "interval": 2,
        }
        with self.assertRaises(ApiError) as ctx:
            run_device_login(client, "test", on_user_code=lambda *_: None)
        self.assertEqual(ctx.exception.code, "invalid_verification_url")

    def test_resolves_relative_against_loopback_api(self):
        client = MagicMock()
        client.base_url = "http://127.0.0.1:8765/api/v1"
        client.create_device_code.return_value = {
            "device_code": "abc",
            "user_code": "ABCD1234",
            "verification_url": "/device",
            "expires_in": 60,
            "interval": 2,
        }
        client.poll_device_code.return_value = (
            200,
            {
                "access_token": "tok",
                "token_type": "Bearer",
                "expires_in": 3600,
                "scope": "account",
            },
        )
        seen = {}

        def on_code(user_code, verification_url, expires_in):
            seen["url"] = verification_url
            seen["code"] = user_code

        token = run_device_login(client, "test", on_user_code=on_code)
        self.assertEqual(token, "tok")
        self.assertEqual(seen["url"], "http://127.0.0.1:8765/device")
        self.assertEqual(seen["code"], "ABCD1234")


if __name__ == "__main__":
    unittest.main()
