#!/usr/bin/env python3
"""Dark-glassmorphism renderer for the daily package (content/daily/DATE.json).

  python3 tools/glass.py images DATE   -> posts/DATE-carousel-N.png, stories/DATE-story-N.png, posts/DATE-cover.png
  python3 tools/glass.py reel DATE     -> reels/DATE-reel.mp4 (music from tools/music.py)
  python3 tools/glass.py check DATE    -> exit 1 on word limits, timing, hashtags or repeats from content_history.json
  python3 tools/glass.py log DATE      -> adds/updates DATE in content/content_history.json

Item fields: bg (obsidian|light|indigo|coral|mint), emoji, headline (<i>accent</i>, | = line break), sub,
tag (small pill), bubbles [[name,text]], mock {title,total,rows[[who,amount]]}, avatars [names].
"""
import datetime, html, json, os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import emojifont
HIST = os.path.join(ROOT, "content", "content_history.json")
BG = dict(obsidian=("#0B0E14", "#FFFFFF", "#6366F1"), light=("#F8FAFC", "#0B0E14", "#6366F1"),
          indigo=("#6366F1", "#FFFFFF", "#0B0E14"), coral=("#F43F5E", "#FFFFFF", "#0B0E14"), mint=("#10B981", "#0B0E14", "#FFFFFF"))
LOGO = "file://" + os.path.join(ROOT, "assets", "logo.png")

def esc(t):
    return html.escape(t or "", quote=False).replace("&lt;i&gt;", "<i>").replace("&lt;/i&gt;", "</i>").replace("|", "<br>")

def page(e, w, h, top=0, bottom=0, progress=None, zoom=False, flash=False):
    bg, fg, acc = BG[e.get("bg", "obsidian")]
    dark = e.get("bg", "obsidian") == "obsidian"
    if dark: acc = "#8B8DF8"
    glass = ("background:rgba(255,255,255,.09);border:2px solid rgba(255,255,255,.22)" if e.get("bg") not in ("light",)
             else "background:rgba(99,102,241,.08);border:2px solid rgba(11,14,20,.12)")
    n = lambda i: f'class="in" style="animation-delay:{i*140}ms;'
    body = ""
    if e.get("tag"): body += f'<div {n(0)}align-self:center;{glass};border-radius:99px;padding:14px 34px;font-size:34px;font-weight:700">{esc(e["tag"])}</div>'
    if e.get("emoji"): body += f'<div class="pop emo" style="font-size:{300 if h > 1500 else 250}px;line-height:1.05;text-align:center">{e["emoji"]}</div>'
    for i, (who, txt) in enumerate(e.get("bubbles", [])):
        body += (f'<div {n(i*3+1)}align-self:{"flex-start" if i % 2 == 0 else "flex-end"};{glass};border-radius:38px;padding:24px 38px;font-size:46px;font-weight:600">'
                 f'<b style="color:{acc}">{esc(who)}</b><br>{esc(txt)}</div>')
    if e.get("avatars"):
        body += '<div style="display:flex;justify-content:center;gap:28px">' + "".join(
            f'<div class="spot" style="animation-delay:{i*700}ms;width:200px;height:230px;{glass};border-radius:40px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:44px;font-weight:800">'
            f'<div style="font-size:90px">?</div>{esc(a)}</div>' for i, a in enumerate(e["avatars"])) + "</div>"
    if e.get("mock"):
        m = e["mock"]
        rows = "".join(f'<div {n(i+1)}display:flex;justify-content:space-between;background:rgba(16,185,129,.16);border-radius:24px;padding:26px 30px;font-size:40px;font-weight:700">'
                       f'<span>{esc(a)}</span><span style="color:#10B981">{esc(b)}</span></div>' for i, (a, b) in enumerate(m["rows"]))
        body += (f'<div style="background:#151A26;color:#fff;border:2px solid rgba(255,255,255,.18);border-radius:52px;padding:40px;display:flex;flex-direction:column;gap:18px;box-shadow:0 40px 90px rgba(0,0,0,.45)">'
                 f'<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:52px">{esc(m["title"])}</b>'
                 f'<span style="background:#6366F1;border-radius:99px;padding:8px 24px;font-size:28px;font-weight:700">Beispiel</span></div>'
                 f'<div style="font-size:34px;opacity:.7">{esc(m["total"])}</div>{rows}</div>')
    if e.get("headline"):
        size = 150 if not (e.get("mock") or e.get("bubbles")) else 92
        body += f'<div {n(2)}font-size:{size}px;font-weight:800;line-height:1.04;letter-spacing:-.03em;text-align:center" data-fit>{esc(e["headline"])}</div>'
    if e.get("sub"): body += f'<div {n(4)}font-size:44px;font-weight:600;text-align:center;opacity:.88">{esc(e["sub"])}</div>'
    bar = f'<div style="position:absolute;left:0;top:0;height:14px;width:{progress*100:.2f}%;background:#10B981"></div>' if progress is not None else ""
    fl = '<div class="flash"></div>' if flash else ""
    return emojifont.inject(f'''<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0}}*{{box-sizing:border-box}}i{{font-style:normal;color:{acc}}}
.emo{{font-family:'EVEmoji','Noto Color Emoji'}}
@keyframes in{{from{{opacity:0;transform:translateY(50px)}}to{{opacity:1;transform:none}}}}
@keyframes pop{{0%{{transform:scale(.6);opacity:0}}70%{{transform:scale(1.08);opacity:1}}100%{{transform:scale(1)}}}}
@keyframes zoom{{0%{{transform:scale(1.15)}}12%,100%{{transform:scale(1)}}}}
@keyframes flash{{from{{opacity:.9}}to{{opacity:0}}}}
@keyframes spot{{0%,30%{{background:#6366F1;transform:scale(1.08)}}45%,100%{{transform:none}}}}
.in{{animation:in .35s both}}.pop{{animation:pop .45s both}}.spot{{animation:spot 2.8s infinite}}
.flash{{position:absolute;inset:0;background:#fff;animation:flash .22s both;pointer-events:none}}
</style></head><body><div style="width:{w}px;height:{h}px;position:relative;overflow:hidden;background:{bg};color:{fg};font-family:'Plus Jakarta Sans','Inter Display','Inter',sans-serif">
<div style="position:absolute;width:900px;height:900px;left:-300px;top:-250px;border-radius:50%;background:radial-gradient(circle,rgba(99,102,241,.55),transparent 68%)"></div>
<div style="position:absolute;width:900px;height:900px;right:-350px;bottom:-280px;border-radius:50%;background:radial-gradient(circle,rgba(16,185,129,.35),transparent 68%)"></div>
<div style="position:absolute;inset:0;{"animation:zoom 3s both" if zoom else ""}">
<div style="position:absolute;left:0;right:0;top:{top+60}px;display:flex;justify-content:center;align-items:center;gap:18px;font-size:40px;font-weight:800;letter-spacing:.24em"><img src="{LOGO}" style="width:70px;height:70px;border-radius:18px">EVENTUN</div>
<div id="box" style="position:absolute;left:80px;right:80px;top:{top+180}px;bottom:{bottom+140}px;display:flex;flex-direction:column;justify-content:center;gap:40px">{body}</div>
<div style="position:absolute;left:0;right:0;bottom:{bottom+50}px;text-align:center;font-size:40px;font-weight:800">eventun.de</div></div>{bar}{fl}</div>
<script>document.fonts.ready.then(function(){{[].forEach.call(document.querySelectorAll('[data-fit]'),function(el){{var s=parseFloat(el.style.fontSize);
while(el.scrollWidth>el.clientWidth&&s>40){{s-=4;el.style.fontSize=s+'px'}}var b=document.getElementById('box');
while(b.scrollHeight>b.clientHeight&&s>40){{s-=4;el.style.fontSize=s+'px'}}}});document.body.dataset.ready=1}})</script></body></html>''')

def load(date): return json.load(open(os.path.join(ROOT, "content", "daily", date + ".json")))

def opened(pg, tmp, h):
    p = os.path.join(tmp, "p.html"); open(p, "w").write(h)
    pg.goto("file://" + p); emojifont.wait(pg); pg.wait_for_selector("body[data-ready]")

def images(date):
    from playwright.sync_api import sync_playwright
    d = load(date); tmp = tempfile.mkdtemp(dir=ROOT)
    jobs = [(c, 1080, 1350, f"posts/{date}-carousel-{i+1}.png", 0, 0) for i, c in enumerate(d["carousel"])]
    jobs += [(c, 1080, 1920, f"stories/{date}-story-{i+1}.png", 120, 220) for i, c in enumerate(d["stories"])]
    jobs += [(d["reel"]["cover"], 1080, 1920, f"posts/{date}-cover.png", 285, 285)]
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            for e, w, h, out, t, bt in jobs:
                pg = b.new_page(viewport={"width": w, "height": h}); opened(pg, tmp, page(e, w, h, t, bt))
                pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=9000});")
                if e.get("avatars"): pg.evaluate("document.getAnimations().forEach(a=>a.cancel())")
                pg.screenshot(path=os.path.join(ROOT, out)); pg.close(); print(out)
    finally: shutil.rmtree(tmp, ignore_errors=True)

def reel(date):
    from playwright.sync_api import sync_playwright
    import music
    d = load(date); r = d["reel"]; total = r["scenes"][-1]["end"]; FPS = 30
    tmp = tempfile.mkdtemp(dir=ROOT); silent = os.path.join(tmp, "v.mp4"); wav = os.path.join(tmp, "m.wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
            for k, s in enumerate(r["scenes"]):
                a, z = int(round(s["start"] * FPS)), int(round(s["end"] * FPS))
                opened(pg, tmp, page(s, 1080, 1920, 120, 220, progress=0, zoom=k not in (0, len(r["scenes"]) - 1), flash=k > 0))
                pg.evaluate("window.bar=document.querySelector('[style*=\"height:14px\"]');document.getAnimations().forEach(x=>x.pause())")
                for f in range(a, z):
                    t = (f - a) / FPS * 1000
                    # first scene starts fully visible: it is the cover frame and the loop target
                    t = t + 2000 if k == 0 else t
                    pg.evaluate("([t,p])=>{document.getAnimations().forEach(x=>x.currentTime=t);bar.style.width=p+'%'}", [t, 100 * f / FPS / total])
                    ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        if ff.wait(): raise SystemExit("ffmpeg failed")
        print(music.make_track(wav, total, r["music"], date, [s["start"] for s in r["scenes"][1:]]))
        out = os.path.join(ROOT, "reels", date + "-reel.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "160k", "-t", str(total), "-movflags", "+faststart", out], check=True)
        print(out, total)
    finally: shutil.rmtree(tmp, ignore_errors=True)

def words(s): return re.findall(r"[a-zäöüß0-9]+", re.sub(r"<[^>]+>|\|", " ", (s or "").lower()))

def hooks(d):
    return [d["reel"]["scenes"][0]["headline"], d["reel"]["cover"]["headline"], d["carousel"][0]["headline"], d["stories"][0]["headline"], d["caption"]["line_1"]]

def history(): return json.load(open(HIST)) if os.path.exists(HIST) else []

def check(date):
    d = load(date); err = []; prev = 0
    for s in d["reel"]["scenes"]:
        if s["start"] != prev or s["end"] - s["start"] > 3.5: err.append(f"timing at {s['start']}")
        prev = s["end"]
        if len(words(s.get("headline"))) > 6: err.append("reel text > 6 words: " + s["headline"])
    if not 15 <= prev <= 35: err.append("reel length must be 15-35 s")
    for c in d["carousel"] + d["stories"]:
        if len(words(c.get("headline"))) > 7: err.append("headline > 7 words: " + c["headline"])
    if not 5 <= len(d["carousel"]) <= 7 or len(d["stories"]) != 4: err.append("need 5-7 carousel slides and 4 stories")
    if not 5 <= len(d["caption"]["hashtags"]) <= 7: err.append("need 5-7 hashtags")
    day = datetime.date.fromisoformat(date)
    old = [h for h in history() if h["date"] != date]
    grams = lambda t: {" ".join(words(t)[i:i+3]) for i in range(len(words(t)) - 2)}
    mine = set().union(*map(grams, hooks(d)))
    for h in old:
        if h["topic"].lower() == d["metadata"]["topic"].lower(): err.append("topic already used on " + h["date"])
        rep = mine & set().union(set(), *map(grams, h["hooks"]))
        if rep and abs((day - datetime.date.fromisoformat(h["date"])).days) <= 60: err.append(f"hook phrase repeats {h['date']}: {sorted(rep)}")
        if h.get("pillar") and abs((day - datetime.date.fromisoformat(h["date"])).days) == 1 and h["pillar"] == d["metadata"]["pillar"]:
            err.append("same pillar as the neighbouring day " + h["date"])
    print("\n".join(err) or "OK"); sys.exit(1 if err else 0)

def log(date, status="scheduled"):
    d = load(date); m = d["metadata"]
    rows = [h for h in history() if h["date"] != date]
    rows.append(dict(date=date, status=status, topic=m["topic"], pillar=m["pillar"], goal=m["primary_goal"], format="reel+carousel+4 stories", hooks=hooks(d)))
    json.dump(sorted(rows, key=lambda h: h["date"]), open(HIST, "w"), ensure_ascii=False, indent=1); print("history:", len(rows))

if __name__ == "__main__":
    dict(images=images, reel=reel, check=check, log=log)[sys.argv[1]](*sys.argv[2:])
