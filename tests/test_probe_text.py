# -*- coding: utf-8 -*-
"""Connection-test error text stays short and does not fall through on auth."""

from __future__ import annotations

import unittest

from geodoctor.ai.probe_text import short_server_message, should_try_chat_after_models


class ProbeTextTests(unittest.TestCase):
    def test_strips_request_id_from_json(self):
        raw = (
            '{"error":{"message":"Invalid token (request id: abc123)","type":"api_provider_error"}}'
        )
        self.assertEqual(short_server_message(raw), "Invalid token")

    def test_auth_failure_does_not_start_a_second_request(self):
        self.assertFalse(should_try_chat_after_models("auth", 401))
        self.assertFalse(should_try_chat_after_models("timeout", None))
        self.assertFalse(should_try_chat_after_models("network", None))

    def test_missing_models_route_can_try_chat(self):
        self.assertTrue(should_try_chat_after_models("http", 404))
        self.assertFalse(should_try_chat_after_models("http", 400))


if __name__ == "__main__":
    unittest.main()
