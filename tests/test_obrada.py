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


class RasterTest(unittest.TestCase):
    """Preview works on a 1400 px copy, the print on the full image: the raster must look the same (A3)."""
    def test_preview_and_print_same_dot_size(self):
        from obrada import _raster
        big = slika().resize((2800, 2100))
        small = big.resize((1400, 1050), Image.LANCZOS)
        a = np.asarray(_raster(small).convert("L").resize((700, 525), Image.LANCZOS), np.float32)
        b = np.asarray(_raster(big).convert("L").resize((700, 525), Image.LANCZOS), np.float32)
        # dot period through the mean autocorrelation along a row
        def period(x):
            r = x.mean(0) - x.mean()
            f = np.abs(np.fft.rfft(r))
            f[:3] = 0
            return int(np.argmax(f))
        self.assertLessEqual(abs(period(a) - period(b)), 2, (period(a), period(b)))
