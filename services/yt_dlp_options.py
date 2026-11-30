import os
import shutil
import tempfile
from pathlib import Path

from .cookies import cookie_options

APP_DIR = Path(__file__).resolve().parents[1]


def _bundled_quickjs():
    """Use bin/qjs (QuickJS) if the repo ships it. Vercel has no Node.js
    at runtime, so a small static QuickJS binary is the JS runtime."""
    src = APP_DIR / "bin" / "qjs"
    if not src.is_file():
        return None
    dst = Path(tempfile.gettempdir()) / "qjs"
    if not dst.exists():
        shutil.copy(src, dst)
        dst.chmod(0o755)
    return str(dst)


def js_runtime_options():
    runtimes = {}
    qjs = _bundled_quickjs()
    if qjs:
        runtimes["quickjs"] = {"path": qjs}
    if shutil.which("node"):
        runtimes["node"] = {}
    return {"js_runtimes": runtimes} if runtimes else {}


def base_options(**extra):
    """Options shared by every yt-dlp call."""
    opts = {
        "quiet": True,
        "no_warnings": True,
        "cachedir": False,  # filesystem is read-only on Vercel
        "noplaylist": True,
        **js_runtime_options(),
        **cookie_options(),
    }

    # Optional: YT_PLAYER_CLIENTS="android_vr,web_safari" (comma separated)
    clients = os.environ.get("YT_PLAYER_CLIENTS", "").strip()
    if clients:
        opts["extractor_args"] = {
            "youtube": {"player_client": [c.strip() for c in clients.split(",") if c.strip()]}
        }

    opts.update(extra)
    return opts
