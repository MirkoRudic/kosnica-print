"""UI1/K1: on a narrow window the page scrolls, so Štampaj below the editor can be reached (Playwright)."""
import unittest

from tests.helpers import serve

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # Playwright is optional on Mirko's machine; the test needs it
    sync_playwright = None

PORT = 9125


@unittest.skipIf(sync_playwright is None, "Playwright nije instaliran")
class UzakProzorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = serve(PORT)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def merenje(self, sirina):
        with sync_playwright() as p:
            b = p.chromium.launch()
            try:
                pg = b.new_page(viewport={"width": sirina, "height": 844})
                pg.goto(f"http://127.0.0.1:{PORT}/")
                pg.wait_for_timeout(800)
                pg.mouse.move(sirina - 5, 700)
                for _ in range(10):
                    pg.mouse.wheel(0, 400)
                    pg.wait_for_timeout(50)
                pg.wait_for_timeout(300)
                return pg.evaluate("""()=>{const s=document.scrollingElement,
                    r=document.querySelector('#dugme-stampaj').getBoundingClientRect();
                    return {top:s.scrollTop, vidljiv:r.top>=0&&r.bottom<=innerHeight,
                            bocno:s.scrollWidth>s.clientWidth}}""")
            finally:
                b.close()

    def test_narrow_scrolls_to_print(self):
        for w in (390, 800):
            o = self.merenje(w)
            self.assertGreater(o["top"], 0, (w, o))
            self.assertTrue(o["vidljiv"], (w, o))
            self.assertFalse(o["bocno"], (w, o))

    def test_narrow_editor_in_one_column(self):
        """Prelom i Šolja: editor pune širine, desna kolona ispod njega (bila je treća kolona, a editor stisnut na nulu)."""
        with sync_playwright() as p:
            b = p.chromium.launch()
            try:
                pg = b.new_page(viewport={"width": 390, "height": 844})
                pg.goto(f"http://127.0.0.1:{PORT}/")
                pg.wait_for_timeout(800)
                for m in ("prelom", "solja"):
                    pg.click(f"#vrste button[data-modul={m}]")
                    pg.wait_for_timeout(600)
                    e, d = pg.evaluate("""()=>['#scena-prelom','.desno-prelom'].map(x=>{
                        const r=document.querySelector(x).getBoundingClientRect(); return [r.width, r.top, r.bottom]})""")
                    self.assertGreater(e[0], 300, (m, e))
                    self.assertGreaterEqual(d[1], e[2], (m, e, d))
            finally:
                b.close()

    def test_wide_has_no_page_scroll(self):
        o = self.merenje(1280)
        self.assertEqual(o["top"], 0, o)
        self.assertTrue(o["vidljiv"], o)


if __name__ == "__main__":
    unittest.main()
