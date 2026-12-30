"""Tests use their own podaci/tmp/tests folder (F1), never the real podaci/profili.json."""
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import profili  # noqa: E402

D = ROOT / "podaci" / "tmp" / "tests"


def fresh():
    shutil.rmtree(D, ignore_errors=True)
    D.mkdir(parents=True)
    profili.MAPA, profili.FAJL = str(D), str(D / "profili.json")
    import server
    server.RADNA = str(D / "slike")
    server.RED_FAJL = str(D / "red.json")
    server.TABOVI_FAJL = str(D / "tabovi.json")
    server.SLIKE.clear(); server.REDOSLED.clear()
    os.makedirs(server.RADNA, exist_ok=True)
    d = profili.ucitaj(); a = profili.app_iz(d); a["brendovi"] = str(D / "brendovi"); a["omiljeno"] = str(D / "omiljeno"); profili.sacuvaj(d)   # ne u Documents
    return server


H = {"Host": "127.0.0.1:8733"}


def serve(port):
    """Server on fresh test data in a thread, for Playwright tests; call .shutdown() at the end."""
    import threading
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", port, fresh().app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
