import re

import httpx
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from services.extractor import extractor
from services.youtube import youtube

router = APIRouter(prefix="/listen", tags=["Listen"])

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


@router.get("")
async def listen(
    request: Request,
    id: str | None = Query(None, min_length=1, description="YouTube video ID"),
    q: str | None = Query(None, min_length=1, description="Song name"),
):
    if (id is None) == (q is None):
        raise HTTPException(400, "Provide exactly one of 'id' or 'q'.")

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

        headers = dict(info.get("http_headers") or {})
        if request.headers.get("range"):
            headers["Range"] = request.headers["range"]

        client = httpx.AsyncClient(timeout=None, follow_redirects=True)
        upstream = await client.send(
            client.build_request("GET", audio_url, headers=headers), stream=True
        )

        if upstream.status_code >= 400:
            code = upstream.status_code
            await upstream.aclose()
            await client.aclose()
            raise HTTPException(502, f"YouTube refused the audio request ({code}).")

        out = {"Accept-Ranges": "bytes", "Content-Disposition": "inline"}
        for h in ("content-length", "content-range"):
            if upstream.headers.get(h):
                out[h.title()] = upstream.headers[h]

        async def body():
            try:
                async for chunk in upstream.aiter_bytes(65536):
                    yield chunk
            finally:
                await upstream.aclose()
                await client.aclose()

        return StreamingResponse(
            body(),
            status_code=upstream.status_code,
            media_type=upstream.headers.get("content-type", "audio/mp4"),
            headers=out,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))
