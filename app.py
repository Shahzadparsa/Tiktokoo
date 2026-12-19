from flask import Flask, request, render_template_string, send_file, jsonify, redirect
import yt_dlp, requests, os, re, gdown, zipfile, uuid, time, threading

app = Flask(__name__)
os.makedirs("downloads", exist_ok=True)

# ===== FAST: PREVIEW CACHE + AUTO CLEANUP =====
preview_cache = {}
def cleanup_loop():
    while True:
        time.sleep(1800)
        try:
            now = time.time()
            for f in os.listdir("downloads"):
                p = os.path.join("downloads", f)
                try:
                    if os.path.isfile(p) and now - os.path.getmtime(p) > 1800:
                        os.remove(p)
                    if os.path.isdir(p) and now - os.path.getmtime(p) > 1800:
                        import shutil; shutil.rmtree(p, ignore_errors=True)
                except: pass
            for k in list(preview_cache.keys()):
                if now - preview_cache[k][0] > 3600:
                    del preview_cache[k]
        except: pass
threading.Thread(target=cleanup_loop, daemon=True).start()
# =============================================

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<title>TikTokoo - TikTok Video Downloader Without Watermark | YouTube, Instagram, Facebook, Drive, Batch</title>
<meta name="description" content="TikTokoo - Fastest TikTok Video Downloader Without Watermark, Batch Download 5 Videos, YouTube MP4 MP3, Instagram Reels, Facebook, Google Drive & Thumbnail. No Ads, No Login, HD, 100% Free.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Segoe UI', Arial, sans-serif; background: #f8f9fa; color:#111; }
.top { background: #000; color: #fff; text-align: center; padding: 26px 15px 20px; }
.top h1 { font-size: 48px; letter-spacing:-1px; } .top h1 span { color: #25F4EE; } .top h1 b { color: #FE2C55; }
.top p { color: #bbb; margin-top: 6px; }
.noads { display: inline-flex; gap: 6px; align-items: center; background: #0F9D58; color: #fff; font-size: 12px; font-weight: 800; padding: 7px 14px; border-radius: 20px; margin-top: 12px; }
.noads i { font-style: normal; background: #fff; color: #0F9D58; width: 18px; height: 18px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; }
.speed-badge { display: inline-block; background: #FFD700; color: #000; font-size: 11px; font-weight: 800; padding: 6px 12px; border-radius: 20px; margin-top: 10px; margin-left: 6px; }
.guide { max-width: 1050px; margin: 16px auto 0; padding: 0 14px; }
.guide-box { background: linear-gradient(90deg,#000,#1a1a1a); color: #fff; border-radius: 18px; padding: 18px 20px; display: flex; gap: 12px; align-items: center; flex-wrap: wrap; justify-content:center; }
.guide-box b { color: #25F4EE; }
.guide-step { background: #222; padding: 8px 14px; border-radius: 20px; font-size: 13px; border: 1px solid #333; }
.guide-step i { color: #FE2C55; font-style: normal; font-weight: 800; }
.wrap { max-width: 1050px; margin: 18px auto; padding: 0 14px; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.tool-card { background: #fff; border-radius: 20px; padding: 28px 15px; text-align: center; cursor: pointer; box-shadow: 0 4px 18px rgba(0,0,0,0.07); transition: 0.2s; border: 2px solid transparent; position:relative; }
.tool-card:hover { transform: translateY(-5px); box-shadow: 0 10px 25px rgba(0,0,0,0.12); border-color: #000; }
.tool-card .icon { font-size: 52px; display: block; margin-bottom: 10px; }
.tool-card h3 { font-size: 18px; }
.tool-card p { font-size: 12px; color: #888; margin-top: 5px; }
.tool-card span { display: inline-block; margin-top: 10px; font-size: 11px; font-weight: 700; padding: 5px 12px; border-radius: 20px; background: #f1f1f1; }
.tiktok-card span { background: #000; color: #25F4EE; }
.youtube-card span { background: #FF0000; color: #fff; }
.insta-card span { background: linear-gradient(45deg,#F58529,#DD2A7B); color: #fff; }
.fb-card span { background: #1877F2; color: #fff; }
.drive-card span { background: #0F9D58; color: #fff; }
.thumb-card span { background: #FF9500; color: #fff; }
.batch-card span { background: #7C3AED; color: #fff; }
.new-badge { position:absolute; top:10px; right:10px; background:#FE2C55; color:#fff; font-size:10px; font-weight:800; padding:4px 8px; border-radius:20px; }
#singleView { display: none; }
.back-btn { background: #000; color: #fff; border: none; padding: 10px 18px; border-radius: 20px; cursor: pointer; font-weight: 700; margin-bottom: 14px; }
.main { display: flex; gap: 18px; align-items: flex-start; }
.left { flex: 1.6; } .right { flex: 1; position: sticky; top: 15px; }
.card { background: #fff; border-radius: 18px; padding: 22px; box-shadow: 0 4px 18px rgba(0,0,0,0.07); border-left: 6px solid #000; }
.card h2 { font-size: 20px; } .card p { font-size: 13px; color: #666; margin: 6px 0 12px; }
.input-row { display: flex; gap: 8px; }
.input-row input { flex: 1; padding: 14px; border: 1.5px solid #e5e5e5; border-radius: 12px; font-size: 14px; outline: none; background: #fafafa; min-width:0; }
.paste-btn { background: #000; color: #fff; border: none; padding: 0 16px; border-radius: 12px; cursor: pointer; font-weight: 700; font-size: 13px; white-space: nowrap; }
.card select { width: 100%; padding: 11px; margin-top: 10px; border-radius: 12px; border: 1.5px solid #e5e5e5; background: #fafafa; }
.card button.dl-btn { width: 100%; margin-top: 11px; padding: 14px; border: none; border-radius: 12px; font-size: 15px; font-weight: 700; cursor: pointer; color: #fff; transition:0.2s; }
.card button.dl-btn:active { transform: scale(0.98); }
.side-box { background: #fff; border-radius: 18px; padding: 18px; margin-bottom: 14px; box-shadow: 0 4px 18px rgba(0,0,0,0.07); }
#previewImg { width: 100%; border-radius: 12px; display: none; max-height: 300px; object-fit: cover; }
#previewTitle { font-size: 14px; font-weight: 600; margin-top: 8px; display: none; }
#previewAuthor { font-size: 12px; color: #888; display: none; }
#detectBadge { display: inline-block; padding: 7px 13px; border-radius: 20px; font-size: 12px; font-weight: 700; background: #eee; }
#loader { display: none; text-align: center; }
.spinner { width: 34px; height: 34px; border: 3px solid #eee; border-top: 3px solid #FE2C55; border-radius: 50%; margin: 8px auto; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.progress-wrap { display: none; margin-top: 12px; }
.progress-bar-bg { width: 100%; height: 18px; background: #eee; border-radius: 20px; overflow: hidden; }
.progress-bar-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #25F4EE, #FE2C55); border-radius: 20px; transition: width 0.2s; text-align: center; font-size: 11px; color: #fff; font-weight: 800; line-height: 18px; }
.progress-text { font-size: 12px; color: #666; margin-top: 6px; text-align: center; font-weight: 600; }
.progress-percent { font-size: 22px; font-weight: 800; text-align: center; margin-top: 4px; }
#doneMsg { display: none; background: #e6ffe6; color: #0a7a0a; padding: 10px; border-radius: 10px; font-size: 13px; font-weight: 600; text-align: center; }
.faq { background: #fff; border-radius: 20px; padding: 28px; margin-top: 22px; box-shadow: 0 4px 18px rgba(0,0,0,0.07); }
.faq h2 { font-size: 22px; text-align: center; }
.faq > p { text-align: center; color: #888; font-size: 13px; margin: 6px 0 18px; }
.faq-item { border: 1px solid #eee; border-radius: 14px; margin-bottom: 10px; overflow: hidden; }
.faq-q { width: 100%; background: #fafafa; border: none; padding: 15px 16px; text-align: left; font-size: 14px; font-weight: 700; cursor: pointer; display: flex; justify-content: space-between; align-items: center; }
.faq-q span { color: #FE2C55; font-size: 18px; }
.faq-a { display: none; padding: 0 16px 15px; font-size: 13px; color: #555; line-height: 1.6; }
.faq-item.open .faq-a { display: block; }
.footer { text-align: center; padding: 22px 14px; color: #999; font-size: 12px; line-height:1.8; }
.footer b { color: #000; }
.footer a { color: #000; text-decoration: none; font-weight: 700; margin: 0 8px; }
@media(max-width:700px){ .grid{grid-template-columns: repeat(2, 1fr);} .main{flex-direction:column} .right{position:static; width:100%} }
</style>
</head>
<body>
<div class="top" onclick="goHome()" style="cursor:pointer;">
<h1><span>Tik</span><b>Tokoo</b></h1>
<p>All-in-One Downloader - No Watermark &bull; HD &bull; Free</p>
<div class="noads"><i>✓</i> 100% NO ADS &bull; NO FAKE BUTTONS</div><span class="speed-badge">⚡ SUPER FAST - Direct Download</span>
<p style="font-size:11px; color:#25F4EE; margin-top:8px;">Click logo to go Home</p>
</div>
<div class="guide"><div class="guide-box"><b>How It Works</b><span class="guide-step"><i>1</i> Choose a Tool</span><span class="guide-step"><i>2</i> Paste Link</span><span class="guide-step"><i>3</i> Download</span></div></div>
<div class="wrap" id="homeView">
<div class="grid">
<div class="tool-card tiktok-card" onclick="openTool('tiktok')"><span class="icon">🎵</span><h3>TikTok</h3><p>Video + MP3 + HD Wallpaper</p><span>NO WATERMARK + MP3 + WALLPAPER</span></div>
<div class="tool-card youtube-card" onclick="openTool('youtube')"><span class="icon">▶️</span><h3>YouTube</h3><p>Video, Shorts + MP3</p><span>MP4 + MP3</span></div>
<div class="tool-card insta-card" onclick="openTool('insta')"><span class="icon">📸</span><h3>Instagram</h3><p>Reels, Photos, Videos</p><span>REELS</span></div>
<div class="tool-card fb-card" onclick="openTool('fb')"><span class="icon">📘</span><h3>Facebook</h3><p>Videos &amp; Reels</p><span>VIDEO</span></div>
<div class="tool-card drive-card" onclick="openTool('drive')"><span class="icon">💾</span><h3>Google Drive</h3><p>Files, Movies, Courses</p><span>FILE</span></div>
<div class="tool-card thumb-card" onclick="openTool('thumb')"><span class="icon">🖼️</span><h3>Thumbnail</h3><p>YouTube HD Thumbnail</p><span>HD 1080p</span></div>
<div class="tool-card batch-card" onclick="openTool('batch')" style="grid-column: span 2;"><div class="new-badge">NEW • VIRAL</div><span class="icon">📦</span><h3>Batch Download - 5 at Once</h3><p>Paste up to 5 links - Get 1 ZIP file</p><span>5 LINKS → 1 ZIP</span></div>
<div class="tool-card" onclick="openTool('tiktok')" style="border:2px dashed #7C3AED;"><span class="icon">⚡</span><h3>Why TikTokoo?</h3><p>No Ads. No Fake Buttons. Batch Download.</p><span style="background:#7C3AED;color:#fff;">BEST CHOICE</span></div>
</div>
<p style="text-align:center; color:#999; font-size:13px; margin-top:16px;">Click any card to open that downloader.</p>
<div class="faq">
<h2>Frequently Asked Questions</h2>
<p>Everything you need to know about downloading with TikTokoo</p>
<div class="faq-item"><button class="faq-q" onclick="this.parentElement.classList.toggle('open')">How to download TikTok videos without watermark? <span>+</span></button><div class="faq-a">Copy link from TikTok &gt; Share &gt; Copy Link. Open TikTok tool, paste it and tap Download. HD video saves without watermark. No login required.</div></div>
<div class="faq-item"><button class="faq-q" onclick="this.parentElement.classList.toggle('open')">How to download TikTok HD Wallpaper? <span>+</span></button><div class="faq-a">Open TikTok tool, paste link, select <b>HD Wallpaper - Cover Photo</b> and tap Download. HD photo saves, set it as your mobile wallpaper.</div></div>
<div class="faq-item"><button class="faq-q" onclick="this.parentElement.classList.toggle('open')">How to download 5 videos at once? <span>+</span></button><div class="faq-a">Open <b>Batch Download</b>, paste up to 5 links - one per box - and tap Download All. You get one ZIP file.</div></div>
<div class="faq-item"><button class="faq-q" onclick="this.parentElement.classList.toggle('open')">How to download TikTok MP3? <span>+</span></button><div class="faq-a">Open TikTok tool, paste link, select <b>MP3 - Audio Only</b> and tap Download.</div></div>
<div class="faq-item"><button class="faq-q" onclick="this.parentElement.classList.toggle('open')">Is TikTokoo really free with no ads? <span>+</span></button><div class="faq-a">Yes, 100% free. No ads, no fake buttons, no account. Just paste and download.</div></div>
<div class="faq-item"><button class="faq-q" onclick="this.parentElement.classList.toggle('open')">Why is TikTokoo faster than others? <span>+</span></button><div class="faq-a">TikTokoo uses Direct Download technology. Videos are not stored on our server, they go directly to you. That is why it is super fast even with high traffic.</div></div>
</div>
</div>
<div class="wrap" id="singleView">
<button class="back-btn" onclick="goHome()">← Back - View All Tools</button>
<div class="main">
<div class="left" id="toolContainer"></div>
<div class="right">
<div class="side-box"><h3>Live Preview</h3><img id="previewImg" src=""><p id="previewTitle"></p><p id="previewAuthor"></p><p id="previewEmpty" style="font-size:13px;color:#888;">Paste a link to see preview here.</p></div>
<div class="side-box"><h3>Auto-Detect</h3><span id="detectBadge">Paste a Link...</span></div>
<div class="side-box"><h3>Download Status</h3><div id="loader"><div class="spinner"></div><p id="loaderText">Downloading...</p></div><div id="doneMsg">Download Complete!</div><p id="statusIdle" style="font-size:13px;color:#888;">No download in progress.</p></div>
</div>
</div>
</div>
<div class="footer"><b>TikTokoo</b> - Free All-in-One Video Downloader - No Ads, Super Fast<br><br><a href="/?tool=tiktok">TikTok</a> &bull; <a href="/?tool=youtube">YouTube</a> &bull; <a href="/?tool=insta">Instagram</a> &bull; <a href="/?tool=fb">Facebook</a> &bull; <a href="/?tool=drive">Drive</a> &bull; <a href="/?tool=thumb">Thumbnail</a> &bull; <a href="/?tool=batch">Batch</a><br><br>© 2026 TikTokoo - No Watermark, HD, Free, No Ads</div>
<script>
const tools = {
  tiktok: { title: '🎵 TikTok', desc: 'Download TikTok videos without watermark in HD, MP3 audio, or HD Wallpaper cover photo.', endpoint: '/download-tiktok', btn: 'Download TikTok ⬇️', color: '#000', ph: 'Paste TikTok link here...', extra: '<select name="quality"><option value="video">Video - No Watermark (HD)</option><option value="mp3">MP3 - Audio Only</option><option value="wallpaper">🌅 HD Wallpaper - Cover Photo</option></select>' },
  youtube: { title: '▶️ YouTube', desc: 'Download YouTube videos, Shorts and MP3.', endpoint: '/download-youtube', btn: 'Download YouTube ⬇️', color: '#FF0000', ph: 'Paste YouTube link here...', extra: '<select name="quality"><option value="720">Video 720p - Fast</option><option value="1080">Video 1080p - HD</option><option value="mp3">MP3 - Audio Only</option></select>' },
  insta: { title: '📸 Instagram', desc: 'Download Instagram Reels, Photos and Videos.', endpoint: '/download-instagram', btn: 'Download Instagram ⬇️', color: '#DD2A7B', ph: 'Paste Instagram link here...' },
  fb: { title: '📘 Facebook', desc: 'Download Facebook Videos and Reels.', endpoint: '/download-facebook', btn: 'Download Facebook ⬇️', color: '#1877F2', ph: 'Paste Facebook link here...' },
  drive: { title: '💾 Google Drive', desc: 'Download files, movies and courses from Drive. Link must be public.', endpoint: '/download-drive', btn: 'Download Drive File ⬇️', color: '#0F9D58', ph: 'Paste Google Drive link here...' },
  thumb: { title: '🖼️ YouTube Thumbnail', desc: 'Download HD thumbnail from any YouTube video.', endpoint: '/download-thumbnail', btn: 'Download Thumbnail 🖼️', color: '#FF9500', ph: 'Paste YouTube link here...' },
  batch: { title: '📦 Batch Download', desc: 'Paste up to 5 links - one per box. TikTok, YouTube, Instagram can be mixed. You get 1 ZIP file.', endpoint: '/download-batch', btn: 'Download All (ZIP) 📦', color: '#7C3AED', ph: '', isBatch: true }
};
function openTool(key){
  let t = tools[key]; if(!t) return;
  document.getElementById('homeView').style.display='none';
  document.getElementById('singleView').style.display='block';
  if(t.isBatch){
    document.getElementById('toolContainer').innerHTML = `<div class="card" style="border-left-color:${t.color}"><h2>${t.title}</h2><p>${t.desc}</p><form class="dl-form" data-endpoint="${t.endpoint}"><div id="batchInputs"><div class="input-row batch-row" style="margin-bottom:10px;"><span style="background:#7C3AED;color:#fff;font-weight:800;padding:14px 12px;border-radius:12px;font-size:13px;">1</span><input type="text" name="urls" class="link-input" placeholder="Paste Link 1"><button type="button" class="paste-btn" onclick="pasteLink(this)">Paste</button><button type="button" onclick="this.parentElement.remove(); renumberBatch();" style="background:#fee;border:none;padding:0 12px;border-radius:12px;cursor:pointer;">✕</button></div><div class="input-row batch-row" style="margin-bottom:10px;"><span style="background:#7C3AED;color:#fff;font-weight:800;padding:14px 12px;border-radius:12px;font-size:13px;">2</span><input type="text" name="urls" class="link-input" placeholder="Paste Link 2"><button type="button" class="paste-btn" onclick="pasteLink(this)">Paste</button><button type="button" onclick="this.parentElement.remove(); renumberBatch();" style="background:#fee;border:none;padding:0 12px;border-radius:12px;cursor:pointer;">✕</button></div><div class="input-row batch-row" style="margin-bottom:10px;"><span style="background:#7C3AED;color:#fff;font-weight:800;padding:14px 12px;border-radius:12px;font-size:13px;">3</span><input type="text" name="urls" class="link-input" placeholder="Paste Link 3"><button type="button" class="paste-btn" onclick="pasteLink(this)">Paste</button><button type="button" onclick="this.parentElement.remove(); renumberBatch();" style="background:#fee;border:none;padding:0 12px;border-radius:12px;cursor:pointer;">✕</button></div></div><button type="button" onclick="addBatchBox()" style="width:100%; padding:11px; border:2px dashed #7C3AED; background:#f5f0ff; color:#7C3AED; border-radius:12px; font-weight:700; cursor:pointer; margin-bottom:4px;">+ Add Another Link (Max 5)</button><div class="batch-count" id="batchCount">3 boxes ready</div><button type="submit" class="dl-btn" style="background:${t.color}">${t.btn}</button><div class="progress-wrap" id="progressWrapInline" style="display:none;"><div class="progress-percent" id="progressPercentInline">0%</div><div class="progress-bar-bg"><div class="progress-bar-fill" id="progressFillInline">0%</div></div><div class="progress-text" id="progressTextInline">Starting...</div></div></form></div>`;
  } else {
    document.getElementById('toolContainer').innerHTML = `<div class="card" style="border-left-color:${t.color}"><h2>${t.title}</h2><p>${t.desc}</p><form class="dl-form" data-endpoint="${t.endpoint}"><div class="input-row"><input type="text" name="url" class="link-input" placeholder="${t.ph}" required><button type="button" class="paste-btn" onclick="pasteLink(this)">Paste</button></div>${t.extra || ''}<button type="submit" class="dl-btn" style="background:${t.color}">${t.btn}</button><div class="progress-wrap" id="progressWrapInline" style="display:none;"><div class="progress-percent" id="progressPercentInline">0%</div><div class="progress-bar-bg"><div class="progress-bar-fill" id="progressFillInline">0%</div></div><div class="progress-text" id="progressTextInline">Starting...</div></div></form></div>`;
  }
  bindEvents(); window.scrollTo(0,0);
  try{ history.replaceState(null,'','?tool='+key); }catch(e){}
}
function goHome(){ document.getElementById('homeView').style.display='block'; document.getElementById('singleView').style.display='none'; try{ history.replaceState(null,'','/'); }catch(e){} window.scrollTo({top:0, behavior:'smooth'}); }
async function pasteLink(btn){ let input = btn.parentElement.querySelector('.link-input'); try{ let text = await navigator.clipboard.readText(); if(text){ input.value=text; input.dispatchEvent(new Event('input')); btn.innerText='Pasted!'; setTimeout(()=>{btn.innerText='Paste';},1500); } else { input.focus(); } }catch(e){ input.focus(); } }
function addBatchBox(){ let c=document.getElementById('batchInputs'); let n=c.querySelectorAll('.batch-row').length; if(n>=5){alert('Max 5');return;} let d=document.createElement('div'); d.className='input-row batch-row'; d.style.marginBottom='10px'; d.innerHTML=`<span style="background:#7C3AED;color:#fff;font-weight:800;padding:14px 12px;border-radius:12px;font-size:13px;">${n+1}</span><input type="text" name="urls" class="link-input" placeholder="Paste Link ${n+1}"><button type="button" class="paste-btn" onclick="pasteLink(this)">Paste</button><button type="button" onclick="this.parentElement.remove(); renumberBatch();" style="background:#fee;border:none;padding:0 12px;border-radius:12px;cursor:pointer;">✕</button>`; c.appendChild(d); renumberBatch(); }
function renumberBatch(){ let rows=document.querySelectorAll('.batch-row'); rows.forEach((r,i)=>{ r.querySelector('span').innerText=i+1; r.querySelector('input').placeholder='Paste Link '+(i+1); }); }
window.addEventListener('load', ()=>{ let p=new URLSearchParams(window.location.search); let tool=p.get('tool'); if(tool && tools[tool]) openTool(tool); });
let previewTimer;
function bindEvents(){
  let inp=document.querySelector('.link-input');
  if(inp){ inp.addEventListener('input', function(){
    let link=this.value.trim(); let badge=document.getElementById('detectBadge'); let type='unknown';
    if(link.includes('tiktok.com')) type='tiktok'; else if(link.includes('youtube.com')||link.includes('youtu.be')) type='youtube'; else if(link.includes('instagram.com')) type='instagram'; else if(link.includes('facebook.com')||link.includes('fb.watch')) type='facebook'; else if(link.includes('drive.google.com')) type='drive';
    if(type=='tiktok') badge.innerText='TikTok Detected',badge.style.background='#000',badge.style.color='#25F4EE'; else if(type=='youtube') badge.innerText='YouTube Detected',badge.style.background='#FF0000',badge.style.color='#fff'; else if(type=='instagram') badge.innerText='Instagram Detected',badge.style.background='#DD2A7B',badge.style.color='#fff'; else if(type=='facebook') badge.innerText='Facebook Detected',badge.style.background='#1877F2',badge.style.color='#fff'; else if(type=='drive') badge.innerText='Google Drive Detected',badge.style.background='#0F9D58',badge.style.color='#fff'; else {badge.innerText='Paste a Link...';badge.style.background='#eee';badge.style.color='#000';}
    clearTimeout(previewTimer);
    if(link.length>15){
      // FAST PREVIEW: TikTok aur YouTube ka preview turant dikhao, server ka wait mat karo
      let ytMatch = link.match(/(?:v=|\\/shorts\\/|youtu\\.be\\/)([a-zA-Z0-9_-]{11})/);
      if(ytMatch){
        let vid=ytMatch[1];
        document.getElementById('previewImg').style.display='block';
        document.getElementById('previewImg').src='https://i.ytimg.com/vi/'+vid+'/maxresdefault.jpg';
        document.getElementById('previewImg').onerror=function(){this.src='https://i.ytimg.com/vi/'+vid+'/hqdefault.jpg';};
        document.getElementById('previewTitle').style.display='block'; document.getElementById('previewTitle').innerText='YouTube Video - Preview Ready';
        document.getElementById('previewAuthor').style.display='block'; document.getElementById('previewAuthor').innerText='Ready to download';
        document.getElementById('previewEmpty').style.display='none';
        return;
      }
      document.getElementById('previewEmpty').style.display='block'; document.getElementById('previewEmpty').innerText='Loading preview...';
      previewTimer=setTimeout(()=>{
        fetch('/preview?url='+encodeURIComponent(link)).then(r=>r.json()).then(d=>{
          if(d.cover||d.title){
            if(d.cover){document.getElementById('previewImg').style.display='block'; document.getElementById('previewImg').src=d.cover;}
            document.getElementById('previewTitle').style.display='block'; document.getElementById('previewTitle').innerText=d.title;
            document.getElementById('previewAuthor').style.display='block'; document.getElementById('previewAuthor').innerText=d.author;
            document.getElementById('previewEmpty').style.display='none';
          } else {document.getElementById('previewEmpty').innerText='No preview, you can still download.';}
        });
      }, 250);
    }
  }); }
  let form=document.querySelector('.dl-form'); if(!form) return;
  form.addEventListener('submit', function(e){
    e.preventDefault(); let endpoint=this.dataset.endpoint; let formData=new FormData(this);
    let btn=this.querySelector('.dl-btn'); let oldText=btn.innerText; btn.innerText='⏳ Preparing...'; btn.disabled=true;
    let loader=document.getElementById('loader'); let pw=document.getElementById('progressWrapInline'); let pf=document.getElementById('progressFillInline'); let pp=document.getElementById('progressPercentInline'); let pt=document.getElementById('progressTextInline');
    if(loader) loader.style.display='block'; if(pw) pw.style.display='block'; document.getElementById('statusIdle').style.display='none'; document.getElementById('doneMsg').style.display='none';
    let fake=0; let ft=setInterval(()=>{ if(fake<85){ fake+=Math.random()*5; if(fake>85) fake=85; let p=Math.floor(fake); if(pf){pf.style.width=p+'%'; pf.innerText=p+'%';} if(pp) pp.innerText=p+'%'; if(pt) pt.innerText=p<30?'Connecting...':p<60?'Fetching video...':'Processing...'; } },250);
    // FAST PATH: TikTok Video + Wallpaper + Thumbnail = Direct Open
    let q = formData.get('quality');
    let isDirect = (endpoint.includes('tiktok') && q!=='mp3') || endpoint.includes('thumbnail');
    if(isDirect){
      fetch(endpoint,{method:'POST',body:formData}).then(async r=>{
        clearInterval(ft);
        if(!r.ok) throw new Error('fail');
        if(r.redirected){
          if(pf){pf.style.width='100%'; pf.innerText='100%';} if(pp) pp.innerText='100%';
          window.open(r.url,'_blank');
          btn.innerText=oldText; btn.disabled=false; if(loader) loader.style.display='none'; if(pw) pw.style.display='none'; document.getElementById('doneMsg').style.display='block';
          setTimeout(()=>{document.getElementById('doneMsg').style.display='none'; document.getElementById('statusIdle').style.display='block';},4000);
          return;
        }
        let blob=await r.blob(); let url=window.URL.createObjectURL(blob); let a=document.createElement('a'); a.href=url; a.download='tiktokoo_file'; document.body.appendChild(a); a.click(); a.remove();
        btn.innerText=oldText; btn.disabled=false; if(loader) loader.style.display='none'; if(pw) pw.style.display='none'; document.getElementById('doneMsg').style.display='block';
      }).catch(()=>{ clearInterval(ft); btn.innerText=oldText; btn.disabled=false; if(loader) loader.style.display='none'; if(pw) pw.style.display='none'; document.getElementById('statusIdle').style.display='block'; document.getElementById('statusIdle').innerText='Error! Try again.'; });
      return;
    }
    let xhr=new XMLHttpRequest(); xhr.open('POST',endpoint,true); xhr.responseType='blob';
    xhr.onprogress=function(ev){ if(ev.lengthComputable){ let p=85+Math.floor((ev.loaded/ev.total)*15); if(pf){pf.style.width=p+'%'; pf.innerText=p+'%';} if(pp) pp.innerText=p+'%'; if(pt) pt.innerText='Downloading... '+(ev.loaded/1024/1024).toFixed(1)+' MB'; } };
    xhr.onload=function(){ clearInterval(ft); btn.innerText=oldText; btn.disabled=false; if(xhr.status===200){ if(pf){pf.style.width='100%'; pf.innerText='100%';} if(pp) pp.innerText='100%'; let blob=xhr.response; let url=window.URL.createObjectURL(blob); let a=document.createElement('a'); a.href=url; let disp=xhr.getResponseHeader('Content-Disposition')||''; let fname='tiktokoo_file'; let m=disp.match(/filename="?([^"]+)"?/); if(m) fname=m[1]; a.download=fname; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>{ if(loader) loader.style.display='none'; if(pw) pw.style.display='none'; document.getElementById('doneMsg').style.display='block'; },500); } else { if(loader) loader.style.display='none'; if(pw) pw.style.display='none'; document.getElementById('statusIdle').style.display='block'; document.getElementById('statusIdle').innerText='Error! Invalid link.'; } };
    xhr.onerror=function(){ clearInterval(ft); btn.innerText=oldText; btn.disabled=false; if(loader) loader.style.display='none'; if(pw) pw.style.display='none'; };
    xhr.send(formData);
  });
}
</script>
</body>
</html>
"""

def download_one_video(url, folder, index):
    try:
        if 'tiktok.com' in url:
            resp = requests.get(f"https://www.tikwm.com/api/?url={url}", timeout=10).json()
            if resp.get('code') != 0: return None
            data = resp['data']; video_url = data.get('play')
            title = data.get('title', f'tiktok_{index}')[:40]
            title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip() or f"tiktok_{index}"
            fname = os.path.join(folder, f"{index}_{title}.mp4")
            with open(fname, 'wb') as f: f.write(requests.get(video_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=20).content)
            return fname
        else:
            ydl_opts = {'format': 'best[ext=mp4]/best', 'outtmpl': os.path.join(folder, f'{index}_%(title)s.%(ext)s'), 'noplaylist': True, 'merge_output_format': 'mp4', 'quiet': True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return ydl.prepare_filename(info)
    except Exception as e:
        print(f"Batch fail {url}: {e}")
        return None

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/preview')
def preview():
    url = request.args.get('url','')
    if url in preview_cache:
        t, data = preview_cache[url]
        if time.time() - t < 600:
            return jsonify(data)
    result = {'cover': None, 'title': '', 'author': ''}
    # FAST: YouTube - yt-dlp mat chalao, seedha thumbnail
    ym = re.search(r'(?:v=|/shorts/|youtu\\.be/)([a-zA-Z0-9_-]{11})', url)
    if ym:
        vid = ym.group(1)
        result = {'cover': f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg', 'title': 'YouTube Video - Ready to Download', 'author': 'YouTube'}
        preview_cache[url] = (time.time(), result)
        return jsonify(result)
    if 'drive.google.com' in url:
        m = re.search(r'/d/([a-zA-Z0-9_-]+)', url) or re.search(r'id=([a-zA-Z0-9_-]+)', url)
        if m:
            fid = m.group(1)
            result = {'cover': f'https://drive.google.com/thumbnail?id={fid}&sz=w800', 'title': 'Google Drive File - Ready to Download', 'author': 'Google Drive'}
            preview_cache[url] = (time.time(), result)
            return jsonify(result)
    if 'tiktok.com' in url:
        try:
            r = requests.get(f"https://www.tikwm.com/api/?url={url}", timeout=5).json()
            if r.get('code')==0:
                d=r['data']
                result = {'cover': d.get('cover'), 'title': d.get('title','TikTok Video')[:90], 'author': '@'+d.get('author',{}).get('unique_id','tiktok') if isinstance(d.get('author'),dict) else 'TikTok'}
                preview_cache[url] = (time.time(), result)
                return jsonify(result)
        except: pass
    try:
        ydl_opts = {'quiet': True, 'noplaylist': True, 'skip_download': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            result = {'cover': info.get('thumbnail'), 'title': (info.get('title') or 'Video')[:90], 'author': info.get('uploader') or info.get('channel') or ''}
    except: pass
    preview_cache[url] = (time.time(), result)
    return jsonify(result)

@app.route('/download-batch', methods=['POST'])
def download_batch():
    urls = [u.strip() for u in request.form.getlist('urls') if u.strip().startswith('http')]
    if not urls:
        raw = request.form.get('urls', '')
        urls = [u.strip() for u in raw.replace(',', '\n').splitlines() if u.strip().startswith('http')]
    urls = urls[:5]
    if not urls: return "No valid links", 400
    batch_id = str(uuid.uuid4())[:8]
    folder = f"downloads/batch_{batch_id}"
    os.makedirs(folder, exist_ok=True)
    downloaded = []
    for i, url in enumerate(urls, 1):
        f = download_one_video(url, folder, i)
        if f and os.path.exists(f): downloaded.append(f)
    if not downloaded: return "Could not download", 400
    zip_path = f"downloads/tiktokoo_batch_{batch_id}.zip"
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in downloaded: z.write(f, os.path.basename(f))
    return send_file(zip_path, as_attachment=True)

@app.route('/download-tiktok', methods=['POST'])
def download_tiktok():
    url = request.form.get('url')
    quality = request.form.get('quality', 'video')
    # ===== HD WALLPAPER - TikTok ke andar hi =====
    if quality == 'wallpaper':
        try:
            resp = requests.get(f"https://www.tikwm.com/api/?url={url}", timeout=10).json()
            if resp.get('code') != 0:
                return "Wallpaper Not Found", 400
            data = resp['data']
            wallpaper_url = data.get('origin_cover') or data.get('ai_dynamic_cover') or data.get('dynamic_cover') or data.get('cover')
            if not wallpaper_url:
                return "Wallpaper Not Found", 400
            return redirect(wallpaper_url)
        except Exception as e:
            return f"Error: {e}", 400
    if quality == 'mp3':
        try:
            ydl_opts = {'format': 'bestaudio/best', 'outtmpl': 'downloads/%(title)s_tiktok.%(ext)s', 'noplaylist': True, 'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}]}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                filename = filename.rsplit('.', 1)[0] + '.mp3'
            return send_file(filename, as_attachment=True)
        except:
            resp = requests.get(f"https://www.tikwm.com/api/?url={url}").json()
            if resp.get('code') != 0: return "Error", 400
            audio_url = resp['data'].get('music')
            if not audio_url: return "MP3 Not Found", 400
            return redirect(audio_url)
    # FAST: TikTok Video - Direct Redirect
    resp = requests.get(f"https://www.tikwm.com/api/?url={url}", timeout=10).json()
    if resp.get('code') != 0: return "Error", 400
    video_url = resp['data'].get('play')
    if not video_url: return "Error", 400
    return redirect(video_url)

@app.route('/download-youtube', methods=['POST'])
def download_youtube():
    url = request.form.get('url'); quality = request.form.get('quality')
    if quality == "mp3":
        ydl_opts = {'format': 'bestaudio/best', 'outtmpl': 'downloads/%(title)s.%(ext)s', 'noplaylist': True, 'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}]}
    elif quality == "1080":
        ydl_opts = {'format': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best', 'outtmpl': 'downloads/%(title)s_1080p.%(ext)s', 'noplaylist': True, 'merge_output_format': 'mp4'}
    else:
        ydl_opts = {'format': 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best', 'outtmpl': 'downloads/%(title)s_720p.%(ext)s', 'noplaylist': True, 'merge_output_format': 'mp4'}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True); filename = ydl.prepare_filename(info)
        if quality == "mp3": filename = filename.rsplit('.', 1)[0] + '.mp3'
    return send_file(filename, as_attachment=True)

@app.route('/download-instagram', methods=['POST'])
def download_instagram():
    url = request.form.get('url')
    ydl_opts = {'format': 'best[ext=mp4]/best', 'outtmpl': 'downloads/%(title)s_insta.%(ext)s', 'noplaylist': True, 'merge_output_format': 'mp4'}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True); filename = ydl.prepare_filename(info)
    return send_file(filename, as_attachment=True)

@app.route('/download-facebook', methods=['POST'])
def download_facebook():
    url = request.form.get('url')
    ydl_opts = {'format': 'best[ext=mp4]/best', 'outtmpl': 'downloads/%(title)s_fb.%(ext)s', 'noplaylist': True, 'merge_output_format': 'mp4', 'user_agent': 'Mozilla/5.0'}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True); filename = ydl.prepare_filename(info)
    return send_file(filename, as_attachment=True)

@app.route('/download-drive', methods=['POST'])
def download_drive():
    url = request.form.get('url')
    m = re.search(r'/d/([a-zA-Z0-9_-]+)', url) or re.search(r'id=([a-zA-Z0-9_-]+)', url)
    if not m: return "Invalid Drive Link", 400
    fid = m.group(1)
    return redirect(f"https://drive.google.com/uc?export=download&id={fid}")

@app.route('/download-thumbnail', methods=['POST'])
def download_thumbnail():
    url = request.form.get('url')
    vid = None
    m = re.search(r'(?:v=|/shorts/|youtu\\.be/)([a-zA-Z0-9_-]{11})', url)
    if m: vid = m.group(1)
    if vid:
        return redirect(f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg")
    try:
        ydl_opts = {'quiet': True, 'noplaylist': True, 'skip_download': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            thumb_url = info.get('thumbnail')
            if thumb_url: return redirect(thumb_url)
    except: pass
    return "Thumbnail Not Found", 400

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)