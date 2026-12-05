"""P3/V2: second start lets the running app take focus before /api/prikazi (PR4); restart frees the port (PR5).
Windows focus itself is checked only by hand on Windows."""
import os
import unittest
from unittest import mock

import appwindow
import prozor
from tests.helpers import serve

PORT = 9118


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


if __name__ == "__main__":
    unittest.main()
