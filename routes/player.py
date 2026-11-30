from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/player", tags=["Player"])

PAGE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Music Player</title>
<style>
 body{font-family:system-ui,sans-serif;background:#0f0f14;color:#eee;margin:0;padding:20px;max-width:640px;margin:auto}
 h1{font-size:20px}
 form{display:flex;gap:8px}
 input{flex:1;padding:12px;border-radius:10px;border:1px solid #333;background:#1a1a22;color:#eee;font-size:16px}
 button{padding:12px 18px;border:0;border-radius:10px;background:#6c5ce7;color:#fff;font-size:16px;cursor:pointer}
 .item{display:flex;gap:10px;align-items:center;padding:10px;margin-top:10px;background:#1a1a22;border-radius:10px;cursor:pointer}
 .item img{width:80px;height:60px;object-fit:cover;border-radius:8px}
 .item small{color:#999}
 audio{width:100%;margin-top:16px}
 #now{margin-top:16px;color:#a29bfe}
</style></head><body>
<h1>Music Player</h1>
<form id="f"><input id="q" placeholder="Song name, e.g. tum hi ho" autofocus><button>Search</button></form>
<div id="now"></div>
<audio id="a" controls autoplay></audio>
<div id="list"></div>
<script>
const $ = s => document.querySelector(s);
function esc(t){const d=document.createElement('div');d.textContent=t||'';return d.innerHTML}
function play(id, title){
  $('#now').textContent = 'Loading: ' + title;
  const a = $('#a'); a.src = '/listen?id=' + id; a.play().catch(()=>{});
  a.onplaying = () => $('#now').textContent = 'Playing: ' + title;
  a.onerror = () => $('#now').textContent = 'Could not play this one, try another result.';
}
async function search(q){
  $('#list').innerHTML = 'Searching...';
  try{
    const r = await fetch('/search?limit=8&q=' + encodeURIComponent(q));
    const j = await r.json();
    if(!j.results){ $('#list').textContent = j.detail || 'Error'; return; }
    $('#list').innerHTML = j.results.map(v =>
      '<div class="item" data-id="'+v.id+'" data-t="'+esc(v.title).replace(/"/g,'&quot;')+'">' +
      '<img src="'+v.thumbnail+'"><div>'+esc(v.title)+'<br><small>'+esc(v.channel)+'</small></div></div>').join('');
    document.querySelectorAll('.item').forEach(el => el.onclick = () => play(el.dataset.id, el.dataset.t));
    const first = j.results[0]; if(first && autoplay){ play(first.id, first.title); autoplay = false; }
  }catch(e){ $('#list').textContent = 'Error: ' + e; }
}
let autoplay = false;
$('#f').onsubmit = e => { e.preventDefault(); autoplay = true; search($('#q').value.trim()); };
const p = new URLSearchParams(location.search).get('q');
if(p){ $('#q').value = p; autoplay = true; search(p); }
</script></body></html>"""


@router.get("", response_class=HTMLResponse)
async def player():
    return PAGE
