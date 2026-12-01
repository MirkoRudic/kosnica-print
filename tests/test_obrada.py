"""Image processing: the clarity slider has no hole at 30 (QA 2026-12-01 A2)."""
import unittest

import numpy as np
from PIL import Image

from tests.helpers import fresh  # noqa: F401  (path)
from obrada import PRESETI, Podesavanja, primeni_preset


def slika():
    rng = np.random.default_rng(1)
    a = (rng.random((120, 160, 3)) * 60 + np.linspace(60, 190, 160)[None, :, None]).astype(np.uint8)
    return Image.fromarray(a)


def promena(a, b):
    return float(np.abs(np.asarray(a, np.float32) - np.asarray(b, np.float32)).mean())


class JasnocaTest(unittest.TestCase):
    def test_monotonic_no_hole(self):
        im = slika()
        d = [promena(im, primeni_preset(im, Podesavanja(preset="original", jasnoca=j))) for j in (20, 29, 30, 31, 40)]
        self.assertTrue(all(x < y for x, y in zip(d, d[1:])), d)

    def test_default_matches_preset_thumbnail(self):
        im = slika()
        self.assertEqual(promena(primeni_preset(im, Podesavanja(preset="original")), PRESETI["original"][1](im)), 0.0)


if __name__ == "__main__":
    unittest.main()
