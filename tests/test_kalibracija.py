"""Calibration: the control sheet is printed with the current factor, so a new measurement corrects it, not replaces it."""
import unittest

from tests.helpers import H, fresh
import profili


class KalibracijaTest(unittest.TestCase):
    def setUp(self):
        self.c = fresh().app.test_client()

    def measure(self, s):
        """A printer that prints s times bigger measures the control ruler (150 mm * current factor)."""
        f = profili.faktor(profili.ucitaj())
        return round(150.0 * f * s, 1)

    def test_repeated_calibration_stays_correct(self):
        for s in (1.01, 0.985):
            fresh(); self.c = __import__("server").app.test_client()
            for _ in range(4):
                self.c.post("/api/kontrolni", json={}, headers=H)
                r = self.c.post("/api/kalibracija", json={"izmereno": self.measure(s)}, headers=H)
                self.assertEqual(r.status_code, 200)
                printed = 150.0 * profili.faktor(profili.ucitaj()) * s
                self.assertAlmostEqual(printed, 150.0, delta=0.15, msg=f"s={s}")

    def test_same_measurement_twice_is_the_same(self):
        """Clicking "Upiši meru" twice with the same number must not move the factor again (krug 2)."""
        self.c.post("/api/kontrolni", json={}, headers=H)  # the sheet is printed with the current factor
        izm = self.measure(1.03)
        a = self.c.post("/api/kalibracija", json={"izmereno": izm}, headers=H).get_json()["faktor"]
        b = self.c.post("/api/kalibracija", json={"izmereno": izm}, headers=H).get_json()["faktor"]
        self.assertEqual(a, b)

    def test_old_sheet_twice_is_the_same(self):
        """No control sheet printed since 1.5.0 (old sheet in the workshop): the same measure twice = same factor."""
        a = self.c.post("/api/kalibracija", json={"izmereno": 153}, headers=H).get_json()["faktor"]
        b = self.c.post("/api/kalibracija", json={"izmereno": 153}, headers=H).get_json()["faktor"]
        self.assertEqual(a, b)

    def test_total_factor_bounded(self):
        for _ in range(6):
            self.c.post("/api/kontrolni", json={}, headers=H)
            self.c.post("/api/kalibracija", json={"izmereno": 140}, headers=H)
        self.assertLessEqual(profili.faktor(profili.ucitaj()), 1.15)

    def test_absurd_measurement_refused(self):
        for izm in (1, 0, -5, 400):
            r = self.c.post("/api/kalibracija", json={"izmereno": izm}, headers=H)
            self.assertEqual(r.status_code, 400, izm)
        self.assertEqual(profili.faktor(profili.ucitaj()), 1.0)


if __name__ == "__main__":
    unittest.main()
