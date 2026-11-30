import asyncio
import os
import time

from yt_dlp import YoutubeDL

from .yt_dlp_options import base_options

# (player clients, use cookies?) tried in this order until one works.
# android_vr works without cookies and without a JS runtime, so it goes first.
DEFAULT_ATTEMPTS = [
    (["android_vr"], False),
    (["tv"], True),
    (["web_safari"], True),
    (["mweb"], True),
]


def _attempts():
    env = os.environ.get("YT_PLAYER_CLIENTS", "").strip()
    if env:
        clients = [c.strip() for c in env.split(",") if c.strip()]
        return [(clients, True)]
    return DEFAULT_ATTEMPTS


class StreamExtractor:
    CACHE_TTL = 20 * 60  # seconds

    def __init__(self):
        self._cache = {}

    def _extract(self, video_id: str):
        url = f"https://www.youtube.com/watch?v={video_id}"
        errors = []
        for clients, use_cookies in _attempts():
            try:
                opts = base_options(
                    clients=clients,
                    use_cookies=use_cookies,
                    format="bestaudio/best",
                )
                with YoutubeDL(opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                if info and info.get("url"):
                    return info
                errors.append(f"{clients[0]}: no audio url")
            except Exception as e:
                errors.append(f"{clients[0]}: {str(e)[:200]}")
        raise RuntimeError(" | ".join(errors))

    async def get_info(self, video_id: str):
        now = time.time()
        hit = self._cache.get(video_id)
        if hit and now - hit[0] < self.CACHE_TTL:
            return hit[1]
        info = await asyncio.to_thread(self._extract, video_id)
        if len(self._cache) > 50:
            self._cache.clear()
        self._cache[video_id] = (now, info)
        return info

    async def get_stream(self, video_id: str):
        info = await self.get_info(video_id)
        return {
            "id": info.get("id"),
            "title": info.get("title"),
            "channel": info.get("uploader") or info.get("channel"),
            "channel_id": info.get("channel_id"),
            "duration": info.get("duration"),
            "view_count": info.get("view_count"),
            "like_count": info.get("like_count"),
            "upload_date": info.get("upload_date"),
            "description": info.get("description"),
            "tags": info.get("tags"),
            "thumbnail": info.get("thumbnail"),
            "stream_url": info.get("url"),
            "webpage_url": info.get("webpage_url"),
        }


extractor = StreamExtractor()
