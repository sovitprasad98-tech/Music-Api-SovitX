from fastapi import FastAPI

from routes.search import router as search_router
from routes.stream import router as stream_router
from routes.play import router as play_router
from routes.download import router as download_router
from routes.song import router as song_router
from routes.health import router as health_router
from routes.listen import router as listen_router
from routes.player import router as player_router

app = FastAPI(
    title="WLZBI Music API",
    description="Music Streaming API (Vercel edition)",
    version="1.1.0",
)

app.include_router(search_router)
app.include_router(stream_router)
app.include_router(play_router)
app.include_router(download_router)
app.include_router(song_router)
app.include_router(health_router)
app.include_router(listen_router)
app.include_router(player_router)


@app.get("/", tags=["Home"])
async def home():
    return {
        "success": True,
        "credits": "WLZBI",
        "name": "WLZBI Music API",
        "version": "1.1.0",
        "status": "Online",
        "docs": "/docs",
        "endpoints": {
            "search": "/search?q=song_name",
            "play": "/play?q=song_name",
            "stream": "/stream?id=video_id",
            "download": "/download?id=video_id_or_song_name",
            "download_by_name": "/download?q=song_name",
            "song": "/song?id=video_id",
            "listen": "/listen?q=song_name",
            "player": "/player?q=song_name",
            "health": "/health",
        },
    }
