import os
import tempfile
import threading
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
_path = None
_lock = threading.Lock()

HEADERS = {"# Netscape HTTP Cookie File", "# HTTP Cookie File"}


def _env_cookie_file():
    """Write YOUTUBE_COOKIES env var to /tmp once per warm instance."""
    global _path
    contents = os.environ.get("YOUTUBE_COOKIES")
    if not contents or not contents.strip():
        return None

    if not any(line.strip() in HEADERS for line in contents.splitlines()):
        raise ValueError(
            "YOUTUBE_COOKIES must be a Netscape-format cookie file "
            "(first line: '# Netscape HTTP Cookie File')."
        )

    with _lock:
        if _path is None or not _path.exists():
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", prefix="yt-cookies-",
                suffix=".txt", delete=False,
            ) as f:
                f.write(contents)
                _path = Path(f.name)
    return _path


def cookie_options():
    """Cookies are optional. Returns {} when none are configured."""
    env_path = _env_cookie_file()
    if env_path is not None:
        return {"cookiefile": str(env_path)}

    path = APP_DIR / "cookis.txt"
    if path.is_file() and path.stat().st_size > 0:
        # copy to /tmp because yt-dlp may try to write to the cookie file
        tmp = Path(tempfile.gettempdir()) / "yt-cookies-local.txt"
        tmp.write_bytes(path.read_bytes())
        return {"cookiefile": str(tmp)}

    return {}
