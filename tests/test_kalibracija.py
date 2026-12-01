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
                r = self.c.post("/api/kalibracija", json={"izmereno": self.measure(s)}, headers=H)
                self.assertEqual(r.status_code, 200)
                printed = 150.0 * profili.faktor(profili.ucitaj()) * s
                self.assertAlmostEqual(printed, 150.0, delta=0.15, msg=f"s={s}")

    def test_absurd_measurement_refused(self):
        for izm in (1, 0, -5, 400):
            r = self.c.post("/api/kalibracija", json={"izmereno": izm}, headers=H)
            self.assertEqual(r.status_code, 400, izm)
        self.assertEqual(profili.faktor(profili.ucitaj()), 1.0)


if __name__ == "__main__":
    unittest.main()
