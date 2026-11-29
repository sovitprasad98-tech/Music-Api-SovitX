import re
from urllib.parse import quote

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from services.extractor import extractor
from services.youtube import youtube

router = APIRouter(prefix="/download", tags=["Download"])

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


@router.get("")
async def download(
    id: str | None = Query(None, min_length=1, description="YouTube video ID or song name"),
    q: str | None = Query(None, min_length=1, description="Song name"),
):
    if id is not None and q is not None:
        raise HTTPException(400, "Pass either 'id' or 'q', not both.")
    if id is None and q is None:
        raise HTTPException(400, "Provide 'id' (video ID) or 'q' (song name).")

    value = (q if q is not None else id).strip()

    try:
        video_id = value
        if q is not None or not VIDEO_ID.fullmatch(value):
            results = await youtube.search(value, 1)
            if not results:
                raise HTTPException(404, "No songs found.")
            video_id = results[0]["id"]

        info = await extractor.get_info(video_id)
        audio_url = info.get("url")
        if not audio_url:
            raise HTTPException(502, "Could not get an audio URL.")

        client = httpx.AsyncClient(timeout=None, follow_redirects=True)
        req = client.build_request("GET", audio_url, headers=info.get("http_headers") or {})
        upstream = await client.send(req, stream=True)

        if upstream.status_code >= 400:
            code = upstream.status_code
            await upstream.aclose()
            await client.aclose()
            raise HTTPException(502, f"YouTube refused the audio request ({code}).")

        ext = info.get("ext") or "m4a"
        title = re.sub(r'[\\/:*?"<>|]+', " ", info.get("title") or video_id).strip()
        ascii_name = title.encode("ascii", "ignore").decode() or video_id

        headers = {
            "Content-Disposition": (
                f'attachment; filename="{ascii_name}.{ext}"; '
                f"filename*=UTF-8''{quote(title)}.{ext}"
            )
        }
        if upstream.headers.get("content-length"):
            headers["Content-Length"] = upstream.headers["content-length"]

        async def body():
            try:
                async for chunk in upstream.aiter_bytes(65536):
                    yield chunk
            finally:
                await upstream.aclose()
                await client.aclose()

        return StreamingResponse(
            body(),
            media_type=upstream.headers.get("content-type", "audio/mp4"),
            headers=headers,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))
