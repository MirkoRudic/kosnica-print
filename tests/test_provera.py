"""L2/F4: provera.py only reads — it does not change margin, spacing or the chosen frame."""
import os
import subprocess
import sys
import unittest

import profili
from tests.helpers import ROOT, serve

PORT = 9118


class ProveraTest(unittest.TestCase):
    def test_check_changes_no_settings(self):
        srv = serve(PORT)
        try:
            d = profili.ucitaj()
            d["ramovi"].append(dict(d["ramovi"][0], naziv="Drugi"))
            d["izabrani_ram"] = len(d["ramovi"]) - 1
            d["tabak"].update(ivica=10.0, razmak=12.0)
            profili.sacuvaj(d)
            pre = profili.ucitaj()
            izlaz = subprocess.run([sys.executable, str(ROOT / "provera.py")], capture_output=True, text=True,
                                   timeout=60, env=dict(os.environ, PORT=str(PORT)))
            self.assertNotIn("PROVERI", izlaz.stdout, izlaz.stdout)
            posle = profili.ucitaj()
            self.assertEqual(posle["tabak"], pre["tabak"])
            self.assertEqual(posle["izabrani_ram"], pre["izabrani_ram"])
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
