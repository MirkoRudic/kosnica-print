import unittest
from helpers import fresh, H


class TaboviTest(unittest.TestCase):
    def setUp(self):
        self.s = fresh()
        self.c = self.s.app.test_client()

    def test_cuva_i_sece(self):
        r = self.c.get("/api/tabovi", headers=H).get_json()
        self.assertEqual(r["tabovi"], {})
        lista = [{"id": "t%d" % i, "sid": None} for i in range(12)]
        self.c.post("/api/tabovi", json={"tabovi": {"ramic": {"lista": lista, "akt": 20}, "zlo": {"lista": []}}}, headers=H)
        r = self.c.get("/api/tabovi", headers=H).get_json()["tabovi"]
        self.assertEqual(list(r), ["ramic"])
        self.assertEqual(len(r["ramic"]["lista"]), 8)
        self.assertEqual(r["ramic"]["akt"], 7)


if __name__ == "__main__":
    unittest.main()
