# WLZBI Music API - Vercel edition

FastAPI + yt-dlp music API (search, stream, play, song, download).

## Deploy
1. Push this folder to a GitHub repo (do NOT commit cookis.txt).
2. vercel.com -> Add New Project -> import the repo (Framework: FastAPI/Other).
3. Environment Variables:
   - YOUTUBE_COOKIES = full Netscape cookie file contents (optional but recommended)
   - YT_PLAYER_CLIENTS = optional, e.g. android_vr,web_safari
4. Deploy. Then Settings -> Domains -> add your domain and create the
   CNAME record Vercel shows at your DNS provider.

Endpoints: /search?q= , /play?q= , /stream?id= , /song?id= , /download?id= or ?q= , /health , /docs
