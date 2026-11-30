import asyncio

from yt_dlp import YoutubeDL

from .yt_dlp_options import base_options


class StreamExtractor:
    def _extract(self, video_id: str):
        url = f"https://www.youtube.com/watch?v={video_id}"
        opts = base_options(format="bestaudio/best")
        with YoutubeDL(opts) as ydl:
            return ydl.extract_info(url, download=False)

    async def get_info(self, video_id: str):
        return await asyncio.to_thread(self._extract, video_id)

    async def get_stream(self, video_id: str):
        info = await self.get_info(video_id)
        return {
            "id": info.get("id"),
            "title": info.get("title"),
            "channel": info.get("uploader"),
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
