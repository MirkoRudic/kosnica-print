"""VAJB update 1.5 - update from inside the app via git (RULES.md V2, V3). Based on Ghostcut update.py.

    import update
    update.init(APP_DIR, version_file="app/version.py", launcher="myapp.pyw")
    update.check() -> {"ok", "behind", "version", "changes": [...], "local": [...]}
    update.pull()  -> {"ok", "out", "changed"}
    update.restart()
    update.status(running) -> check() + "restart": code on disk is newer than the running server   (V3, 1.1)
    update.apply(running)  -> pull(); restarts if anything changed or the disk version differs      (V3, 1.1)
    update.on_start(argv)  -> V5 git klon (1.5): pri startu, pre prozora - ako ima novo, pull i pokreni novi kod, pa
                              vrati True (pozivalac se gasi: sys.exit). Bez mreže / bez gita / lokalne izmene -> False.
Only app code changes; data/ is in .gitignore and is never touched.
"""
import re
import shutil
import subprocess
import time
import sys
from pathlib import Path

import applog

NOWIN = 0x08000000 if sys.platform == "win32" else 0                      # CREATE_NO_WINDOW
DETACH = 0x00000008 | 0x00000200 if sys.platform == "win32" else 0        # DETACHED_PROCESS | NEW_PROCESS_GROUP
log = applog.get("update")
APP_DIR: Path = Path(".")
VERSION_FILE = "version.py"
LAUNCHER = "app.pyw"


def init(app_dir, version_file="version.py", launcher="app.pyw"):
    global APP_DIR, VERSION_FILE, LAUNCHER
    APP_DIR, VERSION_FILE, LAUNCHER = Path(app_dir), version_file, launcher


def git_exe():
    import os
    user = str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Git" / "cmd" / "git.exe")  # 1.4: install without admin
    for c in (shutil.which("git"), r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files (x86)\Git\cmd\git.exe", user):
        if c and Path(c).exists():
            return c
    return None


def git(*args, timeout=120):
    exe = git_exe()
    if not exe:
        raise RuntimeError("Git nije pronađen na ovom računaru.")
    r = subprocess.run([exe, *args], cwd=APP_DIR, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, creationflags=NOWIN)
    return r.returncode, (r.stdout + r.stderr).strip()


def check():
    code, out = git("fetch", "--quiet")
    if code:
        log.warning("fetch failed: %s", out)
        return {"ok": False, "error": out[-300:]}
    _, n = git("rev-list", "--count", "HEAD..@{u}")
    _, subj = git("log", "--format=%s", "HEAD..@{u}")
    _, st = git("status", "--porcelain", "--untracked-files=no")
    _, remote = git("show", f"@{{u}}:{VERSION_FILE}")
    m = re.search(r'VERSION\s*=\s*"([^"]+)"', remote or "")
    return {"ok": True, "behind": int(n) if n.strip().isdigit() else 0, "version": m.group(1) if m else "",
            "changes": [l.strip()[:400] for l in subj.splitlines() if l.strip()][:10],
            "local": [x[3:] for x in st.splitlines() if x.strip()]}


def pull():
    _, before = git("rev-parse", "HEAD")
    code, out = git("pull", "--ff-only", timeout=300)
    if code and "multiple branches" in out:  # 1.3: the hourly check's fetch ran at the same moment (FETCH_HEAD)
        time.sleep(3)
        code, out = git("pull", "--ff-only", timeout=300)
    if code:
        log.error("pull failed: %s", out[-500:])
        return {"ok": False, "out": out}
    _, after = git("rev-parse", "HEAD")
    res = {"ok": True, "out": out, "changed": before != after}
    if before != after:
        _, files = git("diff", "--name-only", before, after)
        if any(f.startswith("requirements") for f in files.splitlines()):
            py = Path(sys.executable)
            if py.name.lower() == "pythonw.exe":
                py = py.with_name("python.exe")
            r = subprocess.run([str(py), "-m", "pip", "install", "-q", "-r", str(APP_DIR / "requirements.txt")],
                               cwd=APP_DIR, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=900, creationflags=NOWIN)
            res["out"] += "\n\npip: " + ((r.stdout + r.stderr).strip()[-800:] or "ok")
            res["pip_error"] = bool(r.returncode)
        log.info("updated %s -> %s (%d files)", before[:7], after[:7], len(files.splitlines()))
    return res


def restart(*extra: str):
    """Starts the launcher with --restart in the background; it stops this server and starts the new code.
    extra: "--tiho" after a background update with no window open (V5)."""
    log.info("restart %s", " ".join(extra))
    subprocess.Popen([sys.executable, str(APP_DIR / LAUNCHER), "--restart", *extra], cwd=APP_DIR,
                     creationflags=NOWIN | DETACH, close_fds=True)


def disk_version() -> str:
    """VERSION from the file on disk (may be newer than the running code: pulled or copied while the app ran)."""
    try:
        m = re.search(r'VERSION\s*=\s*"([^"]+)"', (APP_DIR / VERSION_FILE).read_text(encoding="utf-8"))
        return m.group(1) if m else ""
    except OSError:
        return ""


def status(running: str) -> dict:
    """GET /api/update. ok, behind, version, changes, local, running, restart."""
    try:
        r = check()
    except Exception as e:
        log.warning("update check: %s", e)
        r = {"ok": False}
    disk = disk_version()
    r["running"] = running
    r["restart"] = bool(disk) and disk != running
    if r["restart"]:
        r["ok"] = True
        if not r.get("behind"):
            r["version"] = disk
    return r


def apply(running: str) -> dict:
    """POST /api/update. One click: pull, then restart if the code changed or the disk version differs."""
    r = pull()
    if r.get("ok") and (r.get("changed") or disk_version() != running):
        import threading
        threading.Timer(0.5, restart).start()
        r["changed"] = True
    return r


def on_start(argv=None, fetch_timeout=20) -> bool:
    """V5 (1.5): app iz git klona se pri startu sama ažurira. True = novi kod je pokrenut, ovaj proces neka se ugasi."""
    try:
        if not (APP_DIR / ".git").exists() or not git_exe():
            return False
        code, out = git("fetch", "--quiet", timeout=fetch_timeout)
        if code:
            log.info("start: fetch nije uspeo (%s)", out[-200:])
            return False
        _, n = git("rev-list", "--count", "HEAD..@{u}")
        _, st = git("status", "--porcelain", "--untracked-files=no")
        if not n.strip().isdigit() or int(n) == 0 or st.strip():
            return False
        r = pull()
        if not (r.get("ok") and r.get("changed")):
            return False
        args = [a for a in (argv if argv is not None else sys.argv[1:]) if a != "--restart"]
        subprocess.Popen([sys.executable, str(APP_DIR / LAUNCHER), *args], cwd=APP_DIR,
                         creationflags=NOWIN | DETACH, close_fds=True)
        log.info("start: ažurirano, pokrenut novi kod")
        return True
    except Exception as e:  # ažuriranje nikad ne sme da spreči start
        log.warning("start: provera nije uspela: %s", e)
        return False
