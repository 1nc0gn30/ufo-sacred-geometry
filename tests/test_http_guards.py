"""Loopback + traversal + input-clamp guards for the UFO geometry server.

Live-server tests run on an ephemeral port (never :8083): Host allowlisting,
trusted-origin CORS echo, 1 MiB body caps, malformed-input 400s, static
traversal rejection, generation-input clamping, and neutral security banners.
"""
import http.client
import json
import threading
import unittest

from ufo_sacred_geometry import ui_server as US
from ufo_sacred_geometry.ui_server import start_ui_server

GUARD_PORT = 18234


def _raw(method, target, host="127.0.0.1", origin=None, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", GUARD_PORT, timeout=10.0)
    hdrs = {"Host": host}
    if origin is not None:
        hdrs["Origin"] = origin
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        hdrs["Content-Type"] = "application/json"
        hdrs["Content-Length"] = str(len(data))
    try:
        conn.request(method, target, body=data, headers=hdrs)
        resp = conn.getresponse()
        payload = resp.read()
        headers = dict(resp.getheaders())
        status = resp.status
    except (BrokenPipeError, ConnectionResetError, http.client.HTTPException, OSError):
        status, payload, headers = "TRANSPORT-REFUSED", b"", {}
    conn.close()
    return status, headers, payload


class TestUfoHelpers(unittest.TestCase):
    def test_trusted_hosts(self):
        self.assertTrue(US._is_trusted_host("127.0.0.1:18234"))
        self.assertTrue(US._is_trusted_host("localhost"))
        self.assertTrue(US._is_trusted_host("[::1]:18234"))
        self.assertFalse(US._is_trusted_host("evil.example"))
        self.assertFalse(US._is_trusted_host("8.8.8.8"))
        self.assertFalse(US._is_trusted_host(""))
        self.assertFalse(US._is_trusted_host(None))

    def test_safe_rel(self):
        self.assertEqual(US._safe_rel("/index.html"), "index.html")
        self.assertEqual(US._safe_rel("/"), "")
        self.assertEqual(US._safe_rel("/../../etc/passwd"), "")
        self.assertEqual(US._safe_rel("/%2e%2e/%2e%2e/etc/passwd"), "")
        self.assertEqual(US._safe_rel("/C:/Windows/win.ini"), "")

    def test_sanitize_pattern(self):
        self.assertEqual(US._sanitize_pattern("flower_of_life"), "flower_of_life")
        self.assertEqual(US._sanitize_pattern("Milk-Hill_409"), "milk_hill_409")
        with self.assertRaises(US._BadInput):
            US._sanitize_pattern("../../etc/passwd")
        with self.assertRaises(US._BadInput):
            US._sanitize_pattern('x"; evil')

    def test_sanitize_params_clamps(self):
        p = US._sanitize_params({"rings": 9999, "radius": -5, "count": 10**9})
        self.assertEqual(p["rings"], 12)
        self.assertEqual(p["radius"], 0.1)
        self.assertEqual(p["count"], 5000)
        with self.assertRaises(US._BadInput):
            US._sanitize_params({"count": "abc"})
        with self.assertRaises(US._BadInput):
            US._sanitize_params({"turns": "lots"})
        with self.assertRaises(US._BadInput):
            US._sanitize_params(["not", "a", "dict"])
        self.assertEqual(US._sanitize_params(None), {})


class TestUfoLiveGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = start_ui_server(host="127.0.0.1", port=GUARD_PORT, quiet=True)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()

    def test_evil_host_403(self):
        status, _, _ = _raw("GET", "/health", host="evil.example")
        self.assertEqual(status, 403)
        status, _, _ = _raw("POST", "/api/generate", host="8.8.8.8", body="{}")
        self.assertEqual(status, 403)

    def test_evil_origin_post_403(self):
        status, _, _ = _raw("POST", "/api/generate", origin="https://evil.example",
                            body=json.dumps({"pattern": "flower_of_life"}))
        self.assertEqual(status, 403)

    def test_local_origin_post_ok(self):
        status, _, payload = _raw("POST", "/api/generate", origin="http://127.0.0.1:3000",
                                  body=json.dumps({"pattern": "seed_of_life", "parameters": {"radius": 40}}))
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(payload.decode())["status"], "success")

    def test_oversized_body_413(self):
        status, _, _ = _raw("POST", "/api/generate", body='{"pattern": "' + "x" * 1_100_000 + '"}')
        self.assertIn(status, (413, "TRANSPORT-REFUSED"))

    def test_malformed_and_nondict_400(self):
        status, _, _ = _raw("POST", "/api/generate", body="{nope")
        self.assertEqual(status, 400)
        status, _, _ = _raw("POST", "/api/generate", body="[1,2]")
        self.assertEqual(status, 400)

    def test_bad_pattern_and_params_400(self):
        status, _, _ = _raw("POST", "/api/generate",
                            body=json.dumps({"pattern": "../../etc/passwd"}))
        self.assertEqual(status, 400)
        status, _, _ = _raw("POST", "/api/generate",
                            body=json.dumps({"pattern": "flower_of_life",
                                             "parameters": {"rings": "lots"}}))
        self.assertEqual(status, 400)

    def test_dos_clamped(self):
        status, _, payload = _raw("POST", "/api/generate",
                                 body=json.dumps({"pattern": "sunflower_phyllotaxis",
                                                  "parameters": {"count": 10**12}}))
        self.assertEqual(status, 200)
        data = json.loads(payload.decode())
        self.assertLessEqual(data["stats"]["total_primitives"], 6000)

    def test_static_traversal_safe(self):
        status, _, payload = _raw("GET", "/../../etc/passwd")
        self.assertIn(status, (403, 404))
        self.assertNotIn(b"root:", payload)
        status, _, payload = _raw("GET", "/%2e%2e/%2e%2e/etc/passwd")
        self.assertIn(status, (403, 404))
        self.assertNotIn(b"root:", payload)

    def test_banner_and_security_headers(self):
        status, headers, _ = _raw("GET", "/api/presets")
        self.assertEqual(status, 200)
        self.assertTrue(headers.get("Server", "").startswith("SacredGeometry"))
        self.assertEqual(headers.get("Access-Control-Allow-Origin"), "http://127.0.0.1")
        self.assertEqual(headers.get("Vary"), "Origin")
        self.assertIn("nosniff", headers.get("X-Content-Type-Options", ""))
        self.assertIn("frame-ancestors", headers.get("Content-Security-Policy", ""))

    def test_trusted_origin_echoed(self):
        _, headers, _ = _raw("GET", "/health", origin="http://localhost:3000")
        self.assertEqual(headers.get("Access-Control-Allow-Origin"), "http://localhost:3000")


if __name__ == "__main__":
    unittest.main()
