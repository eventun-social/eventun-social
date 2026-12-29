#!/usr/bin/env python3
"""Dark-glassmorphism renderer for the daily package (content/daily/DATE.json).

  python3 tools/glass.py story DATE    -> stories/DATE-story-N.mp4 (7 s each, own music style)
  python3 tools/glass.py md DATE       -> content/daily/DATE.md
  python3 tools/glass.py reel DATE     -> reels/DATE-reel.mp4 (music from tools/music.py)
  python3 tools/glass.py mix DATE      -> prints the ffmpeg command that lays the ElevenLabs voice on the reel
  python3 tools/glass.py check DATE    -> exit 1 on wrong volume or times, cartoon prompts, word limits, timing, hashtags or repeats from content_history.json
  python3 tools/glass.py images DATE   -> only for packages up to 2026-12-29: posts/DATE-photo.png
  python3 tools/glass.py log DATE      -> adds/updates DATE in content/content_history.json

Item fields: bg (midnight|snow|indigo|coral|mint|gold), emoji, headline (<i>accent</i>, | = line break), sub,
tag (small pill), bubbles [[name,text]], mock {title,total,rows[[who,amount]]}, avatars [[name, emoji]], time, scenes (animated story).
"""
import datetime, html, json, os, random, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import emojifont
HIST = os.path.join(ROOT, "content", "content_history.json")
BG = dict(midnight=("#0F172A", "#F8FAFC", "#818CF8"), snow=("#F8FAFC", "#0F172A", "#6366F1"), indigo=("#6366F1", "#FFFFFF", "#FACC15"),
          coral=("#FF4D6D", "#FFFFFF", "#0F172A"), mint=("#34D399", "#0F172A", "#FFFFFF"), gold=("#FACC15", "#0F172A", "#6366F1"))
LOGO = "file://" + os.path.join(ROOT, "assets", "logo.png")
REEL_TIME, REEL_DUE, STORY_TIMES = "18:00", "17:50", ["12:15", "20:00"]   # Europe/Berlin, every day; 1 reel + 2 stories, no photo (owner, 2026-12-29). REEL_DUE = time in Buffer, which publishes some minutes late
FRAMINGS = ("selfie", "table", "side")   # talking scenes: large selfie, phone standing on something (waist-up), filmed by a friend from the side
ENGINES = ("todernst", "gegner", "status", "falsche-logik", "bild-luege", "falscher-rahmen", "gestaendnis", "ragebait", "antiklimax", "vier-toene")   # joke engines, see HUMOR.md

STICKERS = os.path.join(ROOT, "assets", "stickers")
CAST = {"Mia": "headset", "Ben": "cowboy", "Ali": "zwinker", "Jule": "cool-blau"}  # example names keep one face

def stick(name, size, style=""):
    """Eventun avatar sticker (the ones users can pick on eventun.de)."""
    return (f'<img src="file://{STICKERS}/{name}.png" style="width:{size}px;height:{size}px;object-fit:contain;'
            f'vertical-align:middle;filter:drop-shadow(0 18px 26px rgba(15,23,42,.35));{style}">')

def esc(t):
    return html.escape(t or "", quote=False).replace("&lt;i&gt;", "<i>").replace("&lt;/i&gt;", "</i>").replace("|", "<br>")

def festive(h):
    """Christmas layer: garland lights, falling snow, sparkles (class amb = runs on the global clock)."""
    r = random.Random(7); out = ""
    for i in range(17):
        x = i * 66 + 4; y = 14 + 26 * abs((i % 6) - 2.5) / 2.5; c = ["#FACC15", "#FF4D6D", "#6366F1", "#34D399"][i % 4]
        out += f'<div class="amb" style="position:absolute;left:{x}px;top:{y}px;width:24px;height:34px;border-radius:50%;background:{c};box-shadow:0 0 30px 10px {c}88;animation:twinkle 1.3s {-i*0.21}s infinite alternate"></div>'
    for i in range(46):
        sz = r.randint(6, 16); d = r.uniform(6, 12)
        out += f'<div class="amb" style="position:absolute;left:{r.randint(0,1070)}px;top:-30px;width:{sz}px;height:{sz}px;border-radius:50%;background:#fff;box-shadow:0 0 10px #fff;opacity:{r.uniform(.45,.95):.2f};animation:snow {d:.2f}s linear {-r.uniform(0,d):.2f}s infinite;--fall:{h+80}px"></div>'
    for i, (x, y) in enumerate([(70, .13), (960, .2), (90, .82), (950, .76), (880, .55)]):
        out += f'<div class="amb" style="position:absolute;left:{x}px;top:{int(h*y)}px;font-size:52px;color:#FACC15;text-shadow:0 0 22px #FACC15;animation:twinkle 1.1s {-i*0.37}s infinite alternate">✦</div>'
    return out

def kinetic(text, start=250):
    """Word-by-word bouncy headline; keeps <i> accents and | line breaks."""
    out = []; acc = False; k = 0
    for line in (text or "").split("|"):
        ws = []
        for w in line.split(" "):
            if "<i>" in w: acc = True
            clean = html.escape(w.replace("<i>", "").replace("</i>", ""), quote=False)
            ws.append(f'<span class="word" style="animation-delay:{start+k*110}ms">{"<i>" + clean + "</i>" if acc else clean}</span>'); k += 1
            if "</i>" in w: acc = False
        out.append(" ".join(ws))
    return "<br>".join(out)

ART = ("receipt", "bignum", "checklist", "notify", "versus", "gift", "qr", "signup", "recap", "types", "convert", "screen")

def art(e):
    """Avatar-free visuals. e["art"] = {"type": one of ART, ...}."""
    a = e["art"]; t = a["type"]
    card = "background:#fff;color:#0F172A;border-radius:44px;box-shadow:0 40px 80px rgba(15,23,42,.35)"
    pill = lambda c: f"background:{c};border-radius:99px;padding:6px 26px"
    if t == "receipt":    # title, lines [[label, value]], total
        rows = "".join(f'<div class="side" style="animation-delay:{300+i*350}ms;display:flex;justify-content:space-between;gap:30px"><span>{esc(l)}</span><b>{esc(v)}</b></div>' for i, (l, v) in enumerate(a["lines"]))
        return (f'<div class="pop" style="align-self:center;width:760px;{card};border-radius:20px;padding:44px 52px;font-size:42px;display:flex;flex-direction:column;gap:20px;transform-origin:top;rotate:-3deg">'
                f'<b style="text-align:center;font-size:50px;letter-spacing:.1em">{esc(a["title"])}</b><div style="border-top:5px dashed #6366F1"></div>{rows}'
                f'<div style="border-top:5px dashed #6366F1"></div><div style="display:flex;justify-content:space-between;font-size:54px"><b>Summe</b><b>{esc(a["total"])}</b></div>'
                f'<div style="text-align:center;font-size:32px;font-weight:800">Beispiel</div></div>')
    if t == "bignum":     # value, label
        return (f'<div class="pop" style="text-align:center"><div class="float" style="font-size:{a.get("size", 330)}px;font-weight:900;line-height:1;letter-spacing:-.05em;color:#FACC15;-webkit-text-stroke:10px #0F172A;paint-order:stroke fill">{esc(a["value"])}</div>'
                f'<div style="font-size:48px;font-weight:800;margin-top:16px">{esc(a.get("label"))}</div></div>')
    if t == "checklist":  # items [[text, done]]
        rows = "".join(f'<div class="side" style="animation-delay:{250+i*450}ms;{card};padding:28px 36px;display:flex;align-items:center;gap:30px;font-size:46px;font-weight:700">'
                       f'<span style="width:68px;height:68px;border-radius:20px;border:6px solid {"#22C55E" if d else "#FF4D6D"};background:{"#34D399" if d else "#fff"};display:flex;align-items:center;justify-content:center;flex:none">{"✓" if d else ""}</span>{esc(x)}</div>' for i, (x, d) in enumerate(a["items"]))
        return f'<div style="display:flex;flex-direction:column;gap:24px">{rows}</div>'
    if t == "notify":     # clock, items [[app, text]]
        rows = "".join(f'<div class="side" style="animation-delay:{400+i*600}ms;{card};padding:28px 36px;font-size:40px"><div style="display:flex;justify-content:space-between;font-size:30px;font-weight:800;color:#6366F1"><span>{esc(x)}</span><span>jetzt</span></div>{esc(y)}</div>' for i, (x, y) in enumerate(a["items"]))
        return f'<div style="display:flex;flex-direction:column;gap:22px"><div class="pop" style="text-align:center;font-size:170px;font-weight:800;line-height:1">{esc(a.get("clock", "23:47"))}</div>{rows}</div>'
    if t == "versus":     # left [emoji, text], right [emoji, text]
        side = lambda x, c, r: f'<div class="pop" style="flex:1;{card};background:{c};padding:44px 20px;text-align:center;rotate:{r}deg"><div class="emo float" style="font-size:170px">{x[0]}</div><b style="font-size:46px">{esc(x[1])}</b></div>'
        return (f'<div style="display:flex;align-items:center;gap:20px">{side(a["left"], "#FACC15", -4)}<b class="pop" style="font-size:70px;{pill("#fff")};color:#0F172A">VS</b>{side(a["right"], "#34D399", 4)}</div>')
    if t == "gift":       # label
        return (f'<div class="pop" style="align-self:center;text-align:center"><div class="float" style="width:420px;height:340px;margin:60px auto 0;background:#FF4D6D;border-radius:36px;position:relative;box-shadow:0 40px 80px rgba(15,23,42,.4)">'
                f'<div style="position:absolute;left:175px;top:0;width:70px;height:100%;background:#FACC15"></div><div style="position:absolute;left:-30px;top:-50px;width:480px;height:100px;border-radius:24px;background:#6366F1"></div>'
                f'<div style="position:absolute;left:135px;top:-130px;font-size:150px;line-height:1" class="emo">🎀</div></div><div style="margin-top:34px;{pill("#fff")};color:#0F172A;font-size:44px;font-weight:800;display:inline-block">{esc(a.get("label"))}</div></div>')
    if t == "qr":         # label, title: invite card with a decorative (not scannable) QR-like pattern, marked Beispiel
        r = random.Random(a.get("seed", 3)); n = 21; cells = ""; c = a.get("cell", 24)
        fin = lambda x, y: any(ox <= x < ox + 7 and oy <= y < oy + 7 for ox, oy in ((0, 0), (14, 0), (0, 14)))
        for y in range(n):
            for x in range(n):
                if fin(x, y):
                    lx, ly = x % 7 if x < 7 else (x - 14) % 7, y % 7 if y < 7 else (y - 14) % 7
                    on = lx in (0, 6) or ly in (0, 6) or (2 <= lx <= 4 and 2 <= ly <= 4)
                else: on = r.random() < .48
                if on: cells += f'<div style="position:absolute;left:{x*c}px;top:{y*c}px;width:{c}px;height:{c}px;background:#0F172A;border-radius:5px"></div>'
        return (f'<div class="pop" style="align-self:center;{card};padding:46px 46px 34px;text-align:center;rotate:3deg">'
                f'<div style="font-size:40px;font-weight:800;margin-bottom:26px">{esc(a.get("title", "Einladung"))}</div>'
                f'<div style="position:relative;width:{n*c}px;height:{n*c}px;margin:0 auto">{cells}'
                f'<div class="float emo" style="position:absolute;left:50%;top:50%;margin:-52px 0 0 -52px;width:104px;height:104px;background:#fff;border-radius:26px;display:flex;align-items:center;justify-content:center;font-size:70px">{a.get("icon", "⭐")}</div></div>'
                f'<div style="margin-top:26px;display:flex;justify-content:center;gap:16px;font-size:32px;font-weight:800"><span style="{pill("#FACC15")}">Beispiel</span><span style="{pill("#E0E7FF")}">{esc(a.get("label", "QR oder Link"))}</span></div></div>')
    if t == "signup":     # title, fields [[label, value, needed]]: sign-up form mockup, unneeded fields struck through
        rows = "".join(f'<div class="side" style="animation-delay:{300+i*500}ms;display:flex;justify-content:space-between;align-items:center;gap:24px;border-radius:24px;padding:24px 30px;font-size:42px;font-weight:700;'
                       f'{"background:#DCFCE7;border:5px solid #22C55E" if ok else "background:#F1F5F9;border:5px dashed #CBD5E1;color:#94A3B8"}">'
                       f'<span style="{"" if ok else "text-decoration:line-through;text-decoration-thickness:5px;text-decoration-color:#FF4D6D"}">{esc(l)}</span>'
                       f'<span style="font-size:36px">{esc(v)} {"✓" if ok else "✗"}</span></div>' for i, (l, v, ok) in enumerate(a["fields"]))
        return (f'<div class="pop" style="{card};padding:44px;display:flex;flex-direction:column;gap:22px">'
                f'<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:50px">{esc(a.get("title", "Registrieren"))}</b>'
                f'<span style="{pill("#FACC15")};font-size:30px;font-weight:800">Beispiel</span></div>{rows}</div>')
    if t == "recap":      # title, rows [[emoji, label, value, missing]]: holiday tally card, a missing row gets a coral dashed outline and a stamp
        rows = "".join(f'<div class="side" style="animation-delay:{300+i*450}ms;display:flex;align-items:center;gap:24px;border-radius:26px;padding:20px 28px;font-size:40px;font-weight:700;'
                       f'{"border:5px dashed #FF4D6D;background:#FFF1F2" if miss else "background:#EEF2FF"}">'
                       f'<span class="emo" style="font-size:60px">{em}</span><span style="flex:1">{esc(l)}</span>'
                       f'<b style="{pill("#FF4D6D") + ";color:#fff" if miss else pill("#34D399")}">{esc(v)}</b></div>' for i, (em, l, v, miss) in enumerate(a["rows"]))
        return (f'<div class="pop" style="{card};padding:42px 44px;display:flex;flex-direction:column;gap:20px;rotate:-2deg">'
                f'<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:46px">{esc(a.get("title", "Kassensturz"))}</b>'
                f'<span style="{pill("#FACC15")};font-size:30px;font-weight:800">Beispiel</span></div>{rows}'
                f'<div style="text-align:center;font-size:34px;font-weight:800;color:#6366F1">{esc(a.get("foot", ""))}</div></div>')
    if t == "types":      # items [[emoji, name, quote]] (4): 2x2 grid of character cards ("which one are you?"), marked Beispiel
        cols = ["#FACC15", "#34D399", "#FF4D6D", "#E0E7FF"]
        tiles = "".join(f'<div class="pop" style="animation-delay:{250+i*350}ms;{card};padding:30px 22px 26px;text-align:center;rotate:{(-3,2,2,-3)[i%4]}deg;border-top:22px solid {cols[i%4]}">'
                        f'<div class="emo float" style="font-size:120px;line-height:1.1">{em}</div><b style="display:block;font-size:40px;margin-top:8px">{esc(nm)}</b>'
                        f'<div style="font-size:31px;font-weight:600;color:#475569;margin-top:6px">{esc(q)}</div></div>' for i, (em, nm, q) in enumerate(a["items"]))
        return (f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px">{tiles}</div>'
                f'<div class="in" style="align-self:center;{pill("#FACC15")};color:#0F172A;font-size:30px;font-weight:800;margin-top:-12px">Beispiel</div>')
    if t == "convert":    # title, rows [[label, from, to]], foot: currency converter card (amount in its own currency -> euro), marked Beispiel
        rows = "".join(f'<div class="side" style="animation-delay:{300+i*450}ms;display:flex;align-items:center;gap:18px;background:#EEF2FF;border-radius:26px;padding:20px 26px;font-size:38px;font-weight:700">'
                       f'<span style="flex:1">{esc(l)}</span><span style="{pill("#FACC15")}">{esc(x)}</span><b class="emo" style="font-size:40px;color:#6366F1">➜</b>'
                       f'<b style="{pill("#34D399")};min-width:170px;text-align:center">{esc(y)}</b></div>' for i, (l, x, y) in enumerate(a["rows"]))
        return (f'<div class="pop" style="{card};padding:40px 40px 30px;display:flex;flex-direction:column;gap:18px;rotate:2deg">'
                f'<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:46px">{esc(a.get("title", "Umrechnen"))}</b>'
                f'<span style="{pill("#FACC15")};font-size:30px;font-weight:800">Beispiel</span></div>{rows}'
                f'<div style="text-align:center;font-size:30px;font-weight:800;color:#6366F1">{esc(a.get("foot", ""))}</div></div>')
    if t == "screen":     # title, msg, icon, foot: machine with a blinking display (Pfandautomat, Fahrkartenautomat ...), marked Beispiel
        return (f'<div class="pop" style="align-self:center;width:{a.get("width", 700)}px;background:linear-gradient(180deg,#F1F5F9,#CBD5E1);border-radius:48px;padding:36px 40px;box-shadow:0 40px 80px rgba(15,23,42,.4);text-align:center;color:#0F172A;rotate:{a.get("rot", -2)}deg">'
                f'<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:36px;letter-spacing:.12em">{esc(a.get("title", "AUTOMAT"))}</b><span style="{pill("#FACC15")};font-size:28px;font-weight:800">Beispiel</span></div>'
                f'<div style="margin:24px 0;background:#0F172A;border-radius:28px;padding:34px 26px;border:6px solid #64748B"><div class="blink" style="color:#FF4D6D;font-family:\'DejaVu Sans Mono\',monospace;font-size:{a.get("size", 54)}px;font-weight:900;line-height:1.15;text-shadow:0 0 18px #FF4D6D">{esc(a["msg"])}</div></div>'
                f'<div style="margin:0 auto;width:{a.get("hole", 260)}px;height:{a.get("hole", 260)}px;border-radius:50%;background:#0F172A;border:16px solid #94A3B8;display:flex;align-items:center;justify-content:center;overflow:hidden"><span class="emo float" style="font-size:{int(a.get("hole", 260)*.5)}px">{a.get("icon", "🥤")}</span></div>'
                f'<div style="margin-top:20px;font-size:32px;font-weight:800">{esc(a.get("foot", ""))}</div></div>')
    raise SystemExit("unknown art type " + t)

def has_avatar(e):
    """True if this item shows an avatar sticker (at most one per carousel, stories and reel each)."""
    return bool(e.get("sticker") or (e.get("faces") and (e.get("bubbles") or e.get("mock") or e.get("avatars"))))

def visual(e):
    return e.get("sticker") or (e.get("art") or {}).get("type") or ("mock" if e.get("mock") else "bubbles" if e.get("bubbles") else e.get("emoji"))

def page(e, w, h, top=0, bottom=0, progress=None, zoom=False, flash=False):
    name = e.get("bg", "midnight"); bg, fg, acc = BG[name]
    pale = name in ("snow", "mint", "gold")
    glass = ("background:rgba(99,102,241,.10);border:2px solid rgba(15,23,42,.12)" if pale
             else "background:rgba(255,255,255,.14);border:2px solid rgba(255,255,255,.32)")
    n = lambda i: f'class="in" style="animation-delay:{i*180}ms;'
    body = ""
    faces = CAST if e.get("faces") else {}   # avatar faces are opt-in
    if e.get("tag"): body += f'<div {n(0)}order:{-2 if e.get("flip") else 0};align-self:center;{glass};border-radius:99px;padding:14px 34px;font-size:36px;font-weight:800">{esc(e["tag"])}</div>'
    if e.get("sticker"): body += f'<div class="pop" style="text-align:center"><div class="float">{stick(e["sticker"], 560 if h > 1500 else 440)}</div></div>'
    elif e.get("emoji"): body += f'<div class="pop" style="margin:24px 0"><div class="emo float" style="font-size:{300 if h > 1500 else 240}px;line-height:1.05;text-align:center">{e["emoji"]}</div></div>'
    if e.get("art"): body += art(e)
    for i, (who, txt) in enumerate(e.get("bubbles", [])):
        body += (f'<div class="side" style="animation-delay:{i*550}ms;align-self:{"flex-start" if i % 2 == 0 else "flex-end"};{glass};border-radius:40px;padding:24px 40px;font-size:48px;font-weight:700">'
                 f'<div style="display:flex;align-items:center;gap:26px">{stick(faces[who], 150) if who in faces else ""}<div><b style="color:{acc}">{esc(who)}</b><br>{esc(txt)}</div></div></div>')
    if e.get("avatars"):
        body += '<div style="display:flex;justify-content:center;gap:26px;margin-top:36px">' + "".join(
            f'<div class="spot" style="animation-delay:{i*600}ms;width:204px;height:250px;{glass};border-radius:44px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:46px;font-weight:800">'
            f'<div class="emo float" style="font-size:96px">{stick(faces[a], 170) if a in faces else f}</div>{esc(a)}</div>' for i, (a, f) in enumerate(e["avatars"])) + "</div>"
    if e.get("mock"):
        m = e["mock"]
        rows = "".join(f'<div class="side" style="animation-delay:{300+i*550}ms;display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.12);border-left:14px solid #34D399;border-radius:26px;padding:28px 30px;font-size:42px;font-weight:700">'
                       f'<span style="display:flex;align-items:center;gap:18px">{stick(faces[a.split()[0]], 84) if a.split()[0] in faces else ""}{esc(a)}</span><span style="background:#34D399;color:#0F172A;border-radius:99px;padding:4px 24px">{esc(b)}</span></div>' for i, (a, b) in enumerate(m["rows"]))
        body += (f'<div class="pop" style="background:linear-gradient(160deg,#1E1B4B,#312E81);color:#fff;border:3px solid #818CF8;border-radius:56px;padding:40px;display:flex;flex-direction:column;gap:20px;box-shadow:0 40px 90px rgba(15,23,42,.45)">'
                 f'<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:52px">{esc(m["title"])}</b>'
                 f'<span style="background:#FACC15;color:#0F172A;border-radius:99px;padding:8px 24px;font-size:30px;font-weight:800">Beispiel</span></div>'
                 f'<div style="font-size:36px;opacity:.8">{esc(m["total"])}</div>{rows}</div>')
    if e.get("headline"):
        size = 140 if not (e.get("mock") or e.get("bubbles") or e.get("art")) else 90
        body += f'<div style="order:{-1 if e.get("flip") else 0};font-size:{size}px;font-weight:800;line-height:1.08;letter-spacing:-.03em;text-align:center" data-fit>{kinetic(e["headline"])}</div>'
    if e.get("sub"): body += f'<div {n(5)}align-self:center;{glass};border-radius:36px;padding:18px 34px;font-size:44px;font-weight:700;text-align:center">{esc(e["sub"])}</div>'
    bar = (f'<div id="bar" style="position:absolute;left:0;top:0;height:16px;width:{progress*100:.2f}%;background:linear-gradient(90deg,#FF4D6D,#FACC15,#34D399)"></div>') if progress is not None else ""
    fl = '<div class="flash"></div>' if flash else ""
    glow = lambda pos, c: f'<div class="amb" style="position:absolute;width:1000px;height:1000px;{pos};border-radius:50%;background:radial-gradient(circle,{c},transparent 68%);animation:breathe 3s ease-in-out infinite alternate"></div>'
    glows = "" if pale and name != "snow" else glow("left:-330px;top:-280px", "rgba(99,102,241,.55)") + glow("right:-360px;bottom:-300px", "rgba(255,77,109,.45)")
    return emojifont.inject(f'''<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0}}*{{box-sizing:border-box}}i{{font-style:normal;color:{acc}}}
.emo{{font-family:'EVEmoji','Noto Color Emoji'}}.word{{display:inline-block}}
@keyframes in{{from{{opacity:0;transform:translateY(60px)}}to{{opacity:1;transform:none}}}}
@keyframes word{{0%{{opacity:0;transform:translateY(70px) scale(.5) rotate(-8deg)}}65%{{opacity:1;transform:translateY(-12px) scale(1.12) rotate(2deg)}}100%{{opacity:1;transform:none}}}}
@keyframes side{{0%{{opacity:0;transform:translateX(260px) scale(.8)}}70%{{opacity:1;transform:translateX(-18px) scale(1.03)}}100%{{opacity:1;transform:none}}}}
@keyframes pop{{0%{{transform:scale(.3) rotate(-14deg);opacity:0}}65%{{transform:scale(1.14) rotate(4deg);opacity:1}}100%{{transform:none;opacity:1}}}}
@keyframes float{{from{{transform:translateY(-16px) rotate(-5deg)}}to{{transform:translateY(16px) rotate(5deg)}}}}
@keyframes zoom{{0%{{transform:scale(1.15)}}14%{{transform:scale(1)}}100%{{transform:scale(1.05)}}}}
@keyframes flash{{from{{opacity:.95}}to{{opacity:0}}}}
@keyframes spot{{0%,30%{{transform:translateY(-34px) scale(1.1);box-shadow:0 0 50px 14px #FACC15}}45%,100%{{transform:none;box-shadow:none}}}}
@keyframes snow{{from{{transform:translate(0,0)}}50%{{transform:translate(34px,calc(var(--fall)/2))}}to{{transform:translate(0,var(--fall))}}}}
@keyframes twinkle{{from{{opacity:.35;transform:scale(.75)}}to{{opacity:1;transform:scale(1.15)}}}}
@keyframes breathe{{from{{transform:scale(.9)}}to{{transform:scale(1.12)}}}}
@keyframes wobble{{from{{transform:rotate(-4deg) scale(1)}}to{{transform:rotate(4deg) scale(1.08)}}}}
@keyframes meme{{0%{{opacity:0;transform:scale(2.4) rotate(14deg)}}55%{{opacity:1;transform:scale(.9) rotate(-8deg)}}75%{{transform:scale(1.06) rotate(-3deg)}}100%{{opacity:1;transform:scale(1) rotate(-6deg)}}}}
@keyframes wiggle{{0%,100%{{rotate:0deg}}25%{{rotate:-4deg}}75%{{rotate:4deg}}}}
@keyframes rise{{0%{{opacity:0;transform:translate(0,0) scale(.4)}}12%{{opacity:1;transform:translate(0,-80px) scale(1.15)}}100%{{opacity:0;transform:translate(var(--dx),-1100px) scale(.8) rotate(var(--rot))}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:.2}}}}
@keyframes shake{{0%,100%{{transform:none}}10%{{transform:translate(-26px,8px) rotate(-1.5deg)}}25%{{transform:translate(22px,-10px) rotate(1.2deg)}}40%{{transform:translate(-16px,6px)}}55%{{transform:translate(12px,-4px)}}70%{{transform:translate(-6px,2px)}}}}
.in{{animation:in .4s both}}.word{{animation:word .45s both}}.side{{animation:side .5s both}}.pop{{animation:pop .55s both}}
.float{{animation:float .9s ease-in-out infinite alternate}}.word i{{display:inline-block;animation:wobble .55s ease-in-out infinite alternate}}.meme{{animation:meme .5s both}}.meme>span{{display:inline-block;animation:wiggle .7s ease-in-out infinite}}.rise{{animation:rise 2.6s ease-out infinite}}.shake{{animation:shake .55s both}}.blink{{animation:blink .9s steps(1) infinite}}.spot{{animation:spot 2.4s infinite}}
.flash{{position:absolute;inset:0;background:#fff;animation:flash .25s both;pointer-events:none}}
</style></head><body><div style="width:{w}px;height:{h}px;position:relative;overflow:hidden;background:{bg};color:{fg};font-family:'Plus Jakarta Sans','Inter Display','Inter',sans-serif">
{glows}<div style="position:absolute;inset:0;{"animation:zoom 3.5s both" if zoom else ""}">
<div style="position:absolute;left:0;right:0;top:{top+100}px;display:flex;justify-content:center;align-items:center;gap:18px;font-size:40px;font-weight:800;letter-spacing:.24em"><img src="{LOGO}" style="width:70px;height:70px;border-radius:18px">EVENTUN</div>
<div id="box" class="{"shake" if e.get("shake") else ""}" style="position:absolute;left:80px;right:80px;top:{top+210}px;bottom:{bottom+130}px;display:flex;flex-direction:column;justify-content:center;gap:36px{";animation-delay:" + str(e.get("shake_at", 700)) + "ms" if e.get("shake") else ""}">{body}</div>
<div style="position:absolute;left:0;right:0;bottom:{bottom+46}px;text-align:center;font-size:40px;font-weight:800">eventun.de</div></div>
<div style="position:absolute;inset:0;pointer-events:none">{festive(h)}</div>{extras(e, h, bottom)}{bar}{fl}</div>
<script>document.fonts.ready.then(function(){{[].forEach.call(document.querySelectorAll('[data-fit]'),function(el){{var s=parseFloat(el.style.fontSize);
while(el.scrollWidth>el.clientWidth&&s>40){{s-=4;el.style.fontSize=s+'px'}}var b=document.getElementById('box');
while(b.scrollHeight>b.clientHeight&&s>40){{s-=4;el.style.fontSize=s+'px'}}}});document.body.dataset.ready=1}})</script></body></html>''')

def extras(e, h, bottom=0):
    """Meme layer: e["meme"] = sticker-like caption that slams in ("*schaut weg*"), e["react"] = emojis rising like live reactions."""
    out = ""
    if e.get("meme"):
        top = e.get("meme_y", .30 if h > 1500 else .26)
        out += (f'<div class="meme" style="position:absolute;right:60px;top:{int(h*top)}px;animation-delay:{e.get("meme_at", 900)}ms;z-index:5">'
                f'<span style="background:#0F172A;color:#FACC15;border:5px solid #FACC15;border-radius:22px;padding:12px 28px;font-size:{46 if h > 1500 else 40}px;font-weight:900;'
                f'font-style:italic;box-shadow:0 18px 40px rgba(15,23,42,.45);font-family:\'Plus Jakarta Sans\',sans-serif">{esc(e["meme"])}</span></div>')
    if e.get("react"):
        r = random.Random(len(e["react"])); em = list(e["react"]) if " " not in e["react"] else e["react"].split()
        em = [x for x in em if x.strip() and x not in ("\ufe0f", "\u200d")]
        for i in range(14):
            x = em[i % len(em)]
            out += (f'<div class="rise emo" style="position:absolute;right:{r.randint(40, 260)}px;bottom:{bottom+120}px;font-size:{r.randint(70, 110)}px;'
                    f'animation-delay:{-r.uniform(0, 2.6):.2f}s;--dx:{r.randint(-120, 60)}px;--rot:{r.randint(-30, 30)}deg;opacity:0">{x}</div>')
    return out

def load(date):
    """Since 2026-12-30 a package is 1 reel + 2 stories. Older ones also have a photo or a carousel; internally both are d["carousel"], now empty."""
    d = json.load(open(os.path.join(ROOT, "content", "daily", date + ".json")))
    if "photo" in d: d["carousel"] = [d["photo"]]; d["captions"]["carousel"] = d["captions"]["photo"]
    d.setdefault("carousel", [])
    return d

def opened(pg, tmp, h):
    p = os.path.join(tmp, "p.html"); open(p, "w").write(h)
    pg.goto("file://" + p); emojifont.wait(pg); pg.wait_for_selector("body[data-ready]")
    pg.wait_for_function("[...document.images].every(i=>i.complete&&i.naturalWidth>0)")

def images(date):
    from playwright.sync_api import sync_playwright
    d = load(date)
    if not d["carousel"]: raise SystemExit("no photo in this package: 1 reel + 2 stories a day")
    tmp = tempfile.mkdtemp(dir=ROOT)
    jobs = [({**c, "flip": i == 0}, 1080, 1350, f"posts/{date}-photo.png" if "photo" in d else f"posts/{date}-carousel-{i+1}.png", -40, 0) for i, c in enumerate(d["carousel"])]
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            for e, w, h, out, t, bt in jobs:
                pg = b.new_page(viewport={"width": w, "height": h}); opened(pg, tmp, page(e, w, h, t, bt))
                pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=a.animationName==='spot'?100:9000})")
                pg.screenshot(path=os.path.join(ROOT, out)); pg.close(); print(out)
    finally: shutil.rmtree(tmp, ignore_errors=True)

def video(scenes, out, style, seed, festive=False):
    from playwright.sync_api import sync_playwright
    import music
    total = scenes[-1]["end"]; FPS = 30
    tmp = tempfile.mkdtemp(dir=ROOT); silent = os.path.join(tmp, "v.mp4"); wav = os.path.join(tmp, "m.wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
            for k, s in enumerate(scenes):
                a, z = int(round(s["start"] * FPS)), int(round(s["end"] * FPS))
                opened(pg, tmp, page(s, 1080, 1920, 110, 200, progress=0, zoom=k > 0, flash=k > 0))
                pg.evaluate("window.anims=document.getAnimations();anims.forEach(x=>x.pause())")
                for f in range(a, z):
                    g = f / FPS * 1000
                    t = (f - a) / FPS * 1000
                    if k == 0: t += 1600  # first frame already readable: cover frame and loop target
                    pg.evaluate("([t,g,p])=>{anims.forEach(x=>x.currentTime=x.effect.target.classList.contains('amb')?g:t);document.getElementById('bar').style.width=p+'%'}",
                                [t, g, 100 * f / FPS / total])
                    ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        if ff.wait(): raise SystemExit("ffmpeg failed")
        print(music.make_track(wav, total, style, seed, [s["start"] for s in scenes[1:]], festive))
        out = os.path.join(ROOT, out)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "160k", "-t", str(total), "-movflags", "+faststart", out], check=True)
        print(out, total)
    finally: shutil.rmtree(tmp, ignore_errors=True)

def reel(date):
    d = load(date); video(d["reel"]["scenes"], f"reels/{date}-reel.mp4", d["reel"]["music"], date, date[5:7] == "12")

def story(date):
    """Animated stories: every story item that has "scenes"."""
    d = load(date)
    for i, c in enumerate(d["stories"]):
        scenes = c.get("scenes") or [{**c, "start": 0, "end": 7}]
        video(scenes, f"stories/{date}-story-{i+1}.mp4", c["music"], f"{date}s{i}", date[5:7] == "12")

def mix(date):
    """Prints the script for an eleven_sandbox node ($CLIP = pushed reel, $VOICE = speech node, output out.mp4). See README "Voice".
    reel.voice_cuts = [[from, to, at], ...]: seconds in the voice file -> second in the reel, one entry per sentence.
    reel.voice_speed (optional, e.g. 1.1): plays every cut that much faster (atempo), so a cut lasts (to - from) / speed in the reel."""
    d = load(date); r = d["reel"]; cuts = r["voice_cuts"]; total = r["scenes"][-1]["end"]; end = 0; sp = r.get("voice_speed", 1)
    for a, b, t in cuts:
        if t < end - 0.01 or b <= a or t + (b - a) / sp > total + 0.01: raise SystemExit(f"voice cut {[a, b, t]} overlaps or runs past the end")
        end = t + (b - a) / sp
    n = len(cuts); heard = [(s["start"], s["end"]) for s in d.get("ai_reel", {}).get("scenes", []) if s.get("heard")]
    box = ",highpass=f=450,highpass=f=450,lowpass=f=2800,lowpass=f=2800,volume=1.6"   # lines of an object sound like a small loudspeaker
    f = f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit={n}" + "".join(f"[i{k}]" for k in range(n)) + ";"
    for k, (a, b, t) in enumerate(cuts):
        dur = (b - a) / sp; tempo = f",atempo={sp}" if sp != 1 else ""
        f += f"[i{k}]atrim={a}:{b},asetpts=PTS-STARTPTS{tempo}{box if any(x - .01 <= t < y - .01 for x, y in heard) else ''},afade=t=in:d=0.02,afade=t=out:st={dur-0.04:.3f}:d=0.04,adelay={int(t*1000)}:all=1[v{k}];"
    f += "".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,dynaudnorm=f=200:g=5:m=8:p=0.9,loudnorm=I=-15:TP=-1.5,aresample=44100,apad=whole_dur={total},asplit=2[vo][key];"
    f += ("[0:a]volume=0.6[m];[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=350[d];"  # music dips under the voice, comes back in the gaps
          "[d][vo]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]")
    print(f'set -euo pipefail\nffmpeg -y -loglevel error -i "$CLIP" -i "$VOICE" -filter_complex "{f}" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t {total} -movflags +faststart "$OUT/out.mp4"')

def md(date):
    d = load(date)
    def table(h, rs): return "\n".join(["| " + " | ".join(h) + " |", "|" + "---|" * len(h)] + ["| " + " | ".join(str(x).replace("|", " ") for x in r) + " |" for r in rs])
    clean = lambda t: re.sub(r"</?i>", "", (t or "").replace("|", " "))
    car = d["carousel"]; name = "photo" if "photo" in d else "carousel"
    out = [f"# Eventun {date}", "## Metadaten", table(["key", "value"], [(k, v) for k, v in d["metadata"].items()]),
           "## Reel" if car else f"## Reel ({REEL_TIME}, in Buffer {REEL_DUE})", table(["Zeit", "Text", "Voiceover"], [(f'{s["start"]}-{s["end"]} s', clean(s.get("headline")), s.get("voiceover", "")) for s in d["reel"]["scenes"]])]
    if car: out += ["## Foto" if name == "photo" else "## Carousel", table(["Slide", "Text", "Zusatz"], [(i + 1, clean(c.get("headline")), c.get("sub", "")) for i, c in enumerate(car)])]
    out += ["## Stories", table(["Nr", "Zeit", "Text", "Zusatz"], [(i + 1, c["time"], clean(c.get("headline") or " / ".join(clean(x.get("headline")) for x in c["scenes"])), c.get("sub", "")) for i, c in enumerate(d["stories"])]),
            "## Captions"]
    for k in ([name] if car else []) + ["reel"]:
        c = d["captions"][k]; out += [f"**{k}**", c["text"] + "\n\n" + " ".join(c["hashtags"])]
    open(os.path.join(ROOT, "content", "daily", date + ".md"), "w").write("\n\n".join(out) + "\n")

def words(s): return re.findall(r"[a-zäöüß0-9]+", re.sub(r"<[^>]+>|\|", " ", (s or "").lower()))

WORN = ["studien zeigen", "studie zeigt", "quelle: ich", "emotional verletzt"]
BANNED = ["markier", "schick das", "schick es", "schickt das", "send this", "leite das", "an die person", "1 tap", "1-tap", "ein tap", "ein klick", "mit einem tipp"]

def hooks(d):
    return ([d["reel"]["scenes"][0]["headline"]] + [c["headline"] for c in d["carousel"][:1]] + [c["headline"] for c in d["stories"][:2]]
            + [d["captions"][k]["text"].split("\n")[0] for k in ("carousel", "reel") if k in d["captions"]])

def history(): return json.load(open(HIST)) if os.path.exists(HIST) else []

def tracks(d): return [d["reel"].get("music")] + [c.get("music") for c in d["stories"]]

def covers(d):
    """[background, visual] of every feed cover of the day; the reel (its first scene) is always the last one."""
    return [[e.get("bg", "midnight"), visual(e)] for e in d["carousel"][:1] + d["reel"]["scenes"][:1]]

def check_ai(d):
    """The ai_reel section: the 03:30 step builds the reel and both stories from it (realistic people, never cartoon)."""
    a = d.get("ai_reel"); sc = d["reel"]["scenes"]; err = []
    if not a: return ["ai_reel is missing: the 03:30 step needs it"]
    if [(s["start"], s["end"]) for s in a["scenes"]] != [(s["start"], s["end"]) for s in sc]:
        return ["ai_reel.scenes must have the same start and end times as reel.scenes"]
    for i, (s, r) in enumerate(zip(a["scenes"], sc)):
        if s.get("line") != r.get("voiceover"): err.append(f"ai_reel scene {i}: line differs from the voiceover")
        if not isinstance(s.get("talking"), bool): err.append(f"ai_reel scene {i}: \"talking\" must be true (the mouth of the main person is visible and speaks) or false")
        if s.get("talking"):
            line = s.get("line") or ""
            if re.search(r"\[[^\]]*(flüster|schrei|brüll|kreisch|lacht|kicher|wein|sing)", line) or re.search(r"(?i)\b(ha(ha)*|boah|ähm?|uff|hm+)\b", line): err.append(f"ai_reel scene {i}: no whispering, shouting, laughing, crying or sound words while the mouth is visible")
            if s.get("heard"): err.append(f"ai_reel scene {i}: \"heard\" is for objects, not for a talking mouth")
            if s.get("framing") not in FRAMINGS: err.append(f"ai_reel scene {i}: framing must be one of {', '.join(FRAMINGS)}")
            if s["end"] - s["start"] < 2.49: err.append(f"ai_reel scene {i}: a talking scene lasts 2.5 to 3.5 s")
        if s.get("keep_rendered"): continue
        if r.get("mock"): err.append(f"ai_reel scene {i}: the product mockup needs keep_rendered: true")
        if not s.get("image_prompt") or not s.get("motion_prompt"): err.append(f"ai_reel scene {i}: image_prompt and motion_prompt are needed"); continue
        p = re.sub(r"\b(no|not|not an?|without)\s+(cartoons?|3d|illustrations?|children|kids)\b", " ", (s["image_prompt"] + " " + s["motion_prompt"]).lower())
        for w in sorted(set(re.findall(r"\b(cartoon\w*|pixar\w*|3d|anime|illustration|child|children|kids?|teen\w*)\b", p))): err.append(f"ai_reel scene {i}: \"{w}\" (only realistic, invented adults)")
        for w in sorted(set(re.findall(r"\b(beautiful|cinematic|warm light|fairy lights|golden hour)\b", p))): err.append(f"ai_reel scene {i}: \"{w}\" looks like advertising, not like a phone video")
        for y in re.findall(r"(\d+)[- ]years?[- ]old", p):
            if not 20 <= int(y) <= 60: err.append(f"ai_reel scene {i}: people must be 20 to 60 years old, not {y}")
    talk = sum(s.get("talking") is True for s in a["scenes"])
    if talk > 5 or len(sc) - talk < 5: err.append(f"{talk} of {len(sc)} scenes show a talking mouth: at most 5, and at least 5 without one")
    fr = [s.get("framing") for s in a["scenes"] if s.get("talking")]
    if any(x == y for x, y in zip(fr, fr[1:])): err.append(f"two talking scenes after each other have the same framing: {fr}")
    return err

def check_humour(d):
    """HUMOR.md: few words with room for the punchline, the app only once and late, a joke that can be named."""
    m = d["metadata"]; sc = d["reel"]["scenes"]; err = []
    spoken = [re.findall(r"[^\W\d_]+|\d+", re.sub(r"\[[^\]]*\]", " ", s.get("voiceover") or "")) for s in sc]; n = sum(map(len, spoken))
    if not 60 <= n <= 80: err.append(f"{n} spoken words: 60 to 80, otherwise there is no time for the punchlines")
    if not 11 <= len(sc) <= 15: err.append(f"{len(sc)} scenes: 11 to 15")
    for i, w in enumerate(spoken):
        if len(w) > 11: err.append(f"scene {i}: {len(w)} words, at most 11")
    if len(spoken[0]) > 9: err.append("the first line has at most 9 words")
    if d["reel"].get("voice_speed", 1) > 1.1: err.append("voice_speed at most 1.1: shorten the script instead")
    app = [i for i, w in enumerate(spoken) for x in w if x.lower() == "eventun"]
    if len(app) > 1 or app and app[0] < len(sc) - 4: err.append("EVENTUN is said once, in the last 4 scenes")
    e = m.get("engines") or []
    if len(set(e)) != 2 or set(e) - set(ENGINES): err.append(f"metadata.engines: two different ones of {', '.join(ENGINES)}")
    for k in ("joke", "quote"):
        if not m.get(k): err.append(f"metadata.{k} is missing (HUMOR.md, step 5)")
    if any(x in json.dumps(d, ensure_ascii=False).lower() for x in WORN): err.append(f"worn-out phrase, one of: {', '.join(WORN)}")
    return err

def check(date):
    d = load(date); err = []; prev = 0; sc = d["reel"]["scenes"]
    for s in sc:
        if s["start"] != prev or not 1.99 < s["end"] - s["start"] < 3.51: err.append(f"timing at {s['start']}: scenes follow each other and last 2 to 3.5 s")
        prev = s["end"]
        if len(words(s.get("headline"))) > 7: err.append("reel text too long: " + s["headline"])
    if not 30 <= prev <= 35: err.append("reel length must be 30-35 s")
    if d["carousel"] or set(d["captions"]) != {"reel"}: err.append("no photo and no carousel any more: remove \"photo\" and captions.photo")
    if [c.get("time") for c in d["stories"]] != STORY_TIMES: err.append(f"exactly 2 stories, in this order: {STORY_TIMES}")
    if re.search(r"\b18[:.]30\b|halb sieben", json.dumps(d, ensure_ascii=False).lower()): err.append(f"the old reel time 18:30 is written somewhere: the reel is at {REEL_TIME}")
    if "17:50" in json.dumps([sc, d["stories"], d["captions"]], ensure_ascii=False): err.append(f"texts say {REEL_TIME}, 17:50 is only the time in Buffer")
    err += check_ai(d) + check_humour(d)
    if sum(map(has_avatar, d["stories"] + sc)) > 1: err.append("avatar on at most one story or reel scene per day")
    if has_avatar(sc[0]): err.append("no avatar on the reel cover")
    for label, items in (("stories", d["stories"]), ("reel", sc)):
        n = min(3, len(items))
        if len({"avatar" if has_avatar(e) else visual(e) for e in items}) < n: err.append(f"{label}: needs at least {n} different visuals")
    import music
    ms = tracks(d)
    if len(set(ms)) < len(ms): err.append("reel and stories need different music styles")
    for m in ms:
        if m not in music.STYLES: err.append(f"unknown music style {m}")
    if not all(s.get("voiceover") is not None for s in sc): err.append("every reel scene needs a voiceover field (may be empty)")
    for c in d["stories"]:
        if len(words(c.get("headline"))) > 7: err.append("headline > 7 words: " + c["headline"])
    c = d["captions"]["reel"]
    if not c["text"].rstrip().endswith("?"): err.append("the caption must end with a question")
    if len(c["hashtags"]) > 5 or "#" in c["text"]: err.append("max 5 hashtags, only in the hashtag list")
    new = covers(d)[-1]
    if not new[1]: err.append("the reel cover needs a visual")
    for h in history():
        gone = abs((datetime.date.fromisoformat(date) - datetime.date.fromisoformat(h["date"])).days)
        for m in set(ms) & set(h.get("music", [])) if 0 < gone <= 3 else (): err.append(f"music style {m} already used on {h['date']}")
        if gone == 1 and set(h.get("engines") or []) == set(d["metadata"].get("engines") or [0]): err.append("same joke engines as " + h["date"])
        if gone == 1 and d["metadata"].get("voice") and d["metadata"]["voice"] == h.get("voice"): err.append("same voice as " + h["date"])
        ago = (datetime.date.fromisoformat(date) - datetime.date.fromisoformat(h["date"])).days
        old = h.get("covers")
        if not old or ago == 0: continue
        if abs(ago) <= 14 and new in old: err.append(f"cover look {new} already used on {h['date']}")
        if abs(ago) <= 3 and new[1] in [o[1] for o in old]: err.append(f"cover visual {new[1]} used on {h['date']}")
        if ago == 1 and new[0] == old[-1][0]: err.append(f"cover background equals the reel cover of {h['date']}")
    blob = json.dumps(d, ensure_ascii=False).lower()
    err += ["banned phrase: " + x for x in BANNED if x in blob]
    day = datetime.date.fromisoformat(date)
    grams = lambda t: {" ".join(words(t)[i:i+3]) for i in range(len(words(t)) - 2)}
    mine = set().union(*map(grams, hooks(d)))
    for h in history():
        if h["date"] == date: continue
        gap = abs((day - datetime.date.fromisoformat(h["date"])).days)
        for key in ("topic", "angle"):
            if h.get(key) and h[key].lower() == d["metadata"][key].lower(): err.append(f"{key} already used on {h['date']}")
        rep = mine & set().union(set(), *map(grams, h["hooks"]))
        if rep and gap <= 60: err.append(f"hook phrase repeats {h['date']}: {sorted(rep)}")
        if h.get("pillar") == d["metadata"]["pillar"] and gap == 1: err.append("same pillar as neighbouring day " + h["date"])
    print("\n".join(err) or "OK"); sys.exit(1 if err else 0)

def log(date, status="scheduled"):
    d = load(date); m = d["metadata"]
    rows = [h for h in history() if h["date"] != date]
    rows.append(dict(date=date, status=status, topic=m["topic"], angle=m["angle"], pillar=m["pillar"], goal=m["primary_goal"], format="+".join((["photo" if "photo" in d else "carousel"] if d["carousel"] else []) + ["reel", f"{len(d['stories'])} stories"]), hooks=hooks(d), covers=covers(d), music=tracks(d), voice=m.get("voice"), **({"engines": m["engines"]} if m.get("engines") else {})))
    json.dump(sorted(rows, key=lambda h: h["date"]), open(HIST, "w"), ensure_ascii=False, indent=1); print("history:", len(rows))

if __name__ == "__main__":
    dict(images=images, reel=reel, mix=mix, story=story, md=md, check=check, log=log)[sys.argv[1]](*sys.argv[2:])
