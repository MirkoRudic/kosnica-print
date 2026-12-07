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


class PdfTest(unittest.TestCase):
    def _pdf(self, w_mm, h_mm, rect_mm):
        import pymupdf
        from tests.helpers import D
        D.mkdir(parents=True, exist_ok=True)
        put = str(D / f"sken_{w_mm}.pdf")
        doc = pymupdf.open(); pt = 72 / 25.4
        pg = doc.new_page(width=w_mm * pt, height=h_mm * pt)
        x0, y0, x1, y1 = [v * pt for v in rect_mm]
        pg.draw_rect(pymupdf.Rect(x0, y0, x1, y1), color=(0.1, 0.1, 0.1), fill=(0.1, 0.1, 0.1))
        doc.save(put); doc.close()
        return put

    def test_big_page_limited(self):
        """A 583x825 mm page is not rendered at 400 dpi (9000x13000 px, >1 GB) (C1)."""
        from obrada import MAX_PDF_PX, ucitaj
        im = ucitaj(self._pdf(583, 825, (50, 50, 533, 775)))
        self.assertLessEqual(max(im.size), MAX_PDF_PX)

    def test_white_scanner_edge_removed(self):
        """SPEC: the white scanner edge is taken off - no white band left around the photo (C5)."""
        from obrada import ucitaj
        im = ucitaj(self._pdf(210, 297, (60, 80, 150, 200)))
        a = np.asarray(im.convert("L"))
        for kraj in (a[0, :], a[-1, :], a[:, 0], a[:, -1]):
            self.assertLess(float(kraj.mean()), 100.0)


class ObreziRubTest(unittest.TestCase):
    """Beli rub skenera se skida, ali deo crteža ispod linije okvira ostaje (bojanka, 07.12.2026)."""
    def test_logo_below_frame_line_stays(self):
        from PIL import Image, ImageDraw
        from obrada import obrezi_rub
        im = Image.new("RGB", (1000, 1300), "white")
        d = ImageDraw.Draw(im)
        d.rectangle((30, 30, 970, 1240), outline="black", width=4)      # okvir
        d.rectangle((760, 1220, 950, 1270), fill="white", outline="black", width=4)  # logo preko donje linije
        o = obrezi_rub(im)
        self.assertGreaterEqual(o.size[1], 1270 - 30)   # logo ceo
        self.assertLess(o.size[0], 1000)                # beli rub ipak skinut
