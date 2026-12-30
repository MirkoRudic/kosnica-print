"""P3/V2: second start lets the running app take focus before /api/prikazi (PR4); restart frees the port (PR5).
Windows focus itself is checked only by hand on Windows."""
import os
import unittest
from unittest import mock

import appwindow
import prozor
from tests.helpers import serve

PORT = 9123


class DrugiStartTest(unittest.TestCase):
    def test_allow_foreground_before_show(self):
        import server
        self.assertTrue(hasattr(appwindow, "allow_foreground"), "appwindow mora biti >= 1.4 (moduli/)")
        srv = serve(PORT)
        redom = []
        try:
            with mock.patch.object(prozor.appwindow, "allow_foreground", create=True,
                                   side_effect=lambda pid: redom.append(("allow", pid))), \
                    mock.patch.object(prozor.appwindow, "show", side_effect=lambda *a, **k: redom.append(("show",))), \
                    mock.patch.dict(prozor.VLASTITI, {"da": True}):
                self.assertTrue(server.prikazi_postojeci("http://127.0.0.1:%d" % PORT))
        finally:
            srv.shutdown()
        self.assertEqual(redom, [("allow", os.getpid()), ("show",)])


STARI = r"""
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        b = json.dumps({"app": "Košnica Print", "pid": os.getpid()}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):   # /api/ugasi: answers ok, but never lets the port go
        self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"{}")
s = HTTPServer(("127.0.0.1", int(sys.argv[1])), H)
print("ok", flush=True)
s.serve_forever()
"""


class RestartTest(unittest.TestCase):
    def test_old_server_that_keeps_port_is_stopped(self):
        import subprocess
        import sys
        import server
        p = subprocess.Popen([sys.executable, "-c", STARI, str(PORT)], stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(p.stdout.readline().strip(), "ok")
            self.assertFalse(server.port_slobodan(PORT))
            self.assertTrue(server.ugasi_stari(PORT, cekaj=1.0))
            self.assertIsNotNone(p.wait(timeout=5), "stari proces i dalje živ")
            self.assertTrue(server.port_slobodan(PORT))
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()

    def test_free_port_returns_at_once(self):
        import time
        import server
        t = time.time()
        self.assertTrue(server.ugasi_stari(PORT, cekaj=15.0))
        self.assertLess(time.time() - t, 10)      # na Windows-u odbijena veza traje oko 2 s, a ima ih dve


if __name__ == "__main__":
    unittest.main()
