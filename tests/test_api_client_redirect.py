# -*- coding: utf-8 -*-
"""The API client must never follow redirects (Authorization would leak to the target)."""

from __future__ import annotations

import http.server
import threading
import unittest

from geodoctor.api.client import ApiError, GeoDoctorApiClient
from geodoctor.core.version import PLUGIN_VERSION


class _Recorder:
    def __init__(self):
        self.target_hits = []
        self.api_headers = []


def _serve(handler_cls):
    server = http.server.HTTPServer(("127.0.0.1", 0), handler_cls)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


class RedirectBlockedTests(unittest.TestCase):
    def setUp(self):
        rec = _Recorder()
        self.rec = rec

        class Target(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                rec.target_hits.append(self.headers.get("Authorization"))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b"{}")

            def log_message(self, *args):
                pass

        self.target = _serve(Target)
        target_url = f"http://localhost:{self.target.server_port}/steal"

        class Api(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                rec.api_headers.append(dict(self.headers))
                if self.path.endswith("/health"):
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(b'{"ok":true}')
                    return
                self.send_response(302)
                self.send_header("Location", target_url)
                self.end_headers()

            def log_message(self, *args):
                pass

        self.api = _serve(Api)
        self.base = f"http://127.0.0.1:{self.api.server_port}/api/v1"

    def tearDown(self):
        for srv in (self.api, self.target):
            srv.shutdown()
            srv.server_close()

    def test_redirect_not_followed_and_token_not_leaked(self):
        client = GeoDoctorApiClient(self.base, "fake-test-token", timeout=5)
        with self.assertRaises(ApiError) as ctx:
            client.me()
        self.assertEqual(ctx.exception.code, "redirect_blocked")
        self.assertEqual(ctx.exception.status, 302)
        self.assertEqual(self.rec.target_hits, [])

    def test_normal_request_and_user_agent_version(self):
        client = GeoDoctorApiClient(self.base, timeout=5)
        self.assertEqual(client.health(), {"ok": True})
        self.assertEqual(
            self.rec.api_headers[-1].get("User-Agent"),
            f"GeoDoctorAI-QGIS/{PLUGIN_VERSION}",
        )


if __name__ == "__main__":
    unittest.main()
