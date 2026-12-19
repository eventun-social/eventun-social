#!/usr/bin/env python3
"""EVENTUN social image renderer (v2).

Render one plan entry (post + story) for a date:
  python3 tools/render.py --entry N --date YYYY-MM-DD
  -> posts/<date>-post.png (1080x1350) and stories/<date>-story.png (1080x1920)

Render a single spec (JSON) for testing:
  python3 tools/render.py --spec '{"kind":"post","template":"bigword",...}' --out file.png

See README.md for every template and its fields.
"""
import argparse, html, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = "file://" + os.path.join(ROOT, "assets", "logo.png")
FONT = "'Inter Display','Inter',sans-serif"
E = html.escape

ARROW = '<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
CHECK = '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"/></svg>'
CROSS = '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>'

def A(s, c=""): return f'<div style="position:absolute;{s}">{c}</div>'
def R(s, c=""): return f'<div style="position:relative;{s}">{c}</div>'
def orb(l, t, c, o, s): return A(f"left:{l}px;top:{t}px;width:{s}px;height:{s}px;border-radius:50%;background:radial-gradient(circle,{c} 0%,rgba(0,0,0,0) 68%);opacity:{o}")
SEASON = None  # set from --date (see tools/season.py); "none" disables

def page(w, h, inner, variant="lights"):
    import season as _season
    deco = _season.overlay(w, h, SEASON, None, variant) if SEASON and SEASON != "none" else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0}}*{{box-sizing:border-box;-webkit-font-smoothing:antialiased}}</style></head>'
            f'<body><div style="width:{w}px;height:{h}px;position:relative;overflow:hidden;font-family:{FONT}">{inner}{deco}</div>{AUTOFIT_JS}</body></html>')

# shrink any big text block whose words overflow its box or the page edge (long German words, uppercase looks)
AUTOFIT_JS = """<script>(function(){var W=document.body.firstElementChild.getBoundingClientRect().width;
[].slice.call(document.querySelectorAll('div')).forEach(function(el){var cs=getComputedStyle(el),fs=parseFloat(cs.fontSize);
if(el.closest('[data-nofit]')||fs<56||cs.display.indexOf('inline')===0||!el.textContent.trim()||el.querySelector('div'))return;
function bad(){var r=el.getBoundingClientRect(),pr=el.parentElement.getBoundingClientRect();return el.scrollWidth>el.clientWidth+2||r.right>W-36||r.right>pr.right+2||r.left<pr.left-2}
var n=0;while(bad()&&fs>30&&n<80){fs-=2;el.style.fontSize=fs+'px';n++}});})();</script>"""

def gtext(a, b, c=None):
    stops = f"{a},{b}" if not c else f"{a},{b} 55%,{c}"
    return f"background:linear-gradient(90deg,{stops});-webkit-background-clip:text;background-clip:text;color:transparent"

# ---------------- palettes ----------------
P = {
 "neon":   dict(bg="background:#05022E", fg="#FFFFFF", sub="rgba(255,255,255,.78)", ac=gtext("#22D3FF", "#B26BFF", "#FF2DA8"), acc="#22D3FF", card="rgba(255,255,255,.07)", line="rgba(255,255,255,.22)", btn="linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8)", btnfg="#fff", dark=True,
              deco=lambda: orb(-280, -240, "#22D3FF", .45, 900) + orb(420, 820, "#FF2DA8", .5, 960)),
 "night":  dict(bg="background:#06141B", fg="#FFFFFF", sub="rgba(255,255,255,.75)", ac="color:#C6FF3D", acc="#C6FF3D", card="rgba(255,255,255,.06)", line="rgba(198,255,61,.35)", btn="#C6FF3D", btnfg="#06141B", dark=True,
              deco=lambda: A("inset:0;background-image:radial-gradient(rgba(198,255,61,.5) 2.5px,transparent 3px);background-size:54px 54px;opacity:.28") + orb(560, -300, "#2EF2C0", .4, 860) + orb(-320, 900, "#C6FF3D", .2, 860)),
 "sunset": dict(bg="background:linear-gradient(170deg,#FFB347 0%,#FF6B4A 45%,#E0256B 100%)", fg="#FFFFFF", sub="rgba(255,255,255,.9)", ac="color:#2A0A3D", acc="#2A0A3D", card="rgba(255,255,255,.18)", line="rgba(255,255,255,.45)", btn="#2A0A3D", btnfg="#fff", dark=True,
              deco=lambda: A("top:-200px;right:-180px;width:640px;height:640px;border-radius:50%;background:radial-gradient(circle,#FFE680 0%,#FFC94D 40%,rgba(255,201,77,0) 70%);opacity:.95")),
 "cream":  dict(bg="background:#FFF4E2", fg="#14123A", sub="rgba(20,18,58,.72)", ac="color:#5B3DF5", acc="#5B3DF5", card="#FFFFFF", line="rgba(20,18,58,.14)", btn="#14123A", btnfg="#fff", dark=False,
              deco=lambda: A("right:-120px;top:-120px;width:400px;height:400px;border-radius:50%;background:#5B3DF5") + A("right:230px;top:100px;width:140px;height:140px;border-radius:0 0 0 140px;background:#FF5E7E") + A("right:80px;top:320px;width:110px;height:110px;border-radius:26px;background:#FFC23D;transform:rotate(14deg)")),
 "violet": dict(bg="background:linear-gradient(160deg,#2A0A6B 0%,#5B1FC9 60%,#8B3DFF 100%)", fg="#FFFFFF", sub="rgba(255,255,255,.8)", ac="color:#FFD166", acc="#FFD166", card="rgba(255,255,255,.1)", line="rgba(255,255,255,.28)", btn="#FFD166", btnfg="#2A0A6B", dark=True,
              deco=lambda: orb(-300, 700, "#FF5CD0", .45, 900) + orb(500, -300, "#22D3FF", .3, 860)),
 "mint":   dict(bg="background:#DFFBF0", fg="#062E3F", sub="rgba(6,46,63,.72)", ac="color:#1E5BFF", acc="#1E5BFF", card="#FFFFFF", line="rgba(6,46,63,.14)", btn="#1E5BFF", btnfg="#fff", dark=False,
              deco=lambda: A("top:-170px;right:-150px;width:560px;height:560px;border-radius:50%;background:#7FE9D0;opacity:.75") + A("bottom:-220px;left:-170px;width:620px;height:620px;border-radius:50%;background:#B9D4FF;opacity:.7")),
 # --- Christmas / winter palettes ---
 "xmas":   dict(bg="background:linear-gradient(165deg,#4A0710 0%,#8E0F1C 55%,#C1121F 100%)", fg="#FFFFFF", sub="rgba(255,255,255,.86)", ac=gtext("#FFE9A8", "#FFD166", "#F4B400"), acc="#FFD166", card="rgba(255,255,255,.10)", line="rgba(255,209,102,.45)", btn="linear-gradient(90deg,#FFE9A8,#FFD166,#F4B400)", btnfg="#4A0710", dark=True,
              deco=lambda: orb(-300, 700, "#FFD166", .22, 900) + orb(520, -260, "#FF6B6B", .35, 860)),
 "pine":   dict(bg="background:linear-gradient(165deg,#04221A 0%,#0B3D2E 55%,#14532D 100%)", fg="#FFFFFF", sub="rgba(255,255,255,.82)", ac=gtext("#FFE9A8", "#FFD166", "#F4B400"), acc="#FFD166", card="rgba(255,255,255,.08)", line="rgba(255,209,102,.4)", btn="linear-gradient(90deg,#FFE9A8,#FFD166,#F4B400)", btnfg="#04221A", dark=True,
              deco=lambda: orb(-280, 820, "#3DDC84", .25, 900) + orb(520, -280, "#FFD166", .22, 860)),
 "frost":  dict(bg="background:linear-gradient(170deg,#4F7FE6 0%,#2F5BD3 55%,#1B3A9E 100%)", fg="#FFFFFF", sub="rgba(255,255,255,.88)", ac="color:#FFE9A8", acc="#FFE9A8", card="rgba(255,255,255,.18)", line="rgba(255,255,255,.45)", btn="#C1121F", btnfg="#fff", dark=True,
              deco=lambda: orb(-260, -240, "#FFFFFF", .35, 900) + orb(480, 900, "#B9D4FF", .4, 900)),
 "midnight": dict(bg="background:linear-gradient(180deg,#0A1033 0%,#16205A 100%)", fg="#FFFFFF", sub="rgba(255,255,255,.8)", ac=gtext("#FFE9A8", "#FFD166", "#F4B400"), acc="#FFD166", card="rgba(255,255,255,.08)", line="rgba(255,209,102,.38)", btn="linear-gradient(90deg,#FFE9A8,#FFD166,#F4B400)", btnfg="#0A1033", dark=True,
              deco=lambda: orb(-300, -200, "#5B8DEF", .35, 900) + orb(500, 900, "#FFD166", .18, 900)),
}

def hl(text, p):
    """'Normal <i>highlight</i>' -> html with palette accent."""
    t = E(text).replace("&lt;i&gt;", f'<span style="{p["ac"]}">').replace("&lt;/i&gt;", "</span>")
    return t

def plain(text): return text.replace("<i>", "").replace("</i>", "")

def sig(p, size=60):
    """Brand signature: logo + wordmark (look-specific in non-glow looks)."""
    L = p.get("look", "glow")
    if L != "glow":
        import looks
        if L == "paper": return f'<div style="align-self:flex-end">{looks.stamp(p, 190)}</div>'
        if L == "pop": return f'<div style="align-self:flex-start">{looks.sticker(p, size)}</div>'
        if L == "magazine": return f'<div style="align-self:flex-end">{looks.barcode()}</div>'
        if L == "poster": return (f'<div style="width:100%;display:flex;justify-content:space-between;border-top:3px solid rgba(255,255,255,.85);padding-top:20px;font-family:{looks.COND};font-weight:700;font-size:34px;letter-spacing:3px;text-transform:uppercase">'
                                  '<span>Tune your events</span><span>balance your life</span></div>')
        if L == "split": return f'<div style="display:flex;align-items:center;gap:18px;font-family:{looks.POP};font-weight:700;font-size:36px;letter-spacing:6px;color:#16131F"><img src="{LOGO}" style="width:62px;height:62px;border-radius:15px">EVENTUN</div>'
    return (f'<div style="display:flex;align-items:center;gap:18px">'
            f'<img src="{LOGO}" style="width:{size}px;height:{size}px;border-radius:{int(size*.24)}px;box-shadow:0 6px 20px rgba(0,0,0,.25)">'
            f'<span style="font-size:{int(size*.62)}px;font-weight:700;letter-spacing:{int(size*.22)}px;color:{p["fg"]}">EVENTUN</span></div>')

def kicker(t, p):
    L = p.get("look", "glow")
    if L == "pop": return f'<div style="align-self:flex-start;padding:12px 26px;background:#111;color:#fff;border-radius:12px;box-shadow:6px 6px 0 {p["fam"]["primary"]};font-size:30px;font-weight:800;letter-spacing:4px;transform:rotate(-2deg)">{E(t.upper())}</div>'
    if L == "poster": return f'<div style="align-self:flex-start;font-size:40px;font-weight:700;letter-spacing:4px;color:{p["acc"]};font-family:\'TeX Gyre Heros Cn\'">{E(t.upper())}</div>'
    if L == "paper": return f'<div style="align-self:flex-start;padding:10px 22px;background:#fff;border:2px dashed rgba(31,26,46,.4);font-family:\'DejaVu Sans Mono\';font-size:28px;font-weight:700;letter-spacing:3px;color:#1F1A2E;transform:rotate(-1.5deg)">{E(t.upper())}</div>'
    if L == "magazine": return f'<div style="align-self:flex-start;font-size:30px;font-weight:800;letter-spacing:8px;color:{p["acc"]}">— {E(t.upper())}</div>'
    if L == "split": return f'<div style="align-self:flex-start;padding:12px 28px;border-radius:999px;background:#fff;color:#16131F;font-size:28px;font-weight:800;letter-spacing:5px">{E(t.upper())}</div>'
    return f'<div style="align-self:flex-start;padding:14px 28px;border-radius:999px;border:2px solid {p["line"]};font-size:28px;font-weight:700;letter-spacing:5px;color:{p["fg"]}">{E(t.upper())}</div>'

def fs_for(text, big=128, mid=112, small=96):
    n = len(plain(text)); return big if n <= 26 else mid if n <= 42 else small

# ---------------- FEED POSTS 1080x1350 ----------------
def post_shell(p, inner, frame=True):
    L = p.get("look", "glow")
    fr = A(f'top:40px;left:40px;right:40px;bottom:40px;border:2px solid {p["line"]};border-radius:44px') if frame and L == "glow" else ""
    top = ""
    if L != "glow":
        import looks
        if L == "poster": top = looks.poster_meta(p)
        elif L == "magazine": top = looks.masthead(p, 1080, 120)
        if top: inner = inner.replace("<div></div>", "", 1)
    font = f"font-family:{p.get('hfont', FONT)};" if L in ("pop", "split") else ""
    pad = "190px 90px 70px" if L in ("poster", "magazine") else "150px 110px 96px"
    return (f'<div style="width:1080px;height:1350px;position:relative;overflow:hidden;color:{p["fg"]};{font}{p["bg"]}">'
            + p["deco"]() + fr
            + R(f"width:1080px;height:1350px;padding:{pad};display:flex;flex-direction:column;justify-content:space-between", top + inner)
            + "</div>")

def head(text, p, fs, align="left"):
    if p.get("look", "glow") != "glow":
        import looks
        return looks.headline(text, p, fs, align, hl)
    return f'<div style="font-size:{fs}px;font-weight:700;line-height:1.04;letter-spacing:-0.03em;text-align:{align}">{hl(text, p)}</div>'

def t_text(e, p):
    body = (f'<div style="display:flex;flex-direction:column;gap:40px">{kicker(e["kicker"], p) if e.get("kicker") else ""}'
            f'<div style="width:120px;height:10px;border-radius:6px;background:{p["acc"]}"></div>{head(e["text"], p, fs_for(e["text"]))}'
            + (f'<div style="font-size:44px;line-height:1.3;color:{p["sub"]}">{E(e["sub"])}</div>' if e.get("sub") else "") + "</div>")
    return post_shell(p, '<div></div>' + body + sig(p))

def t_bigword(e, p):
    w = E(e["word"]); fs = 300 if len(e["word"]) <= 5 else 230 if len(e["word"]) <= 7 else 180
    body = (f'<div style="display:flex;flex-direction:column;gap:36px">{kicker(e["kicker"], p) if e.get("kicker") else ""}'
            f'<div style="font-size:{fs}px;font-weight:800;line-height:.9;letter-spacing:-0.05em;{p["ac"]}">{w}</div>'
            f'<div style="font-size:60px;font-weight:700;line-height:1.12;letter-spacing:-0.02em">{hl(e["sub"], p)}</div></div>')
    return post_shell(p, '<div></div>' + body + sig(p))

def t_pov(e, p):
    body = (f'<div style="display:flex;flex-direction:column;gap:44px"><div style="align-self:flex-start;padding:18px 40px;border-radius:999px;background:{p["btn"]};color:{p["btnfg"]};font-size:52px;font-weight:800">POV:</div>'
            f'{head(e["text"], p, fs_for(e["text"], 104, 92, 82))}</div>')
    return post_shell(p, '<div></div>' + body + sig(p))

def bubble(name, text, side, p):
    if side == "r":
        return (f'<div style="align-self:flex-end;max-width:86%;padding:26px 34px;border-radius:38px 38px 10px 38px;background:linear-gradient(120deg,#22D3FF,#8B3DFF,#FF2DA8);color:#fff;font-size:38px;line-height:1.25;font-weight:600">{E(text)}</div>')
    bg = "rgba(255,255,255,.12)" if p["dark"] else "#F1EEF9"
    return (f'<div style="align-self:flex-start;max-width:76%;display:flex;flex-direction:column;gap:8px"><div style="font-size:26px;font-weight:700;color:{p["sub"]};padding-left:12px">{E(name)}</div>'
            f'<div style="padding:26px 34px;border-radius:38px 38px 38px 10px;background:{bg};font-size:38px;line-height:1.25;font-weight:500">{E(text)}</div></div>')

def t_chat(e, p):
    card = (f'<div style="border-radius:48px;background:{p["card"]};border:2px solid {p["line"]};padding:40px 40px 44px;display:flex;flex-direction:column;gap:24px">'
            f'<div style="display:flex;align-items:center;gap:20px;padding-bottom:22px;border-bottom:2px solid {p["line"]}"><div style="width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,#22D3FF,#FF2DA8)"></div>'
            f'<div style="display:flex;flex-direction:column;gap:4px"><div style="font-size:34px;font-weight:700">{E(e["group"])}</div><div style="font-size:26px;color:{p["sub"]}">Gruppenchat</div></div></div>'
            + "".join(bubble(n, t, s, p) for n, t, s in e["bubbles"]) + "</div>")
    body = f'<div style="display:flex;flex-direction:column;gap:56px">{card}{head(e["text"], p, fs_for(e["text"], 88, 80, 72))}</div>'
    return post_shell(p, body + sig(p))

def t_versus(e, p):
    def card(title, items, good):
        ic = (CHECK if good else CROSS).format(s=40, c=("#7CFFB0" if p["dark"] else "#0A9F6A") if good else ("#FF6B8A" if p["dark"] else "#D9264F"))
        bg = p["card"] if not good else ("linear-gradient(120deg,rgba(34,211,255,.22),rgba(255,45,168,.22))" if p["dark"] else "#FFFFFF")
        rows = "".join(f'<div style="display:flex;align-items:center;gap:22px;font-size:38px;font-weight:{600 if good else 500};{"" if good else "opacity:.75"}">{ic}<span>{E(i)}</span></div>' for i in items)
        return (f'<div style="border-radius:40px;background:{bg};border:2px solid {p["line"]};padding:40px 44px;display:flex;flex-direction:column;gap:22px">'
                f'<div style="font-size:28px;font-weight:800;letter-spacing:5px;{p["ac"] if good else "color:" + p["sub"]}">{E(title)}</div>{rows}</div>')
    body = (f'<div style="display:flex;flex-direction:column;gap:30px">{head(e["text"], p, fs_for(e["text"], 84, 76, 68))}'
            f'{card("OHNE", e["bad"], False)}{card("MIT EVENTUN", e["good"], True)}</div>')
    return post_shell(p, body + sig(p))

def notif(title, body, p, when="now"):
    bg = "rgba(255,255,255,.14)" if p["dark"] else "rgba(255,255,255,.92)"
    return (f'<div style="display:flex;gap:26px;align-items:flex-start;padding:30px 34px;border-radius:40px;background:{bg};border:2px solid {p["line"]};box-shadow:0 20px 50px rgba(0,0,0,.18)">'
            f'<img src="{LOGO}" style="width:84px;height:84px;border-radius:20px;flex:none">'
            f'<div style="flex:1;display:flex;flex-direction:column;gap:6px"><div style="display:flex;justify-content:space-between;font-size:26px;font-weight:700;letter-spacing:3px;color:{p["sub"]}"><span>EVENTUN</span><span style="letter-spacing:0">{E(when)}</span></div>'
            f'<div style="font-size:36px;font-weight:700">{E(title)}</div><div style="font-size:32px;line-height:1.3;color:{p["sub"]}">{E(body)}</div></div></div>')

def t_notify(e, p):
    ns = "".join(notif(t, b, p, w) for t, b, w in e["notes"])
    body = (f'<div style="display:flex;flex-direction:column;gap:30px">{kicker(e["kicker"], p) if e.get("kicker") else ""}'
            f'{head(e["text"], p, fs_for(e["text"], 104, 92, 80))}<div style="height:20px"></div>{ns}</div>')
    return post_shell(p, '<div></div>' + body + sig(p))

def t_checklist(e, p):
    rows = "".join(f'<div style="display:flex;align-items:center;gap:28px;padding:30px 36px;border-radius:34px;background:{p["card"]};border:2px solid {p["line"]}">'
                   f'<div style="flex:none;width:64px;height:64px;border-radius:50%;background:{p["btn"]};display:flex;align-items:center;justify-content:center">{CHECK.format(s=38, c=p["btnfg"])}</div>'
                   f'<div style="font-size:42px;font-weight:600;line-height:1.2">{E(i)}</div></div>' for i in e["items"])
    body = (f'<div style="display:flex;flex-direction:column;gap:30px">{kicker(e["kicker"], p) if e.get("kicker") else ""}'
            f'{head(e["text"], p, fs_for(e["text"], 100, 88, 78))}<div style="height:16px"></div>{rows}</div>')
    return post_shell(p, '<div></div>' + body + sig(p))

POSTS = dict(text=t_text, bigword=t_bigword, pov=t_pov, chat=t_chat, versus=t_versus, notify=t_notify, checklist=t_checklist)


# ---------------- FUNNY POST TEMPLATES ----------------
def t_wanted(e, p):
    """Wild-west WANTED poster. fields: name, crime, seen, reward, charge (optional, default FOR NOT PAYING BACK)"""
    paper = "#F6E7C8"; ink = "#3A2414"
    face = ('<svg width="300" height="300" viewBox="0 0 100 100"><circle cx="50" cy="50" r="48" fill="#E9D3A8" stroke="%s" stroke-width="3"/>'
            '<circle cx="50" cy="40" r="17" fill="%s"/><path d="M18 88c6-18 20-26 32-26s26 8 32 26" fill="%s"/>'
            '<text x="50" y="47" text-anchor="middle" font-family="Inter Display" font-weight="800" font-size="22" fill="%s">?</text></svg>') % (ink, ink, ink, paper)
    poster = (f'<div style="width:780px;margin:0 auto;padding:56px 60px;background:{paper};color:{ink};border-radius:18px;box-shadow:0 30px 80px rgba(0,0,0,.35);transform:rotate(-2deg);display:flex;flex-direction:column;align-items:center;gap:22px;border:6px double {ink}">'
              f'<div style="font-size:150px;font-weight:900;letter-spacing:6px;line-height:.9">GESUCHT</div>'
              f'<div style="font-size:30px;font-weight:700;letter-spacing:6px">{E(e.get("charge", "WEGEN OFFENER SCHULDEN"))}</div>{face}'
              f'<div style="font-size:46px;font-weight:800;text-align:center;line-height:1.1">{E(e["name"])}</div>'
              f'<div style="font-size:30px;text-align:center;line-height:1.3;opacity:.85">{E(e["crime"])}<br>Zuletzt gesehen: {E(e["seen"])}</div>'
              f'<div style="margin-top:6px;padding:14px 30px;border:3px solid {ink};border-radius:12px;font-size:30px;font-weight:800;letter-spacing:2px;text-align:center">BELOHNUNG: {E(e["reward"])}</div></div>')
    return post_shell(p, '<div></div>' + poster + sig(p))

def t_breaking(e, p):
    """News style. fields: headline (with <i>), ticker"""
    bar = '<div style="align-self:flex-start;display:flex;align-items:center;gap:0;font-weight:900;font-size:40px;letter-spacing:4px"><span style="background:#E11D48;color:#fff;padding:16px 28px">EILMELDUNG</span></div>'
    tick = f'<div style="display:flex;align-items:center;gap:22px;padding:22px 30px;background:rgba(0,0,0,.35);border-left:10px solid #E11D48;font-size:32px;font-weight:600;color:#fff">LIVE<span style="opacity:.85;font-weight:500">{E(e["ticker"])}</span></div>'
    body = f'<div style="display:flex;flex-direction:column;gap:44px">{bar}{head(e["headline"], p, fs_for(e["headline"], 104, 92, 82))}{tick}</div>'
    return post_shell(p, '<div></div>' + body + sig(p))

def t_receipt(e, p):
    """Receipt. fields: title, items [[label, value]], total, text"""
    rows = "".join(f'<div style="display:flex;gap:12px;font-size:34px"><span>{E(a)}</span><span style="flex:1;border-bottom:3px dotted #bbb;transform:translateY(-10px)"></span><span style="font-weight:700">{E(b)}</span></div>' for a, b in e["items"])
    zig = "radial-gradient(circle at 18px 0, transparent 14px, #fff 15px)"
    rc = (f'<div style="width:720px;margin:0 auto;transform:rotate(2deg);filter:drop-shadow(0 30px 50px rgba(0,0,0,.3))">'
          f'<div style="background:#fff;color:#1a1a1a;padding:52px 56px 40px;font-family:\'DejaVu Sans Mono\',monospace;display:flex;flex-direction:column;gap:20px">'
          f'<div style="text-align:center;font-size:40px;font-weight:700;letter-spacing:6px">{E(e["title"])}</div><div style="text-align:center;font-size:24px;opacity:.6">********************************</div>'
          f'{rows}<div style="border-top:4px dashed #1a1a1a;margin-top:10px"></div>'
          f'<div style="display:flex;justify-content:space-between;font-size:42px;font-weight:800"><span>SUMME</span><span>{E(e["total"])}</span></div>'
          f'<div style="text-align:center;font-size:24px;opacity:.6">DANKE · EVENTUN</div></div>'
          f'<div style="height:30px;background:{zig};background-size:36px 30px"></div></div>')
    body = f'<div style="display:flex;flex-direction:column;gap:54px">{rc}{head(e["text"], p, fs_for(e["text"], 84, 76, 68), "center")}</div>'
    return post_shell(p, body + sig(p))

def t_meme(e, p):
    """Meme format. fields: setup [lines], punch (with <i>)"""
    su = "".join(f'<div style="font-size:52px;font-weight:600;color:{p["sub"]};line-height:1.25">{E(l)}</div>' for l in e["setup"])
    body = (f'<div style="display:flex;flex-direction:column;gap:30px">{su}<div style="height:24px"></div>'
            f'{head(e["punch"], p, fs_for(e["punch"], 120, 104, 90))}</div>')
    return post_shell(p, '<div></div>' + body + sig(p))

POSTS.update(wanted=t_wanted, breaking=t_breaking, receipt=t_receipt, meme=t_meme)

# ---------------- STORIES 1080x1920 ----------------
def pill(p=None, bg="linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8)", fg="#fff", label="eventun.de"):
    return f'<div style="flex:none;display:inline-flex;align-items:center;gap:20px;height:112px;padding:0 52px;border-radius:999px;background:{bg};color:{fg};font-size:44px;font-weight:700;white-space:nowrap">{E(label)}{ARROW}</div>'

NEON = P["neon"]

def lines_html(lines, hlstyle):
    out = []
    for l in lines:
        if l.startswith("*") and l.endswith("*"): out.append(f'<span style="{hlstyle}">{E(l[1:-1])}</span>')
        else: out.append(E(l))
    return "<br>".join(out)

def fit(lines, width, maxfs):
    longest = max(len(l.strip("*")) for l in lines)
    return int(min(maxfs, width / (0.56 * longest)))

def shead(lines, width, maxfs, align="center", color="#fff", hls=NEON["ac"]):
    return f'<div style="flex:none;width:100%;font-size:{fit(lines, width, maxfs)}px;font-weight:700;line-height:1.04;letter-spacing:-0.03em;text-align:{align};color:{color}">{lines_html(lines, hls)}</div>'

def sframe(bg, inner):
    return (f'<div style="width:1080px;height:1920px;padding:220px 96px 250px;position:relative;overflow:hidden;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:space-between;{bg}">{inner}</div>')

def col(*x, gap=52, align="center"):
    return R(f"flex:none;width:100%;display:flex;flex-direction:column;align-items:{align};gap:{gap}px", "".join(x))

SIG = R("flex:none", sig(NEON, 64))

def s_ring(e):
    ring = ('<svg width="660" height="660" viewBox="0 0 700 700" style="display:block"><defs><linearGradient id="r" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22D3FF"/><stop offset=".5" stop-color="#8B3DFF"/><stop offset="1" stop-color="#FF2DA8"/></linearGradient><filter id="b" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="20"/></filter></defs>'
            '<circle cx="350" cy="350" r="290" fill="none" stroke="url(#r)" stroke-width="36" filter="url(#b)"/><circle cx="350" cy="350" r="290" fill="none" stroke="url(#r)" stroke-width="14"/><circle cx="350" cy="350" r="222" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="2"/></svg>')
    rw = R("flex:none;width:660px;height:660px", ring + A("inset:0;display:flex;align-items:center;justify-content:center;font-size:130px;font-weight:800;letter-spacing:-4px", E(e.get("badge", "50/50"))))
    return sframe("background:#05022E", orb(-300, 1000, "#FF2DA8", .45, 1000) + orb(400, -200, "#22D3FF", .4, 900) + rw + col(shead(e["lines"], 888, 112), pill()) + SIG)

def s_phone(e):
    def row(av, c, name, amt, ac): return f'<div style="display:flex;align-items:center;gap:20px;padding:20px 24px;border-radius:26px;background:rgba(255,255,255,.07)"><div style="flex:none;width:60px;height:60px;border-radius:50%;background:{c};display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:700">{av}</div><div style="flex:1;font-size:30px">{name}</div><div style="font-size:30px;font-weight:700;color:{ac}">{amt}</div></div>'
    phone = R("flex:none;width:520px;height:740px;border-radius:68px;background:#0B0740;border:10px solid #2A2580;box-shadow:0 0 80px rgba(139,61,255,.55);padding:56px 32px;display:flex;flex-direction:column;gap:18px;transform:rotate(-5deg)",
              '<div style="width:130px;height:14px;border-radius:7px;background:#2A2580;align-self:center;margin-bottom:22px"></div><div style="font-size:26px;letter-spacing:5px;opacity:.6;margin-bottom:6px">WOCHENENDTRIP · BEISPIEL</div>'
              + row("A", "linear-gradient(135deg,#22D3FF,#1E5BFF)", "Einkauf", "42 €", "#7FE9FF") + row("M", "linear-gradient(135deg,#B26BFF,#8B3DFF)", "Tanken", "60 €", "#D5B8FF")
              + row("S", "linear-gradient(135deg,#FF2DA8,#FF7AC4)", "Abendessen", "85 €", "#FF9BD3") + row("J", "linear-gradient(135deg,#22D3FF,#8B3DFF)", "Tickets", "120 €", "#7FE9FF"))
    return sframe("background:linear-gradient(180deg,#05022E 0%,#1A0A6B 100%)", orb(-260, 100, "#22D3FF", .45, 900) + orb(500, 700, "#FF2DA8", .45, 900) + phone + col(shead(e["lines"], 888, 108), pill()) + SIG)

def s_ticket(e):
    bar = "".join(f'<div style="width:{w}px;height:84px;background:#fff;opacity:.85"></div>' for w in [6, 12, 4, 10, 6, 14, 4, 8])
    t = R("flex:none;width:888px;height:1150px",
          R("width:888px;height:1150px;border-radius:56px;background:linear-gradient(165deg,#1E5BFF 0%,#7A2BFF 55%,#FF2DA8 100%);box-shadow:0 40px 100px rgba(255,45,168,.35);overflow:hidden;display:flex;flex-direction:column",
            R("flex:none;height:820px;padding:76px 72px;display:flex;flex-direction:column;justify-content:space-between",
              f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:30px;font-weight:700;letter-spacing:6px;opacity:.9"><span>EINLASS FÜR ALLE</span><img src="{LOGO}" style="width:70px;height:70px;border-radius:17px"></div>'
              + shead(e["lines"], 744, 128, "left", "#fff", "color:#05022E"))
            + R("flex:none;height:0;border-top:5px dashed rgba(255,255,255,.55);margin:0 72px")
            + R("flex:1;padding:0 72px;display:flex;justify-content:space-between;align-items:center", pill(bg="#fff", fg="#2A0A6B") + f'<div style="display:flex;gap:8px;align-items:center">{bar}</div>'))
          + A("left:-40px;top:780px;width:80px;height:80px;border-radius:50%;background:#05022E") + A("right:-40px;top:780px;width:80px;height:80px;border-radius:50%;background:#05022E"))
    return sframe("background:#05022E", orb(-300, -200, "#22D3FF", .4, 900) + orb(400, 1300, "#FF2DA8", .4, 900) + t + SIG)

def s_arch(e):
    conf = "".join(A(f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c};transform:rotate({r}deg);border-radius:6px") for x, y, w, h, c, r in [(90, 110, 56, 20, "#fff", 25), (540, 190, 20, 56, "#fff", -30), (180, 330, 20, 54, "#FFD6F0", 40), (470, 420, 56, 20, "#fff", -20), (110, 510, 50, 18, "#E0FAFF", 30), (560, 560, 18, 50, "#FFD6F0", -40), (320, 150, 16, 46, "#fff", 10)])
    arch = R("flex:none;width:660px;height:700px;border-radius:330px 330px 44px 44px;background:linear-gradient(180deg,#22D3FF 0%,#8B3DFF 55%,#FF2DA8 100%);overflow:hidden;box-shadow:0 0 90px rgba(139,61,255,.55);border:3px solid rgba(255,255,255,.5)",
             A("left:100px;top:90px;width:460px;height:460px;border-radius:50%;background:radial-gradient(circle,#fff 0%,rgba(255,255,255,0) 65%);opacity:.45") + conf)
    return sframe("background:#05022E", orb(-300, 1100, "#FF2DA8", .4, 900) + orb(400, -200, "#22D3FF", .35, 900) + arch + col(shead(e["lines"], 888, 108), pill(), gap=48) + SIG)

def s_glass(e):
    star = '<svg width="34" height="34" viewBox="0 0 24 24"><path d="M12 2l2.4 7.6L22 12l-7.6 2.4L12 22l-2.4-7.6L2 12l7.6-2.4z" fill="#fff"/></svg>'
    card = R("flex:1;width:100%;border-radius:64px;background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.22);padding:72px;display:flex;flex-direction:column;justify-content:space-between",
             f'<div style="display:flex;align-items:center;justify-content:space-between">{sig(NEON, 64)}{star}</div>'
             + col('<div style="width:120px;height:10px;border-radius:6px;background:linear-gradient(90deg,#22D3FF,#FF2DA8)"></div>', shead(e["lines"], 744, 140, "left"), '<div>' + pill() + '</div>', gap=56, align="flex-start"))
    return sframe("background:#05022E;padding-bottom:300px", orb(-260, 120, "#22D3FF", .55, 900) + orb(560, 1180, "#FF2DA8", .55, 960) + orb(250, 800, "#8B3DFF", .35, 700) + card)

def s_choice(e):
    """This-or-that: two option cards, second one is EVENTUN."""
    a, b = e["options"]
    ca = R("width:100%;padding:44px 52px;border-radius:44px;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.22);display:flex;align-items:center;gap:30px",
           f'<div style="width:72px;height:72px;border-radius:50%;border:3px solid rgba(255,255,255,.45);flex:none;display:flex;align-items:center;justify-content:center">{CROSS.format(s=34, c="#FF8AA8")}</div><div style="font-size:52px;font-weight:600;opacity:.8">{E(a)}</div>')
    cb = R("width:100%;padding:44px 52px;border-radius:44px;background:linear-gradient(120deg,#22D3FF,#8B3DFF,#FF2DA8);display:flex;align-items:center;gap:30px;box-shadow:0 30px 80px rgba(139,61,255,.5)",
           f'<div style="width:72px;height:72px;border-radius:50%;background:#fff;flex:none;display:flex;align-items:center;justify-content:center">{CHECK.format(s=38, c="#7A2BFF")}</div><div style="font-size:52px;font-weight:800">{E(b)}</div>')
    top = col(R("align-self:center;padding:16px 36px;border-radius:999px;border:2px solid rgba(255,255,255,.35);font-size:30px;font-weight:700;letter-spacing:6px", "DAS ODER DAS?"), shead(e["lines"], 888, 120), gap=56)
    return sframe("background:#0A0630", orb(-280, 300, "#8B3DFF", .5, 900) + orb(500, 1000, "#22D3FF", .35, 900) + top + col(ca, R("font-size:36px;font-weight:700;opacity:.6", "oder"), cb, gap=28) + col(pill(bg="#fff", fg="#2A0A6B"), SIG, gap=56))

def s_notify(e):
    ns = "".join(notif(t, b, NEON, w) for t, b, w in e["notes"])
    return sframe("background:linear-gradient(180deg,#05022E 0%,#140A55 100%)", orb(-300, -100, "#22D3FF", .45, 900) + orb(420, 1100, "#FF2DA8", .45, 900)
                  + col(R("font-size:150px;font-weight:300;letter-spacing:-4px;opacity:.9", E(e.get("clock", "18:00"))), R("font-size:34px;opacity:.6;margin-top:-30px", "Freitag, nach dem Trip"), gap=0)
                  + R("flex:none;width:100%;display:flex;flex-direction:column;gap:24px", ns)
                  + col(shead(e["lines"], 888, 108), pill(), gap=48) + SIG)

STORIES = dict(ring=s_ring, phone=s_phone, ticket=s_ticket, arch=s_arch, glass=s_glass, choice=s_choice, notify=s_notify)


def s_excuses(e):
    """Crossed-out excuses. fields: excuses [3], lines"""
    ex = "".join(f'<div style="position:relative;padding:34px 44px;border-radius:36px;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.2);font-size:46px;font-weight:600;transform:rotate({r}deg)"><span style="position:relative;display:inline-block"><span style="opacity:.75">“{E(t)}”</span>'
                 f'<span style="position:absolute;left:-10px;right:-10px;top:52%;height:8px;border-radius:4px;background:#FF2DA8;transform:rotate(-3deg)"></span></span></div>' for t, r in zip(e["excuses"], [-2, 1.5, -1]))
    top = col(R("align-self:center;padding:16px 36px;border-radius:999px;border:2px solid rgba(255,255,255,.35);font-size:30px;font-weight:700;letter-spacing:6px", "TOP-AUSREDEN"), R("width:100%;display:flex;flex-direction:column;gap:44px", ex), gap=48)
    return sframe("background:#0A0630", orb(-280, 200, "#FF2DA8", .45, 900) + orb(500, 1100, "#22D3FF", .4, 900) + top + col(shead(e["lines"], 888, 112), pill(), gap=48) + SIG)

STORIES.update(excuses=s_excuses)

# ---------------- render ----------------
def build(spec):
    import scenes, hero
    if spec["template"] in hero.TEMPLATES:
        k = spec["kind"]; h = 1350 if k == "post" else 1920
        return page(1080, h, hero.build(k, spec) + hero.FIT, hero.SEASON_VARIANT.get(spec.get("look", "glow"), "lights")), 1080, h
    if spec["template"] in scenes.SCENES:
        k = spec["kind"]; h = 1350 if k == "post" else 1920
        import looks
        return page(1080, h, scenes.build_scene(k, spec), looks.SEASON_VARIANT.get(spec.get("look", "glow"), "lights")), 1080, h
    import looks
    look = spec.get("look", "glow")
    if look == "split" and spec["template"] in POSTS:
        print("note: split look needs a scene template; using pop for", spec["template"]); look = "pop"
    if spec["kind"] == "post":
        p = looks.palette(look, spec.get("palette", "neon"))
        return page(1080, 1350, POSTS[spec["template"]](spec, p), looks.SEASON_VARIANT[p["look"]]), 1080, 1350
    return page(1080, 1920, STORIES[spec["template"]](spec)), 1080, 1920

def render_many(jobs):
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for spec, out in jobs:
            h, w, ht = build(spec)
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, dir=ROOT) as f:
                import emojifont
                f.write(emojifont.inject(h)); path = f.name
            pg = b.new_page(viewport={"width": w, "height": ht}, device_scale_factor=1)
            pg.goto("file://" + path); pg.wait_for_timeout(300); emojifont.wait(pg)
            pg.screenshot(path=out, clip={"x": 0, "y": 0, "width": w, "height": ht}, type="png")
            pg.close(); os.unlink(path); print(out)
        b.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--entry", type=int); ap.add_argument("--date")
    ap.add_argument("--spec"); ap.add_argument("--out")
    a = ap.parse_args()
    import season as _season
    SEASON = _season.season_for(a.date)
    import looks as _looks
    if a.date: _looks.ISSUE["day"] = int(a.date[8:10]) + 31 * int(a.date[5:7]); _looks.ISSUE["label"] = f"Nº {int(a.date[8:10]):02d} · " + ["JAN","FEB","MÄR","APR","MAI","JUN","JUL","AUG","SEP","OKT","NOV","DEZ"][int(a.date[5:7]) - 1]
    if a.spec:
        sp = json.loads(a.spec); SEASON = sp.get("season", SEASON)
        render_many([(sp, a.out)])
    else:
        plan = json.load(open(os.path.join(ROOT, "content", "plan.json")))
        e = plan[a.entry]
        ps = dict(e["post"], kind="post"); ss = dict(e["story"], kind="story")
        jobs = [(ps, os.path.join(ROOT, "posts", f"{a.date}-post.png")), (ss, os.path.join(ROOT, "stories", f"{a.date}-story.png"))]
        if e.get("story2"):
            jobs.append((dict(e["story2"], kind="story"), os.path.join(ROOT, "stories", f"{a.date}-story2.png")))
        render_many(jobs)
