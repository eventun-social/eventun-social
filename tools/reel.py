#!/usr/bin/env python3
"""EVENTUN reel renderer: animated 1080x1920 MP4 (30 fps) with a generated music bed.

  python3 tools/reel.py --entry N --date YYYY-MM-DD    -> reels/<date>-reel.mp4 (from plan[N].reel)
  python3 tools/reel.py --spec '{...}' --out file.mp4  (testing)
  python3 tools/reel.py --spec '{...}' --frames out_dir (writes key frames as JPEG for checking)

A reel spec: {"palette": "...", "music": "chill|bounce|pulse", "scenes": [ {type, ...}, ... ]}
Scene types (first scene must be "cover") and fields are documented in README.md (section "Reels").
Every scene animates with CSS keyframes; frames are captured by seeking the paused animations.
"""
import argparse, re, json, math, os, shutil, subprocess, sys, tempfile, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import P, LOGO, E, A, R, CHECK, CROSS, ARROW, FONT, plain

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
GRAD = "linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8)"
GTXT = "background:linear-gradient(90deg,#22D3FF,#B26BFF 55%,#FF2DA8);-webkit-background-clip:text;background-clip:text;color:transparent"

def acc_text(p):
    return p["ac"]

def hl(text, p):
    t = E(text).replace("&lt;i&gt;", f'<span style="{acc_text(p)}">').replace("&lt;/i&gt;", "</span>")
    return t

KEYFRAMES = """
@keyframes pop{0%{opacity:0;transform:translateY(60px) scale(.85)}60%{opacity:1;transform:translateY(-8px) scale(1.03)}100%{opacity:1;transform:none}}
@keyframes slideL{0%{opacity:0;transform:translateX(-120px)}100%{opacity:1;transform:none}}
@keyframes slideR{0%{opacity:0;transform:translateX(120px)}100%{opacity:1;transform:none}}
@keyframes rise{0%{opacity:0;transform:translateY(420px) rotate(-4deg)}100%{opacity:1;transform:translateY(0) rotate(-3deg)}}
@keyframes fade{0%{opacity:0}100%{opacity:1}}
@keyframes slam{0%{opacity:0;transform:scale(3.2)}70%{opacity:1;transform:scale(.94)}100%{opacity:1;transform:scale(1)}}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.07)}}
@keyframes drift1{0%{transform:translate(0,0)}100%{transform:translate(160px,220px)}}
@keyframes drift2{0%{transform:translate(0,0)}100%{transform:translate(-180px,-160px)}}
@keyframes zoom{0%{transform:scale(1)}100%{transform:scale(1.08)}}
@keyframes flash{0%,100%{box-shadow:0 0 0 rgba(255,45,168,0)}50%{box-shadow:0 0 80px rgba(255,45,168,.9)}}
@keyframes strike{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}
@keyframes beat{0%{opacity:0;transform:scale(1.7)}14%{opacity:1;transform:scale(1)}82%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(.9)}}
@keyframes ticker{0%{transform:translateX(0)}100%{transform:translateX(-50%)}}
@keyframes count{0%{opacity:0;transform:scale(.4)}30%{opacity:1;transform:scale(1.1)}100%{opacity:1;transform:scale(1)}}
@keyframes punchin{0%{transform:scale(1.10)}12%{transform:scale(1)}100%{transform:scale(1.045)}}
@keyframes glitch{0%{transform:translate(0,0) skewX(0)}10%{transform:translate(-26px,8px) skewX(-8deg)}20%{transform:translate(22px,-10px) skewX(6deg)}30%{transform:translate(-12px,4px)}40%{transform:translate(0,0)}100%{transform:translate(0,0)}}
@keyframes strobe{0%{opacity:1}8%{opacity:0}16%{opacity:1}24%{opacity:.15}32%{opacity:1}100%{opacity:1}}
@keyframes wobble{0%,100%{transform:rotate(-8deg) scale(1)}50%{transform:rotate(8deg) scale(1.08)}}
@keyframes tick{0%,100%{transform:scale(1)}50%{transform:scale(1.12)}}
@keyframes shake{0%,100%{transform:rotate(0)}20%{transform:rotate(-6deg)}40%{transform:rotate(5deg)}60%{transform:rotate(-3deg)}80%{transform:rotate(2deg)}}
"""

def anim(name, start, dur=0.55, ease="cubic-bezier(.2,.9,.3,1.2)", extra=""):
    return f"opacity:0;animation:{name} {dur}s {ease} {start}s both{extra};"

def stage(p, inner, dur, show_brand=True):
    """Full-frame scene: look background + decoration, content area, brand element, seasonal layer.
    No fade here: scenes are joined with varied ffmpeg xfade transitions."""
    import render as _render, season as _season, looks as _looks
    L = p.get("look", "glow")
    variant = _looks.SEASON_VARIANT.get(L, "lights")
    deco = _season.overlay(W, H, _render.SEASON, dur, variant) if _render.SEASON and _render.SEASON != "none" else ""
    if L == "glow":
        orbs = (f'<div style="position:absolute;left:-300px;top:-200px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,{p["acc"]} 0%,rgba(0,0,0,0) 68%);opacity:.35;animation:drift1 {dur}s linear 0s both"></div>'
                f'<div style="position:absolute;right:-320px;bottom:-260px;width:980px;height:980px;border-radius:50%;background:radial-gradient(circle,#FF2DA8 0%,rgba(0,0,0,0) 68%);opacity:.35;animation:drift2 {dur}s linear 0s both"></div>')
        brand = (f'<div style="position:absolute;left:0;right:0;bottom:170px;display:flex;justify-content:center;align-items:center;gap:18px">'
                 f'<img src="{LOGO}" style="width:64px;height:64px;border-radius:15px"><span style="font-size:40px;font-weight:700;letter-spacing:14px;color:{p["fg"]}">EVENTUN</span></div>')
        top, bottom, font = 230, 300, FONT
    else:
        orbs = f'<div style="position:absolute;inset:0;animation:zoom {dur}s linear 0s both">{p["deco"]()}</div>'
        brand = _looks.reel_brand(p) if show_brand else ""
        top = {"poster": 390, "magazine": 460, "split": 300}.get(L, 260)
        bottom = {"paper": 380, "pop": 300}.get(L, 260)
        font = p["hfont"] if L != "poster" else FONT
    return (f'<div style="width:{W}px;height:{H}px;position:relative;overflow:hidden;color:{p["fg"]};font-family:{font};{p["bg"]}">'
            f'{p["deco"]() if L == "glow" else ""}{orbs}<div data-content style="position:absolute;left:90px;right:90px;top:{top}px;bottom:{bottom}px;display:flex;flex-direction:column;justify-content:center;gap:44px">{inner}</div>{brand}{deco}</div>')

def big(text, p, fs, start, align="left"):
    L = p.get("look", "glow")
    if L != "glow":
        up = "text-transform:uppercase;" if p.get("upper") else ""
        if L == "poster": fs = int(fs * 1.22)
        lh = ".94" if L == "poster" else "1.3" if L == "pop" else "1.08"
        return f'<div style="font-family:{p["hfont"]};font-size:{fs}px;font-weight:{p["hw"]};line-height:{lh};letter-spacing:{"-0.01em" if L == "poster" else "-0.03em"};text-align:{align};{up}{anim("pop", start)}">{hl(text, p)}</div>'
    return f'<div style="font-size:{fs}px;font-weight:800;line-height:1.04;letter-spacing:-0.035em;text-align:{align};{anim("pop", start)}">{hl(text, p)}</div>'

def fs_for(t, a=132, b=112, c=96, d=84):
    n = len(plain(t)); return a if n <= 18 else b if n <= 32 else c if n <= 48 else d

# ---------------- scenes ----------------
def sc_hook(s, p):
    """lines: list of 1-3 lines, each popping in."""
    out = ""
    auto = min(fs_for(l) for l in s["lines"])
    for i, l in enumerate(s["lines"]):
        out += big(l, p, s.get("size", auto), 0.15 + i * 0.55, s.get("align", "left")).replace("<div style=\"", "<div data-fit style=\"white-space:nowrap;", 1)
    if s.get("label"):
        out = f'<div style="align-self:flex-start;padding:16px 36px;border-radius:999px;background:{p["btn"]};color:{p["btnfg"]};font-size:46px;font-weight:900;{anim("slam", 0.05, 0.4)}">{E(s["label"])}</div>' + out
    return out

def sc_chat(s, p):
    bub = ""
    for i, (name, text, side) in enumerate(s["bubbles"]):
        t0 = 0.35 + i * 0.75
        if side == "r":
            bub += f'<div style="align-self:flex-end;max-width:84%;padding:30px 38px;border-radius:42px 42px 12px 42px;background:{GRAD};color:#fff;font-size:44px;font-weight:600;line-height:1.25;{anim("slideR", t0)}">{E(text)}</div>'
        else:
            bg = "rgba(255,255,255,.14)" if p["dark"] else "#FFFFFF"
            bub += (f'<div style="align-self:flex-start;max-width:84%;display:flex;flex-direction:column;gap:8px;{anim("slideL", t0)}"><div style="font-size:30px;font-weight:700;opacity:.7;padding-left:14px">{E(name)}</div>'
                    f'<div style="padding:30px 38px;border-radius:42px 42px 42px 12px;background:{bg};font-size:44px;line-height:1.25">{E(text)}</div></div>')
    head = (f'<div style="display:flex;align-items:center;gap:22px;{anim("fade", 0, .3)}"><div style="width:80px;height:80px;border-radius:50%;background:{GRAD}"></div>'
            f'<div><div style="font-size:42px;font-weight:800">{E(s["group"])}</div><div style="font-size:30px;opacity:.65">Gruppenchat</div></div></div>')
    return head + f'<div style="display:flex;flex-direction:column;gap:30px">{bub}</div>'

def phone(inner, start=0.1):
    return (f'<div style="align-self:center;width:640px;height:1060px;border-radius:84px;background:#050711;border:14px solid #1E293B;box-shadow:0 40px 120px rgba(139,61,255,.55);overflow:hidden;position:relative;{anim("rise", start, .8, "cubic-bezier(.2,.9,.3,1)")}">'
            f'<div style="position:absolute;top:22px;left:50%;margin-left:-80px;width:160px;height:20px;border-radius:10px;background:#1E293B;z-index:2"></div>{inner}</div>')

def sc_app(s, p):
    """Mock of an EVENTUN room. room, items [[who, what, amount]], balance [text, amount], badge. Optional screen: path under assets/screens."""
    if s.get("screen"):
        src = "file://" + os.path.join(ROOT, s["screen"])
        inner = f'<img src="{src}" style="width:100%;height:100%;object-fit:cover;object-position:top;animation:zoom 4s linear .6s both">'
    else:
        # Look of the real EVENTUN web app: #050711, glass cards (white/5, border white/10), cyan accents, cyan->indigo buttons
        glass = "background:rgba(255,255,255,.05);border:1.5px solid rgba(255,255,255,.10)"
        tabs = "".join(f'<div style="flex:1;padding:14px 0;border-radius:16px;text-align:center;font-size:22px;font-weight:700;{"background:linear-gradient(90deg,#06B6D4,#4F46E5);color:#fff;box-shadow:0 6px 20px rgba(6,182,212,.3)" if i == 0 else "color:#94A3B8"}">{t}</div>'
                       for i, t in enumerate(("Ausgaben", "Ausgleich", "Chat", "Umfragen")))
        cats = ["Unterkunft", "Transport", "Essen", "Freizeit"]
        rows = "".join(f'<div style="display:flex;align-items:center;gap:18px;padding:20px 22px;border-radius:24px;{glass};{anim("slideR", 0.9 + i * 0.35, .45)}">'
                       f'<div style="flex:none;width:58px;height:58px;border-radius:16px;background:rgba(6,182,212,.12);border:1.5px solid rgba(34,211,238,.25);display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800;color:#67E8F9">#{i+1}</div>'
                       f'<div style="flex:1"><div style="font-size:30px;font-weight:700;color:#fff">{E(t)}</div><div style="font-size:22px;color:#94A3B8">{E(w)} hat bezahlt · {E(it[3]) if len(it) > 3 else cats[i % 4]}</div></div>'
                       f'<div style="font-size:30px;font-weight:800;color:#67E8F9">{E(a)}</div></div>' for i, it in enumerate(s["items"]) for (w, t, a) in [it[:3]])
        bt, ba = s["balance"]
        bal = (f'<div style="margin-top:6px;padding:26px;border-radius:26px;background:rgba(6,182,212,.10);border:1.5px solid rgba(34,211,238,.25);{anim("pop", 0.9 + len(s["items"]) * 0.35 + .2, .6)}">'
               f'<div style="font-size:20px;letter-spacing:3px;font-weight:800;color:#67E8F9">AUSGLEICH · AUTOMATISCH</div>'
               f'<div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px"><span style="font-size:32px;font-weight:700;color:#E2E8F0">{E(bt)}</span><span style="font-size:40px;font-weight:900;color:#fff">{E(ba)}</span></div>'
               f'<div style="margin-top:16px;padding:16px 0;border-radius:16px;text-align:center;font-size:24px;font-weight:800;color:#fff;background:linear-gradient(90deg,#06B6D4,#4F46E5)">Ausgleichen</div></div>')
        inner = (f'<div style="height:100%;padding:80px 28px 40px;display:flex;flex-direction:column;gap:16px;background:#050711;color:#fff">'
                 f'<div style="display:flex;justify-content:space-between;align-items:center"><div style="display:flex;align-items:center;gap:16px"><img src="{LOGO}" style="width:62px;height:62px;border-radius:16px">'
                 f'<div><div style="font-size:20px;letter-spacing:3px;color:#94A3B8">RAUM · BEISPIEL</div><div style="font-size:38px;font-weight:800">{E(s["room"])}</div></div></div>'
                 f'<div style="padding:10px 18px;border-radius:14px;{glass};font-size:22px;color:#CBD5E1">Mehr</div></div>'
                 f'<div style="display:flex;gap:6px;padding:6px;border-radius:20px;{glass}">{tabs}</div>{rows}{bal}'
                 f'<div style="margin-top:auto;padding:18px 0;border-radius:20px;text-align:center;font-size:26px;font-weight:800;color:#fff;background:linear-gradient(90deg,#06B6D4,#4F46E5);{anim("fade", 0.6, .4)}">+ Ausgabe hinzufügen</div></div>')
    cap = f'<div style="text-align:center;font-size:{fs_for(s.get("text",""), 84, 76, 68, 60)}px;font-weight:800;letter-spacing:-0.03em;line-height:1.08;{anim("pop", 0.3)}">{hl(s.get("text",""), p)}</div>' if s.get("text") else ""
    return cap + phone(inner)

def sc_features(s, p):
    chips = "".join(f'<div style="display:flex;align-items:center;gap:30px;padding:34px 40px;border-radius:40px;background:{"rgba(255,255,255,.09)" if p["dark"] else "#FFFFFF"};border:2px solid {p["line"]};{anim("slideL", 0.5 + i * 0.45)}">'
                    f'<div style="flex:none;width:84px;height:84px;border-radius:50%;background:{p["btn"]};display:flex;align-items:center;justify-content:center">{CHECK.format(s=48, c=p["btnfg"])}</div>'
                    f'<div style="font-size:50px;font-weight:700;line-height:1.15">{E(f)}</div></div>' for i, f in enumerate(s["items"]))
    return (big(s["title"], p, fs_for(s["title"], 110, 96, 84, 76), 0.1) if s.get("title") else "") + f'<div style="display:flex;flex-direction:column;gap:28px">{chips}</div>'

def sc_bigword(s, p):
    n = len(s["word"]); fs = 340 if n <= 5 else 270 if n <= 7 else 200
    fs = min(fs, int(860 / (0.74 * max(n, 1))))  # always fit the width, also in wide serif looks
    return (f'<div style="font-size:{fs}px;font-weight:900;letter-spacing:-0.05em;line-height:.9;text-align:center;white-space:nowrap;{p["ac"]};{anim("slam", 0.1, .55, "cubic-bezier(.2,.8,.3,1)")}">{E(s["word"])}</div>'
            + (big(s["sub"], p, fs_for(s["sub"], 96, 84, 72, 64), 0.8, "center") if s.get("sub") else ""))

def sc_breaking(s, p):
    tick = (E(s["ticker"]) + " &nbsp;•&nbsp; ") * 6
    return (f'<div style="display:flex;font-weight:900;font-size:56px;letter-spacing:5px;{anim("slideL", 0.05, .35)}"><span style="background:#E11D48;color:#fff;padding:20px 34px">EILMELDUNG</span></div>'
            + big(s["headline"], p, fs_for(s["headline"], 120, 104, 92, 80), 0.5)
            + f'<div style="overflow:hidden;background:rgba(0,0,0,.4);border-left:12px solid #E11D48;padding:26px 0;{anim("fade", 1.0, .3)}"><div style="white-space:nowrap;font-size:40px;font-weight:600;color:#fff;animation:ticker 8s linear 0s both">{tick}{tick}</div></div>')

def sc_quiz(s, p):
    L = "ABCD"; n = len(s["options"])
    ops = ""
    for i, o in enumerate(s["options"]):
        win = i == n - 1
        style = (f"background:{GRAD};color:#fff;animation:pop .5s cubic-bezier(.2,.9,.3,1.2) {0.6 + i*0.4}s both, flash 1s ease-in-out {0.6 + n*0.4 + .3}s 2;" if win
                 else f'background:{"rgba(255,255,255,.09)" if p["dark"] else "#FFFFFF"};{anim("pop", 0.6 + i * 0.4, .5)}')
        ops += (f'<div style="display:flex;align-items:center;gap:28px;padding:32px 36px;border-radius:36px;border:2px solid {p["line"]};{style}">'
                f'<div style="flex:none;width:76px;height:76px;border-radius:50%;background:{"#fff" if win else p["btn"]};color:{"#7A2BFF" if win else p["btnfg"]};display:flex;align-items:center;justify-content:center;font-size:38px;font-weight:900">{L[i]}</div>'
                f'<div style="font-size:46px;font-weight:700;line-height:1.15">{E(o)}</div></div>')
    return big(s["question"], p, fs_for(s["question"], 110, 96, 84, 76), 0.1) + f'<div style="display:flex;flex-direction:column;gap:24px">{ops}</div>'

def sc_excuses(s, p):
    ex = ""
    for i, t in enumerate(s["excuses"]):
        t0 = 0.3 + i * 0.7
        ex += (f'<div style="position:relative;align-self:flex-start;padding:30px 40px;border-radius:36px;background:{"rgba(255,255,255,.1)" if p["dark"] else "#FFFFFF"};font-size:54px;font-weight:700;{anim("slideL", t0, .4)}">„{E(t)}“'
               f'<div style="position:absolute;left:24px;right:24px;top:54%;height:6px;border-radius:3px;background:#FF2DA8;opacity:.85;box-shadow:0 0 0 2px rgba(0,0,0,.15);transform-origin:left;animation:strike .3s ease-out {t0 + .45}s both"></div></div>')
    return (f'<div style="font-size:40px;font-weight:800;letter-spacing:8px;opacity:.7;{anim("fade", 0, .3)}">{E(s.get("title","TOP-AUSREDEN"))}</div>'
            f'<div style="display:flex;flex-direction:column;gap:30px">{ex}</div>' + (big(s["text"], p, fs_for(s["text"], 104, 92, 80, 72), 0.4 + len(s["excuses"]) * 0.7) if s.get("text") else ""))

def sc_steps(s, p):
    cols = ["linear-gradient(135deg,#22D3FF,#5B8CFF)", "linear-gradient(135deg,#8B3DFF,#C04BFF)", "linear-gradient(135deg,#FF2DA8,#FF6B8A)"]
    st = "".join(f'<div style="display:flex;align-items:center;gap:40px;{anim("slideL", 0.4 + i * 0.6)}"><div style="flex:none;width:170px;height:170px;border-radius:46px;background:{cols[i]};display:flex;align-items:center;justify-content:center;font-size:110px;font-weight:900;color:#fff">{i+1}</div>'
                 f'<div style="font-size:60px;font-weight:800;line-height:1.1">{E(t)}</div></div>' for i, t in enumerate(s["steps"]))
    return (big(s["title"], p, fs_for(s["title"], 110, 96, 84, 76), 0.05) if s.get("title") else "") + f'<div style="display:flex;flex-direction:column;gap:40px">{st}</div>'

CTA_SUBS = ["Kostenlos · ohne E-Mail · ohne Werbung", "Gratis · nur ein Benutzername nötig", "Ohne Werbung · ohne Tracking", "Gehostet in Deutschland · kostenlos",
            "Freunde per Link oder QR-Code einladen", "16 Währungen · Kurse der EZB", "Mit Gruppenchat und Umfragen", "PDF-Bericht und CSV-Export inklusive"]
def _cta_sub():
    import looks as _l
    return CTA_SUBS[(_l.ISSUE.get("day", 1) * 3) % len(CTA_SUBS)]

def sc_cta(s, p):
    return (f'<img src="{LOGO}" style="align-self:center;width:300px;height:300px;border-radius:72px;box-shadow:0 30px 90px rgba(139,61,255,.6);{anim("slam", 0.05, .6, "cubic-bezier(.2,.8,.3,1)")}">'
            + big(s.get("text", "Kosten teilen. <i>Nicht Freundschaften.</i>"), p, 104, 0.6, "center")
            + f'<div style="align-self:center;font-size:44px;font-weight:600;opacity:.85;text-align:center;{anim("fade", 1.0, .4)}">{E(s.get("sub") or _cta_sub())}</div>'
            + f'<div style="align-self:center;display:inline-flex;align-items:center;gap:22px;height:130px;padding:0 64px;border-radius:999px;background:{p["btn"]};color:{p["btnfg"]};font-size:56px;font-weight:800;animation:pop .5s cubic-bezier(.2,.9,.3,1.2) 1.3s both, pulse 1s ease-in-out 1.9s 3">eventun.de{ARROW}</div>'
            + f'<div style="align-self:center;font-size:36px;font-weight:700;letter-spacing:6px;opacity:.7;{anim("fade", 1.6, .4)}">LINK IN DER BIO</div>')

def sc_cover(s, p):
    """Static thumbnail banner shown 2 s at the start = the reel's cover on the profile grid (cover frame 1.0 s).
    lines: 2-3 very short lines (<i>..</i> = marker highlight), emoji: one big emoji, tag: top pill, bar: bottom teaser."""
    import render as _render
    tag = s.get("tag") or "EVENTUN"  # brand pill; no "edition" labels
    mark = 'display:inline-block;background:#FFE14D;color:#14102A;padding:0 22px 6px;border-radius:18px;transform:rotate(-2deg);box-shadow:0 14px 0 rgba(0,0,0,.28)'
    def line(t, i):
        h = E(t).replace("&lt;i&gt;", f'<span style="{mark}">').replace("&lt;/i&gt;", "</span>")
        n = max(len(plain(x)) for x in s["lines"])
        fs = s.get("size", 168 if n <= 9 else 146 if n <= 12 else 124 if n <= 15 else 106)
        return (f'<div style="font-size:{fs}px;font-weight:900;line-height:1.02;letter-spacing:-0.045em;text-shadow:0 10px 0 rgba(0,0,0,.22);'
                f'{anim("slam", 0.08 + i * 0.16, .42, "cubic-bezier(.2,.8,.3,1)")}">{h}</div>')
    burst = (f'<div style="position:absolute;right:-260px;top:-180px;width:860px;height:820px;border-radius:50%;'
             f'background:repeating-conic-gradient(rgba(255,255,255,.16) 0 9deg,rgba(255,255,255,0) 9deg 18deg);'
             f'-webkit-mask:radial-gradient(circle,#000 30%,transparent 70%);mask:radial-gradient(circle,#000 30%,transparent 70%);{anim("fade", 0, .5)}"></div>')
    emoji = (f'<div style="position:absolute;right:-20px;top:70px;font-size:240px;line-height:1;transform:rotate(12deg);filter:drop-shadow(0 24px 30px rgba(0,0,0,.45));'
             f'font-family:\'Noto Color Emoji\';animation:slam .45s cubic-bezier(.2,.8,.3,1) .5s both, shake .6s ease-in-out 1.0s 1">{E(s.get("emoji", "😳"))}</div>')
    pill = (f'<div style="align-self:flex-start;display:flex;align-items:center;gap:16px;padding:14px 30px 14px 14px;border-radius:999px;background:rgba(0,0,0,.35);border:2px solid rgba(255,255,255,.25);'
            f'font-size:38px;font-weight:900;letter-spacing:{8 if tag == "EVENTUN" else 3}px;color:#fff;{anim("slideL", 0, .35)}"><img src="{LOGO}" style="width:58px;height:58px;border-radius:14px">{E(tag)}</div>')
    bar = (f'<div style="align-self:flex-start;display:flex;align-items:center;gap:20px;padding:24px 40px;border-radius:24px;background:#E11D48;color:#fff;font-size:50px;font-weight:900;'
           f'transform:rotate(-1.5deg);box-shadow:0 18px 50px rgba(225,29,72,.55);animation:pop .45s cubic-bezier(.2,.9,.3,1.2) .7s both, pulse .9s ease-in-out 1.2s 2">'
           f'<span style="font-size:40px">▶</span>{E(s.get("bar", "Warte bis zum Ende 👀"))}</div>')
    head = "".join(line(t, i) for i, t in enumerate(s["lines"]))
    out = (f'<div style="position:relative;display:flex;flex-direction:column;gap:56px">{burst}{emoji}{pill}'
            f'<div style="position:relative;display:flex;flex-direction:column;gap:18px;margin-top:150px">{head}</div>{bar}</div>')
    # static: the banner is complete from the very first frame (shown only ~1 s, it is the profile-grid cover)
    out = re.sub(r'opacity:0;animation:[^;"]*;', '', out)
    return re.sub(r'animation:[^;"]*;?', '', out)

# ---------------- minimal-text scenes (emoji storytelling, kinetic words)
def sc_emoji(s, p):
    """giant emoji + optional 1–4 words. fields: emoji, text (optional), label (optional tiny sticker)"""
    import scenes as _sc
    size = 470
    lab = (f'<div style="position:absolute;right:40px;bottom:30px;padding:16px 30px;border-radius:18px;background:{p["btn"]};color:{p["btnfg"]};font-size:46px;font-weight:800;transform:rotate(-6deg);{anim("pop", .7)}">{E(s["label"])}</div>' if s.get("label") else "")
    hero = (f'<div style="position:relative;align-self:center;width:760px;height:640px;display:flex;align-items:center;justify-content:center">'
            f'<div style="position:absolute;inset:4%;border-radius:50%;background:radial-gradient(circle,{p["acc"]} 0%,rgba(0,0,0,0) 68%);opacity:.5;{anim("fade", 0, .5)}"></div>'
            f'<div style="position:relative;font-family:{_sc.EMO};font-size:{size}px;line-height:1;filter:drop-shadow(0 30px 40px rgba(0,0,0,.35));{anim("slam", .05, .55, "cubic-bezier(.2,.8,.3,1)")};transform:rotate(-6deg)">{E(s["emoji"])}</div>{lab}</div>')
    return hero + (big(s["text"], p, fs_for(s["text"], 132, 116, 100, 88), .9, "center") if s.get("text") else "")

def sc_equation(s, p):
    """emoji math: parts ["🍷","🥞","👯"], result "🤯", optional fix ["EVENTUN","😌"], optional text (≤ 4 words)"""
    import scenes as _sc
    row, t = _sc.eq_row(s["parts"], s["result"], p, 940, anim, 0.1)
    fix = ""
    if s.get("fix"):
        fix, t = _sc.eq_row(s["fix"][:-1], s["fix"][-1], p, 640, anim, t + .3)
    return (f'<div style="display:flex;flex-direction:column;gap:60px;align-items:center">{row}{fix}</div>'
            + (big(s["text"], p, fs_for(s["text"], 120, 104, 92, 80), t + .2, "center") if s.get("text") else ""))

def sc_beforeafter(s, p):
    """before ["😵‍💫","Zettelchaos"], after ["😌","Alles klar"]; labels optional"""
    la, lb = s.get("labels", ["VORHER", "MIT EVENTUN"])
    def card(lbl, em, word, good, t):
        bg = p["btn"] if good else ("rgba(255,255,255,.08)" if p["dark"] else "#FFFFFF")
        fg = p["btnfg"] if good else (p["fg"] if p["dark"] else "#16131F")
        rot = "1.5" if good else "-1.5"
        return (f'<div style="display:flex;align-items:center;gap:36px;padding:44px 50px;border-radius:40px;background:{bg};color:{fg};box-shadow:0 24px 60px rgba(0,0,0,.25);'
                f'{anim("slideL" if not good else "slideR", t, .45)}"><div style="font-family:\'Noto Color Emoji\';font-size:190px;line-height:1">{E(em)}</div>'
                f'<div style="display:flex;flex-direction:column;gap:12px"><div style="font-size:30px;font-weight:800;letter-spacing:6px;opacity:.75">{E(lbl)}</div>'
                f'<div style="font-size:72px;font-weight:800;line-height:1.02">{E(word)}</div></div></div>')
    return card(la, s["before"][0], s["before"][1], False, .1) + card(lb, s["after"][0], s["after"][1], True, 1.0)

def sc_beats(s, p):
    """kinetic typography: words appear one after another, big, one per beat (≤ 5 words, emoji allowed); the last one stays.
    fields: words ["Glühwein.","Crêpes.","Chaos. 🤯"], beat (s, default .75)"""
    bt = s.get("beat", .75); n = len(s["words"]); out = ""
    for i, w in enumerate(s["words"]):
        last = i == n - 1
        fs = min(300, int(2300 / max(4, len(plain(w)) + 1)))
        a = (f"animation:slam .45s cubic-bezier(.2,.8,.3,1) {i*bt:.2f}s both" if last else
             f"animation:beat {bt:.2f}s linear {i*bt:.2f}s both")
        out += (f'<div data-fit1 style="position:absolute;left:0;right:0;top:50%;margin-top:-{int(fs*.6)}px;text-align:center;white-space:nowrap;font-family:{p.get("hfont", FONT)};'
                f'font-size:{fs}px;font-weight:900;letter-spacing:-0.04em;line-height:1.1;{"text-transform:uppercase;" if p.get("upper") else ""}{a}">{hl(w, p) if last else E(w)}</div>')
    return f'<div style="position:relative;height:700px">{out}</div>'

def sc_loop(s, p):
    """OPEN LOOP: opens a question right after the cover that is only answered in the last scene(s).
    fields: text (question, <= 6 words, <i> highlight), emoji (default 👀), tag (pill, default "AUFLÖSUNG AM ENDE")"""
    tag = s.get("tag") or "AUFLÖSUNG AM ENDE"
    return (f'<div style="align-self:center;font-family:\'Noto Color Emoji\';font-size:420px;line-height:1;{anim("slam", .05, .45, "cubic-bezier(.2,.8,.3,1)")}">'
            f'<div style="animation:wobble 1.1s ease-in-out .5s infinite">{E(s.get("emoji", "👀"))}</div></div>'
            + big(s["text"], p, fs_for(s["text"], 170, 150, 130, 112), .35, "center")
            + f'<div style="align-self:center;display:flex;align-items:center;gap:18px;padding:26px 48px;border-radius:999px;background:#FFE14D;color:#14102A;font-family:{FONT};font-size:48px;font-weight:900;letter-spacing:4px;box-shadow:0 16px 40px rgba(0,0,0,.35);{anim("pop", .9, .45)}">'
              f'<span style="font-family:\'Noto Color Emoji\';animation:tick .8s ease-in-out 1.3s infinite">⏳</span>{E(tag)}</div>')

def sc_interrupt(s, p):
    """PATTERN INTERRUPT: ~1 s hard break (colour flip, strobe, glitch shake, giant word/emoji) that resets attention.
    fields: word (1-2 words, e.g. "STOPP."), emoji (optional)"""
    em = s.get("emoji", "")
    return (f'<div style="position:absolute;inset:-400px;background:#FFE14D;animation:strobe .5s linear 0s both"></div>'
            f'<div style="position:relative;display:flex;flex-direction:column;align-items:center;gap:20px;animation:glitch .5s linear 0s both">'
            + (f'<div style="font-family:\'Noto Color Emoji\';font-size:330px;line-height:1;margin-bottom:170px;{anim("slam", 0, .3, "cubic-bezier(.2,.8,.3,1)")}">{E(em)}</div>' if em else "")
            + f'<div data-fit1 style="font-family:{FONT};font-size:{min(300, int(2200 / max(4, len(plain(s["word"])) + 1)))}px;font-weight:900;letter-spacing:-0.05em;line-height:1;color:#14102A;white-space:nowrap;text-transform:uppercase;{anim("slam", .04, .3, "cubic-bezier(.2,.8,.3,1)")}">{E(s["word"])}</div></div>')

SCENES = dict(cover=sc_cover, hook=sc_hook, chat=sc_chat, app=sc_app, features=sc_features, bigword=sc_bigword, breaking=sc_breaking,
              quiz=sc_quiz, excuses=sc_excuses, steps=sc_steps, cta=sc_cta,
              emoji=sc_emoji, equation=sc_equation, beforeafter=sc_beforeafter, beats=sc_beats, loop=sc_loop, interrupt=sc_interrupt,
              hero=None, heroword=None, heromath=None, herosplit=None)
DEFAULT_DUR = dict(cover=2.0, hook=2.6, chat=3.6, app=4.4, features=3.4, bigword=2.4, breaking=3.4, quiz=4.0, excuses=3.6, steps=3.4, cta=3.6, emoji=3.2, equation=3.6, beforeafter=3.6, beats=3.2, loop=2.8, interrupt=1.0, hero=3.4, heroword=3.0, heromath=3.8, herosplit=3.8)

import season as _seasonmod
_SEASON_KF = _seasonmod.KEYFRAMES

# shrink lines marked data-fit until they fit their box (same size for the whole group)
FIT_JS = """<script>(function(){var els=[].slice.call(document.querySelectorAll('[data-fit]'));if(els.length){
var fs=Math.min.apply(null,els.map(function(e){return parseFloat(getComputedStyle(e).fontSize)}));
function over(){return els.some(function(e){return e.scrollWidth>e.parentNode.clientWidth+2})}
els.forEach(function(e){e.style.fontSize=fs+'px'});
while(over()&&fs>40){fs-=2;els.forEach(function(e){e.style.fontSize=fs+'px'})}}})();
[].slice.call(document.querySelectorAll('[data-fit1]')).forEach(function(e){var f=parseFloat(getComputedStyle(e).fontSize);
while(e.scrollWidth>e.parentNode.clientWidth+2&&f>40){f-=4;e.style.fontSize=f+'px';e.style.marginTop=(-f*.6)+'px'}});</script>"""

def scene_html(s, pal, look="glow"):
    import looks as _looks
    lk = s.get("look", look)
    if lk == "split": lk = "poster"  # split needs a fixed layout; not used in reels
    import hero as _hero
    if s["type"] in _hero.TEMPLATES:
        import render as _render, season as _season
        dur = s.get("dur", 3.6)
        e = dict(s, look=lk, palette=s.get("palette", pal))
        deco = _season.overlay(W, H, _render.SEASON, dur, _hero.SEASON_VARIANT.get(lk, "lights")) if _render.SEASON and _render.SEASON != "none" else ""
        body = _hero.build("reel", e, anim).replace("<div data-nofit ", "<div data-content data-nofit ", 1)
        body = body[:-6] + deco + "</div>"
        body = f'<div style="animation:punchin {dur}s cubic-bezier(.2,.8,.3,1) 0s both;transform-origin:50% 45%">{body}</div>'
        return (f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;background:#05022E}}*{{box-sizing:border-box;-webkit-font-smoothing:antialiased}}{KEYFRAMES}{_SEASON_KF}</style></head>'
                f'<body><div style="font-family:{FONT}">{body}</div>{_hero.FIT}</body></html>'), dur
    p = _looks.palette(lk, s.get("palette", pal))
    dur = s.get("dur", DEFAULT_DUR[s["type"]])
    body = stage(p, SCENES[s["type"]](s, p), dur, s["type"] not in ("cover", "interrupt"))
    if s["type"] not in ("cover", "interrupt"):  # retention editing: punch-in at the cut + slow push, never a static frame
        body = f'<div style="animation:punchin {dur}s cubic-bezier(.2,.8,.3,1) 0s both;transform-origin:50% 45%">{body}</div>'
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;background:#05022E}}*{{box-sizing:border-box;-webkit-font-smoothing:antialiased}}{KEYFRAMES}{_SEASON_KF}</style></head>'
            f'<body><div style="font-family:{FONT}">{body}</div>{FIT_JS}</body></html>'), dur

# ---------------- music ----------------
def music(path, seconds, style="chill"):
    import numpy as np
    sr = 44100; n = int(sr * seconds); t = np.arange(n) / sr
    bpm = {"chill": 96, "bounce": 112, "pulse": 124}.get(style, 104); beat = 60 / bpm
    out = np.zeros(n)
    prog = {"chill": [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)],
            "bounce": [(48, 52, 55), (55, 59, 62), (57, 60, 64), (53, 57, 60)],
            "pulse": [(50, 53, 57), (46, 50, 53), (53, 57, 60), (48, 52, 55)]}[style if style in ("chill", "bounce", "pulse") else "chill"]
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    bar = beat * 4
    for k in range(int(seconds / bar) + 1):
        ch = prog[k % 4]; s0 = int(k * bar * sr); s1 = min(n, int((k + 1) * bar * sr))
        if s0 >= n: break
        tt = t[s0:s1] - k * bar
        env = np.minimum(1, tt / .15) * np.exp(-tt * .35)
        pad = sum(np.sin(2 * np.pi * f(m) * tt) + .3 * np.sin(2 * np.pi * f(m + 12) * tt) for m in ch)
        out[s0:s1] += .06 * env * pad
        bass = np.sin(2 * np.pi * f(ch[0] - 12) * tt) * np.exp(-(tt % beat) * 4)
        out[s0:s1] += .12 * bass
    for b in range(int(seconds / beat) + 1):
        s0 = int(b * beat * sr)
        if s0 >= n: break
        L = min(int(.25 * sr), n - s0); tt = np.arange(L) / sr
        kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
        out[s0:s0 + L] += .35 * kick
        h0 = int((b + .5) * beat * sr)
        if h0 < n:
            Lh = min(int(.05 * sr), n - h0)
            out[h0:h0 + Lh] += .05 * np.random.default_rng(b).standard_normal(Lh) * np.exp(-np.arange(Lh) / sr * 80)
        if style != "chill" and b % 2 == 1:
            Ls = min(int(.12 * sr), n - s0)
            out[s0:s0 + Ls] += .12 * np.random.default_rng(1000 + b).standard_normal(Ls) * np.exp(-np.arange(Ls) / sr * 25)
    fade = int(sr * 1.2); out[-fade:] *= np.linspace(1, 0, fade); out[:int(sr * .3)] *= np.linspace(0, 1, int(sr * .3))
    out = out / (np.max(np.abs(out)) + 1e-9) * .8
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype("<i2").tobytes())

# ---------------- music choice ----------------
FESTIVE = ["jingle", "sleigh"]
REGULAR = ["house", "funk", "trap", "synthwave", "lofi", "dreampop", "afro", "edm"]
LEGACY = {"chill": "dreampop", "bounce": "house", "pulse": "edm"}

def pick_style(style, seed, season):
    """Explicit style wins; legacy names are mapped; otherwise a seeded pick (festive about every other day in December)."""
    import hashlib
    if style in LEGACY: style = LEGACY[style]
    import music as _music
    if style in _music.STYLES: return style
    h = int(hashlib.sha256(str(seed).encode()).hexdigest(), 16)
    if season == "nye": return ["nye", "edm"][h % 2]
    if season == "xmas" and h % 2 == 0: return FESTIVE[(h // 2) % 2]
    return REGULAR[(h // 4) % len(REGULAR)]

# ---------------- rendering ----------------
# reading-time rules (seconds)
READ_PER_WORD = 0.17   # per word of real reading text
READ_PAUSE = 1.4       # base time: look at the scene + finish reading
MAX_SCENE = 4.8        # never longer (no boring long scenes)
MIN_SCENE = 2.6        # never shorter (nothing flashes away unread)
MEASURE_JS = """() => { let last = 0;
  document.getAnimations().forEach(a => { const t = a.effect.getTiming(); const d = +t.duration || 0, dl = +t.delay || 0;
    if (t.iterations === Infinity || d >= 2500) return; last = Math.max(last, (dl + d) / 1000); });
  const root = document.querySelector('[data-content]') || document.body;
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let big = 0, small = 0, n; const seen = new Set();
  while ((n = w.nextNode())) {
    const k = new Set(n.textContent.replace(/EVENTUN|eventun[.]de|LINK IN DER BIO/gi, ' ').toLowerCase().split(/[\\s·]+/).filter(x => x.length > 1)).size;
    const key = n.textContent.trim(); if (!k || seen.has(key)) continue; seen.add(key); const fs = parseFloat(getComputedStyle(n.parentElement).fontSize);
    if (fs >= 34) big += k; else small += k; }
  return [last, big + small * 0.4]; }"""

def vary_scenes(spec):
    """Give every scene its own look + palette (unless the scene sets them or spec["look_mode"] == "single").
    Neighbouring scenes never share look or palette; seeded per reel so each day differs."""
    import random as _random, render as _render
    if spec.get("look_mode") == "single": return
    rnd = _random.Random("v|" + str(spec.get("_seed", "x")))
    looks = ["glow", "paper", "poster", "pop", "magazine"]
    pals = ["xmas", "pine", "frost", "midnight", "violet"] if _render.SEASON in ("xmas", "nye") else ["neon", "violet", "night", "sunset", "cream", "mint", "frost"]
    rnd.shuffle(looks); rnd.shuffle(pals)
    first = spec.get("look") or looks[0]
    order = [first] + [l for l in looks if l != first]
    prev_l = prev_p = None; li = pi = 0
    for i, sc in enumerate(spec["scenes"]):
        if "look" not in sc:
            l = order[li % len(order)]; li += 1
            if l == prev_l: l = order[li % len(order)]; li += 1
            sc["look"] = l
        if "palette" not in sc or spec.get("vary_palettes", True):
            if i == 0 and "palette" in sc: pass
            else:
                pp = pals[pi % len(pals)]; pi += 1
                if pp == prev_p: pp = pals[pi % len(pals)]; pi += 1
                sc["palette"] = pp
        prev_l, prev_p = sc["look"], sc["palette"]

def check_methods(spec):
    """Every reel MUST use Open Loop + Pattern Interrupt + Retention Editing (user rule since 2026-12-19)."""
    t = [sc["type"] for sc in spec["scenes"]]
    errs = []
    if t[0] != "cover": errs.append("first scene must be 'cover'")
    if "loop" not in t[1:3]: errs.append("OPEN LOOP missing: scene 2 or 3 must be type 'loop' (question answered at the end)")
    if "interrupt" not in t: errs.append("PATTERN INTERRUPT missing: add at least one 'interrupt' scene in the middle")
    elif t.index("interrupt") in (0, 1, len(t) - 1): errs.append("'interrupt' belongs in the middle of the reel")
    if not spec.get("payoff"): errs.append("'payoff' missing: name the scene index that closes the open loop")
    if errs: raise SystemExit("reel methods check failed:\n  - " + "\n  - ".join(errs))

def render_reel(spec, out, frames_dir=None):
    from playwright.sync_api import sync_playwright
    pal = spec.get("palette", "neon")
    tmp = tempfile.mkdtemp(dir=ROOT)
    parts = []; total = 0.0
    check_methods(spec)
    vary_scenes(spec)
    print("scenes:", " | ".join(f'{sc["type"]}:{sc.get("look")}/{sc.get("palette")}' for sc in spec["scenes"]))
    try:
        import emojifont as _ef
        with sync_playwright() as pw:
            b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            for si, s in enumerate(spec["scenes"]):
                html, dur = scene_html(s, pal, spec.get("look", "glow"))
                hp = os.path.join(tmp, f"s{si}.html"); open(hp, "w").write(_ef.inject(html))
                pg.goto("file://" + hp); pg.wait_for_timeout(250); _ef.wait(pg)
                if s["type"] not in ("cover", "interrupt"):
                    # reading time: scene lasts until the last element has appeared + time to read every word
                    last, words = pg.evaluate(MEASURE_JS)
                    need = last * 0.3 + READ_PAUSE + words * READ_PER_WORD  # reading starts while elements pop in
                    need = max(need, last + 1.3)  # the last element always gets time to be seen
                    newdur = round(min(max(need, MIN_SCENE), MAX_SCENE), 2)  # balanced window; plan "dur" ignored
                    print(f"  scene {si} {s['type']}: {words:.0f} words, last element at {last:.1f}s -> {newdur:.1f}s")
                    if abs(newdur - dur) > 0.04:
                        s["dur"] = newdur
                        html, dur = scene_html(s, pal, spec.get("look", "glow"))
                        open(hp, "w").write(_ef.inject(html)); pg.goto("file://" + hp); pg.wait_for_timeout(250); _ef.wait(pg)
                pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
                nfr = int(round(dur * FPS)); total += nfr / FPS
                if frames_dir:
                    os.makedirs(frames_dir, exist_ok=True)
                    for ft in (dur * .45, dur - .05):
                        pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={ft*1000})")
                        pg.screenshot(path=os.path.join(frames_dir, f"{si:02d}_{s['type']}_{ft:.1f}.jpg"), type="jpeg", quality=88)
                    continue
                part = os.path.join(tmp, f"p{si}.tmp.mp4")
                ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), part], stdin=subprocess.PIPE)
                for fi in range(nfr):
                    pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={fi * 1000 / FPS})")
                    ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
                ff.stdin.close()
                if ff.wait() != 0: raise SystemExit(f"ffmpeg failed on scene {si}")
                final = part.replace(".tmp.mp4", ".mp4"); os.rename(part, final); parts.append(final)
            b.close()
        if frames_dir: return
        # join scenes with varied transitions (xfade), seeded per reel
        import random as _random
        rnd = _random.Random(spec.get("_seed", "x"))
        pool = ["slideup", "wipeleft", "circleopen", "smoothleft", "zoomin", "slideleft", "radial", "diagtl", "rectcrop", "smoothup", "circlecrop", "wiperight", "slidedown", "diagbr"]
        rnd.shuffle(pool)
        trans = spec.get("transitions") or pool
        durs = [int(round(sc.get("dur", DEFAULT_DUR[sc["type"]]) * FPS)) / FPS for sc in spec["scenes"]]
        silent = os.path.join(tmp, "silent.mp4")
        if len(parts) == 1:
            shutil.copy(parts[0], silent); total = durs[0]; cuts = []
        else:
            fl, prev, length, cuts = [], "[0:v]", durs[0], []
            for k in range(1, len(parts)):
                hard = "interrupt" in (spec["scenes"][k]["type"], spec["scenes"][k-1]["type"])
                D = 0.08 if hard else 0.2 if k == 1 and spec["scenes"][0]["type"] == "cover" else 0.22
                off = length - D
                tr = "fadewhite" if hard else trans[(k-1) % len(trans)]
                fl.append(f"{prev}[{k}:v]xfade=transition={tr}:duration={D}:offset={off:.3f}[v{k}]")
                prev = f"[v{k}]"; cuts.append(off + D / 2); length = length + durs[k] - D
            total = length
            cmd = ["ffmpeg", "-y", "-loglevel", "error"]
            for x in parts: cmd += ["-i", x]
            c0 = durs[0] if spec["scenes"][0]["type"] == "cover" else 0
            fl.append(f"color=c=0xFFE14D:s={W}x14:r={FPS}:d={length:.3f}[bar]")
            fl.append(f"{prev}[bar]overlay=x='-w+w*min(1\\,max(0\\,(t-{c0:.2f})/({length:.3f}-{c0:.2f})))':y=0:enable='gte(t,{c0:.2f})'[vb]")
            prev = "[vb]"
            cmd += ["-filter_complex", ";".join(fl), "-map", prev, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), silent]
            subprocess.run(cmd, check=True)
        wav = os.path.join(tmp, "music.wav")
        import music as _music, render as _render
        style = pick_style(spec.get("music"), spec.get("_seed", "x"), _render.SEASON)
        print("music:", _music.make_track(wav, total, style, spec.get("_seed", "x"), cuts))
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        tmpout = out[:-4] + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmpout], check=True)
        os.replace(tmpout, out); print(out, f"{total:.1f}s")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--entry", type=int); ap.add_argument("--date"); ap.add_argument("--spec"); ap.add_argument("--out"); ap.add_argument("--frames")
    a = ap.parse_args()
    import render as _render
    if a.spec:
        spec = json.loads(a.spec)
    else:
        spec = json.load(open(os.path.join(ROOT, "content", "plan.json")))[a.entry]["reel"]
    _render.SEASON = spec.get("season", _seasonmod.season_for(a.date))
    import looks as _looks
    if a.date: _looks.ISSUE["day"] = int(a.date[8:10]) + 31 * int(a.date[5:7]); _looks.ISSUE["label"] = f"Nº {int(a.date[8:10]):02d} · " + ["JAN","FEB","MÄR","APR","MAI","JUN","JUL","AUG","SEP","OKT","NOV","DEZ"][int(a.date[5:7]) - 1]
    spec["_seed"] = f"{a.date}|{a.entry}"
    out = a.out or os.path.join(ROOT, "reels", f"{a.date}-reel.mp4")
    render_reel(spec, out, a.frames)
