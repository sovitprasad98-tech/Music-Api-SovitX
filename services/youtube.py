import asyncio

from yt_dlp import YoutubeDL

from .yt_dlp_options import base_options


class YouTubeService:
    def _search(self, query: str, limit: int):
        opts = base_options(extract_flat=True, skip_download=True)
        with YoutubeDL(opts) as ydl:
            return ydl.extract_info(f"ytsearch{limit}:{query}", download=False)

    async def search(self, query: str, limit: int = 10):
        info = await asyncio.to_thread(self._search, query, limit)

        results = []
        for video in (info or {}).get("entries", []):
            if not video:
                continue
            vid = video.get("id")
            results.append({
                "id": vid,
                "title": video.get("title"),
                "channel": video.get("uploader") or video.get("channel"),
                "duration": video.get("duration"),
                "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else None,
                "url": f"https://youtube.com/watch?v={vid}" if vid else None,
            })
        return results


youtube = YouTubeService()
