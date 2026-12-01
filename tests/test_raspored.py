"""The orientation is chosen with the ruler's 22 mm already taken off (QA 2026-12-01 A4)."""
import unittest

from tests.helpers import fresh  # noqa: F401  (path)
import tabak
from obrada import Ram

T = {"sirina": 210.0, "visina": 297.0, "ivica": 10.0, "razmak": 12.0, "lenjir": True, "lenjir_duzina": 150.0}


def best_by_hand(ram, t):
    out = 0
    for usp in (False, True):
        w = ram.puna_v if usp else ram.puna_s
        h = ram.puna_s if usp else ram.puna_v
        k = int((t["sirina"] - 2 * t["ivica"] + t["razmak"]) // (w + t["razmak"]))
        r = int((t["visina"] - 2 * t["ivica"] - (22 if t["lenjir"] else 0) + t["razmak"]) // (h + t["razmak"]))
        out = max(out, k * r)
    return out


class RasporedTest(unittest.TestCase):
    def test_known_case(self):
        ram = Ram(naziv="x", prozor_s=28, prozor_v=46, rez_s=31, rez_v=49)
        self.assertEqual(tabak.raspored(ram, T)["po_tabaku"], best_by_hand(ram, T))

    def test_never_fewer_than_possible(self):
        bad = []
        for rs in range(30, 80, 3):
            for rv in range(30, 80, 3):
                ram = Ram(naziv="x", prozor_s=rs - 3, prozor_v=rv - 3, rez_s=rs, rez_v=rv)
                for lenj in (True, False):
                    t = {**T, "lenjir": lenj}
                    if tabak.raspored(ram, t)["po_tabaku"] < best_by_hand(ram, t):
                        bad.append((rs, rv, lenj))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
