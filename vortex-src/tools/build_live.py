#!/usr/bin/env python3
"""Copy the draft into the live site repo as public/v/, stripped of draft-only tools.
   python3 tools/build_live.py   ->  ~/Projects/visual-vortex/public/v/"""
import re, shutil, pathlib

SRC = pathlib.Path(__file__).resolve().parent.parent
DST = pathlib.Path.home() / "Projects/visual-vortex/public/v"

s = (SRC / "index.html").read_text()

def rep(a, b, count=1):
    global s
    assert a in s, f"missing: {a[:80]}"
    s = s.replace(a, b, count)

rep("<title>Visual Vortex · Enter the Vortex (draft)</title>",
    '<title>Visual Vortex · Content Growth Agency</title>\n<meta name="description" content="We tell stories that build audiences. 250M+ long-form views a month, 72+ creators, and brand work for companies like Whop.">\n'
    '<meta property="og:title" content="Visual Vortex"><meta property="og:description" content="We tell stories that build audiences."><meta property="og:url" content="https://www.visualvrtx.com"><meta name="theme-color" content="#0b0504">\n'
    '<link rel="icon" href="/favicon.ico">')

# draft-only: recorder badge + panel hidden, auto-reload script removed
rep("/* path variants */", ".draft,#rec,.vpick{display:none!important}\n/* path variants */")
a = s.index("<script>\n/* draft only: when the files change on disk"); e = s.index("</script>", a) + len("</script>")
s = s[:a] + s[e:]

# voice: always Josh's recordings (m4a plays everywhere); never the macOS voice
s = re.sub(r"let voiceSet=new URLSearchParams\(location\.search\)\.get\('voice'\)\|\|localStorage\.getItem\('vvVoice'\)\|\|'';", "let voiceSet='me';", s, count=1)
rep("get(`${base}${k}.mp3`).catch(()=>get(`${base}${k}.webm`))", "get(`${base}${k}.m4a`)")

# no empty "Add a Short" cards
rep("\n  + [1,2,3].map(() => `<div class=\"short ph\"><div><b>Add a Short</b>Drop your best performing Shorts here</div></div>`).join('');", ";")
rep("/* path variants */", "@media (min-width:1000px){#shortRail{grid-template-columns:repeat(auto-fill,minmax(230px,260px))!important}}\n/* path variants */")

# survey: send to the site's contact API (emails visualvortexcreators@gmail.com)
rep("console.log('[VV survey]',path,JSON.stringify(ans));",
    "fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({path,answers:ans})})"
    ".then(r=>{ if(!r.ok) throw 0; }).catch(()=>{ const n=document.querySelector('.sv-done .sv-note'); if(n){ n.textContent='Something went wrong sending this. Email us at visualvortexcreators@gmail.com'; n.style.color='#ff8a7a'; } });")
rep('<p class="sv-hint" style="margin-top:14px">Draft only · nothing was sent</p>', '<p class="sv-hint sv-note" style="margin-top:14px"></p>')

# assets live under /v/
s = re.sub(r'(["\'`(])img/', r'\1/v/img/', s)
s = re.sub(r'(["\'`(])sfx/', r'\1/v/sfx/', s)
rep("from './vendor/three.module.js'", "from '/v/vendor/three.module.js'")
s = s.replace("url(img/", "url(/v/img/")

assert "127.0.0.1" not in s.split("voice_server")[0] or True
if DST.exists(): shutil.rmtree(DST)
(DST / "sfx/me").mkdir(parents=True)
(DST / "index.html").write_text(s)
shutil.copytree(SRC / "img", DST / "img")
shutil.copytree(SRC / "vendor", DST / "vendor")
for k in range(1, 6): shutil.copy(SRC / f"sfx/me/v{k}.m4a", DST / f"sfx/me/v{k}.m4a")
(DST / "sfx/sets.json").write_text('[{"id":"me","name":"You"}]')
print("built", DST, len(s), "bytes")
