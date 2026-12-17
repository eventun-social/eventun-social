"""Art directions ("looks") for EVENTUN posts, stories and reels.

A look changes the whole visual language of a piece, not just its colours:
background treatment, typography, highlight style, where the brand sits, how the CTA looks and which
seasonal decoration is used. Every scene template works in every look.

  glow      dark neon gradients + soft light orbs, Inter (the original style)
  paper     warm paper with grain, washi tape and doodles, Lora serif, marker highlights, rubber-stamp logo
  poster    Swiss poster: flat bold colour, grid lines, huge condensed uppercase type, meta bar, black CTA bar
  pop       comic / neo-brutalism: halftone dots, black outlines, hard offset shadows, sticker logo
  magazine  magazine cover: big serif masthead EVENTUN, dateline, cover lines, barcode, cinematic light
  split     two-tone colour block split, bold geometric Poppins, vertical brand line on the edge

Use: "look": "<name>" on a post / story / story2 spec, and on a reel (whole reel) or a single reel scene.
The palette ("palette") still picks the colour family (xmas, pine, frost, midnight, neon, violet, ...).
"""
import html, os

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = "file://" + os.path.join(ROOT, "assets", "logo.png")

LOOKS = ["glow", "paper", "poster", "pop", "magazine", "split"]

INTER = "'Inter Display','Inter',sans-serif"
LORA = "'Lora',Georgia,serif"
COND = "'TeX Gyre Heros Cn','Inter Display',sans-serif"
POP = "'Poppins','Inter Display',sans-serif"
SCRIPT = "'TeX Gyre Chorus',cursive"
MONO = "'DejaVu Sans Mono',monospace"

# colour families per palette name: primary (strong), deep (darker), accent (contrast), light (paper / light half)
FAM = {
    "xmas":     dict(primary="#C1121F", deep="#4A0710", accent="#FFD166", light="#FFF3E0", pop="#FFD84D"),
    "pine":     dict(primary="#166534", deep="#04221A", accent="#FFD166", light="#F3F7EC", pop="#C6FF3D"),
    "frost":    dict(primary="#2F5BD3", deep="#0B1E5B", accent="#FFE9A8", light="#EAF2FF", pop="#9EE6FF"),
    "midnight": dict(primary="#1E2A78", deep="#0A1033", accent="#FFD166", light="#F4F1E8", pop="#FFD166"),
    "neon":     dict(primary="#6D28D9", deep="#05022E", accent="#22D3FF", light="#F4F0FF", pop="#FF7AD9"),
    "violet":   dict(primary="#5B1FC9", deep="#2A0A6B", accent="#FFD166", light="#F6F0FF", pop="#FFD166"),
    "night":    dict(primary="#0E3B43", deep="#06141B", accent="#C6FF3D", light="#EFFBEA", pop="#C6FF3D"),
    "sunset":   dict(primary="#E8513A", deep="#2A0A3D", accent="#FFE680", light="#FFF1E6", pop="#FFB347"),
    "cream":    dict(primary="#5B3DF5", deep="#14123A", accent="#FF5E7E", light="#FFF4E2", pop="#FFC23D"),
    "mint":     dict(primary="#1E5BFF", deep="#062E3F", accent="#7FE9D0", light="#E9FBF4", pop="#7FE9D0"),
}

def A(s, c=""): return f'<div style="position:absolute;{s}">{c}</div>'

def _rgba(hexc, a):
    h = hexc.lstrip("#"); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{a})"

GRAIN = ("url('data:image/svg+xml;utf8,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22300%22 height=%22300%22>"
         "<filter id=%22n%22><feTurbulence type=%22fractalNoise%22 baseFrequency=%22.85%22 numOctaves=%223%22 stitchTiles=%22stitch%22/>"
         "<feColorMatrix values=%220 0 0 0 0.35  0 0 0 0 0.27  0 0 0 0 0.18  0 0 0 .55 0%22/></filter>"
         "<rect width=%22300%22 height=%22300%22 filter=%22url(%23n)%22/></svg>')")

ISSUE = {"label": "Nº 01", "day": 1}  # set by render/reel from the date

# rotating true facts / taglines so fixed elements never read the same every day
FACTS = ["KOSTENLOS", "OHNE WERBUNG", "OHNE E-MAIL", "OHNE TRACKING", "GEHOSTET IN DEUTSCHLAND", "16 WÄHRUNGEN", "PDF-BERICHT", "CSV-EXPORT",
         "EINLADEN PER LINK", "QR-CODE-EINLADUNG", "GRUPPENCHAT", "UMFRAGEN", "FIXKOSTEN", "2FA-SCHUTZ"]
TAGLINES = ["GRUPPEN · GELD · FRIEDEN", "TEILEN · AUSGLEICHEN · FEIERN", "FREUNDE · KOSTEN · KLARHEIT", "AUSGABEN · SALDO · RUHE",
            "TRIPS · WG · FEIERN", "RECHNEN? MACHT DIE APP"]
def rot(pool, k=1, off=0):
    d = ISSUE.get("day", 1) + off
    return [pool[(d * 3 + i * 5) % len(pool)] for i in range(k)] if k > 1 else pool[(d * 3) % len(pool)]

# ---------------------------------------------------------------- palettes per look
def palette(look, palname, base=None):
    """Return a palette dict (same keys as render.P) for the given look + colour family."""
    import render
    base = base or render.P.get(palname, render.P["neon"])
    if look in (None, "", "glow"):
        return dict(base, look="glow", hfont=INTER, hw=700, upper=False, name=palname)
    c = FAM.get(palname, FAM["neon"])
    if look == "paper":
        mk = _rgba(c["primary"], .30) if palname not in ("frost", "mint") else "rgba(255,214,77,.75)"
        return dict(look="paper", name=palname, fam=c, hfont=LORA, hw=700, upper=False,
                    bg=f"background-color:#F5EBD8;background-image:{GRAIN},radial-gradient(circle at 20% 10%,#FFF8EA 0%,rgba(255,248,234,0) 55%)",
                    fg="#1F1A2E", sub="rgba(31,26,46,.72)", ac=f"font-style:italic;background:linear-gradient(transparent 56%,{mk} 56%,{mk} 94%,transparent 94%);padding:0 .06em",
                    acc=c["primary"], card="#FFFFFF", line="rgba(31,26,46,.16)", btn="#1F1A2E", btnfg="#F5EBD8", dark=False,
                    deco=lambda: paper_deco(c))
    if look == "poster":
        light_bg = palname in ("cream", "mint")
        bgc = c["primary"]
        return dict(look="poster", name=palname, fam=c, hfont=COND, hw=700, upper=True,
                    bg=f"background-color:{bgc};background-image:linear-gradient(rgba(255,255,255,.10) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.10) 2px,transparent 2px);background-size:135px 135px;background-position:-2px -2px",
                    fg="#FFFFFF", sub="rgba(255,255,255,.85)", ac=f"color:{c['accent']}", acc=c["accent"], card="rgba(255,255,255,.12)",
                    line="rgba(255,255,255,.35)", btn="#111111", btnfg="#FFFFFF", dark=True, deco=lambda: poster_deco(c))
    if look == "pop":
        return dict(look="pop", name=palname, fam=c, hfont=POP, hw=700, upper=False,
                    bg=f"background-color:{c['pop']};background-image:radial-gradient(rgba(0,0,0,.16) 3.2px,transparent 3.8px);background-size:30px 30px",
                    fg="#111111", sub="rgba(17,17,17,.78)", ac=f"background:#111;color:{c['pop']};padding:0 .14em;border-radius:.12em;-webkit-box-decoration-break:clone;box-decoration-break:clone",
                    acc=c["primary"], card="#FFFFFF", line="#111111", btn=c["primary"], btnfg="#FFFFFF", dark=False, deco=lambda: pop_deco(c))
    if look == "magazine":
        return dict(look="magazine", name=palname, fam=c, hfont=LORA, hw=700, upper=False,
                    bg=f"background:radial-gradient(120% 80% at 70% 25%,{c['primary']} 0%,{c['deep']} 62%,#05030D 100%)",
                    fg="#FFFFFF", sub="rgba(255,255,255,.8)", ac=f"font-style:italic;color:{c['accent']}", acc=c["accent"], card="rgba(255,255,255,.08)",
                    line="rgba(255,255,255,.25)", btn=c["accent"], btnfg=c["deep"], dark=True, deco=lambda: magazine_deco(c))
    if look == "split":
        return dict(look="split", name=palname, fam=c, hfont=POP, hw=700, upper=False,
                    bg=f"background:linear-gradient(172deg,{c['primary']} 0%,{c['primary']} 50%,{c['light']} 50.1%,{c['light']} 100%)",
                    fg="#16131F", sub="rgba(22,19,31,.7)", ac=f"color:{c['primary']}", acc=c["primary"], card="#FFFFFF", line="rgba(22,19,31,.15)",
                    btn="#16131F", btnfg="#FFFFFF", dark=False, deco=lambda: split_deco(c))
    raise SystemExit(f"unknown look {look}")

# ---------------------------------------------------------------- decorations
def tape(x, y, w, rot, col):
    return A(f"left:{x}px;top:{y}px;width:{w}px;height:56px;background:{col};opacity:.78;transform:rotate({rot}deg);"
             "box-shadow:0 2px 4px rgba(0,0,0,.12);-webkit-mask:linear-gradient(90deg,transparent 0,#000 6px,#000 calc(100% - 6px),transparent 100%)")

def doodle_star(x, y, s, col, rot=0):
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg)" width="{s}" height="{s}" viewBox="0 0 100 100">'
            f'<path d="M50 6 L61 38 L95 40 L68 60 L78 93 L50 73 L22 93 L32 60 L5 40 L39 38 Z" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/></svg>')

def doodle_swirl(x, y, s, col):
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{s}" height="{s*0.5}" viewBox="0 0 200 100">'
            f'<path d="M5 70 C 40 10, 70 10, 80 50 S 120 95, 140 50 S 180 10, 195 40" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round"/></svg>')

def paper_deco(c):
    return (tape(-30, 70, 300, -14, c["accent"]) + A("right:-40px;bottom:330px", tape(0, 0, 300, 18, _rgba(c["primary"], .55)).replace("position:absolute;left:0px;top:0px;", ""))
            + doodle_star(900, 150, 90, c["primary"], 12)
            + A("inset:0;box-shadow:inset 0 0 160px rgba(120,80,30,.18)"))

def poster_deco(c):
    return (A(f"right:-260px;bottom:-260px;width:620px;height:620px;border-radius:50%;border:70px solid {c['accent']};opacity:.9")
            + A("left:0;right:0;top:0;bottom:0;background:linear-gradient(180deg,rgba(0,0,0,0) 60%,rgba(0,0,0,.18) 100%)"))

def burst(x, y, s, col, rot=0):
    pts = []
    import math
    for i in range(32):
        r = 50 if i % 2 == 0 else 36
        a = math.pi * 2 * i / 32
        pts.append(f"{50 + r*math.cos(a):.1f},{50 + r*math.sin(a):.1f}")
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);filter:drop-shadow(8px 8px 0 #111)" width="{s}" height="{s}" viewBox="0 0 100 100">'
            f'<polygon points="{" ".join(pts)}" fill="{col}" stroke="#111" stroke-width="2.5"/></svg>')

def pop_deco(c):
    return burst(820, 40, 280, c["primary"], 10) + A("left:-110px;bottom:-110px", burst(0, 0, 300, "#FFFFFF", -8).replace("position:absolute;left:0px;top:0px;", ""))

def magazine_deco(c):
    return (A(f"left:-200px;top:300px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,{_rgba(c['accent'], .28)} 0%,rgba(0,0,0,0) 65%)")
            + A("inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 70%,rgba(0,0,0,.55) 100%)"))

def split_deco(c):
    return (A(f"right:-140px;top:-140px;width:520px;height:520px;border-radius:50%;background:{c['accent']};opacity:.9")
            + A(f"left:60px;bottom:120px;width:120px;height:120px;border-radius:30px;background:{c['primary']};transform:rotate(18deg);opacity:.9"))

# ---------------------------------------------------------------- brand + CTA per look
def stamp(p, size=230):
    col = p["fam"]["primary"]
    return (f'<div style="width:{size}px;height:{size}px;border-radius:50%;border:7px solid {col};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;'
            f'transform:rotate(-12deg);color:{col};opacity:.88;box-shadow:inset 0 0 0 10px transparent,inset 0 0 0 13px {_rgba(col, .6)}">'
            f'<img src="{LOGO}" style="width:{int(size*.36)}px;height:{int(size*.36)}px;border-radius:{int(size*.09)}px">'
            f'<div style="font-family:{MONO};font-size:{int(size*.12)}px;font-weight:700;letter-spacing:4px">EVENTUN</div></div>')

def sticker(p, size=64):
    return (f'<div style="display:inline-flex;align-items:center;gap:16px;padding:14px 26px 14px 14px;background:#fff;border:5px solid #111;border-radius:22px;'
            f'box-shadow:8px 8px 0 #111;transform:rotate(-4deg);font-family:{POP};font-weight:700;font-size:{int(size*.56)}px;letter-spacing:2px;color:#111">'
            f'<img src="{LOGO}" style="width:{size}px;height:{size}px;border-radius:{int(size*.24)}px">EVENTUN</div>')

def barcode(label="eventun.de", dark=True):
    col = "#fff" if dark else "#111"
    bars = "".join(f'<div style="width:{w}px;height:90px;background:{col if i % 2 == 0 else "transparent"}"></div>' for i, w in enumerate([4, 3, 8, 2, 5, 3, 3, 6, 2, 9, 3, 4, 6, 2, 3, 7, 2, 5, 3, 8, 4]))
    return (f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px;padding:16px 18px;background:{"rgba(255,255,255,.08)" if dark else "#fff"};border-radius:8px">'
            f'<div style="display:flex">{bars}</div><div style="font-family:{MONO};font-size:22px;letter-spacing:3px;color:{col}">{E(label)}</div></div>')

ARROW = '<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def cta(p):
    """Story CTA in the look's style (always shows eventun.de)."""
    L = p["look"]
    if L == "paper":
        return (f'<div style="position:relative;display:inline-flex;align-items:center;gap:18px;font-family:{LORA};font-style:italic;font-weight:700;font-size:62px;color:#1F1A2E;padding:0 10px 18px">'
                f'<span style="font-family:{SCRIPT};font-style:normal;font-size:80px;font-weight:400">→</span>eventun.de'
                f'<svg style="position:absolute;left:0;bottom:0" width="100%" height="22" viewBox="0 0 300 22" preserveAspectRatio="none"><path d="M3 14 C 80 4, 160 20, 297 8" stroke="{p["fam"]["primary"]}" stroke-width="7" fill="none" stroke-linecap="round"/></svg></div>')
    if L == "poster":
        return (f'<div style="align-self:stretch;display:flex;justify-content:space-between;align-items:center;height:130px;padding:0 50px;background:#111;color:#fff;'
                f'font-family:{COND};font-weight:700;font-size:60px;letter-spacing:2px;text-transform:uppercase">eventun.de{ARROW}</div>')
    if L == "pop":
        return (f'<div style="display:inline-flex;align-items:center;gap:20px;height:120px;padding:0 54px;border-radius:24px;background:{p["btn"]};color:#fff;border:6px solid #111;'
                f'box-shadow:10px 10px 0 #111;font-family:{POP};font-weight:700;font-size:48px;transform:rotate(-2deg)">eventun.de{ARROW}</div>')
    if L == "magazine":
        return (f'<div style="display:inline-flex;align-items:center;gap:22px;font-family:{LORA};font-style:italic;font-size:54px;color:#fff;border-bottom:3px solid {p["acc"]};padding-bottom:12px">'
                f'Jetzt auf <b style="font-style:normal;color:{p["acc"]}">eventun.de</b>{ARROW}</div>')
    if L == "split":
        return (f'<div style="display:inline-flex;align-items:center;gap:20px;height:116px;padding:0 54px;border-radius:999px;background:#16131F;color:#fff;font-family:{POP};font-weight:700;font-size:46px">'
                f'eventun.de<span style="display:inline-flex;width:64px;height:64px;border-radius:50%;background:{p["acc"]};align-items:center;justify-content:center;color:#fff">{ARROW}</span></div>')
    return ""

def masthead(p, w, size=150):
    return (f'<div style="width:100%;display:flex;flex-direction:column;align-items:center;gap:10px">'
            f'<div style="display:flex;align-items:center;gap:26px"><img src="{LOGO}" style="width:{int(size*.62)}px;height:{int(size*.62)}px;border-radius:{int(size*.15)}px">'
            f'<div style="font-family:{LORA};font-weight:700;font-size:{size}px;letter-spacing:.06em;line-height:1;color:#fff">EVENTUN</div></div>'
            f'<div style="width:100%;display:flex;justify-content:space-between;border-top:2px solid rgba(255,255,255,.5);border-bottom:2px solid rgba(255,255,255,.5);padding:10px 4px;'
            f'font-family:{INTER};font-size:24px;font-weight:700;letter-spacing:6px;color:rgba(255,255,255,.85)"><span>{rot(TAGLINES)}</span><span>{E(p.get("issue", "DEZEMBER 2026"))}</span></div></div>')

def poster_meta(p, date_label=None):
    date_label = date_label or ISSUE["label"]
    return (f'<div style="width:100%;display:flex;justify-content:space-between;align-items:center;padding-bottom:22px;border-bottom:3px solid rgba(255,255,255,.85);'
            f'font-family:{COND};font-weight:700;font-size:38px;letter-spacing:3px;text-transform:uppercase;color:#fff">'
            f'<span style="display:flex;align-items:center;gap:16px"><img src="{LOGO}" style="width:58px;height:58px;border-radius:14px">EVENTUN</span>'
            f'<span>{E(p.get("issue", date_label))}</span></div>')

def vertical_brand(p, h):
    return A(f"right:26px;top:0;height:{h}px;display:flex;align-items:center",
             f'<div style="writing-mode:vertical-rl;font-family:{POP};font-weight:700;font-size:30px;letter-spacing:14px;color:rgba(22,19,31,.65)">EVENTUN — TUNE YOUR EVENTS</div>')

# ---------------------------------------------------------------- headline
def headline(text, p, fs, align="left", hlfn=None):
    up = "text-transform:uppercase;" if p.get("upper") else ""
    lh = ".92" if p["look"] == "poster" else "1.2" if p["look"] == "pop" else "1.06"
    ls = "-0.01em" if p["look"] == "poster" else "-0.025em" if p["hfont"] == LORA else "-0.03em"
    if p["look"] == "poster": fs = int(fs * 1.28)
    body = hlfn(text, p) if hlfn else E(text)
    return f'<div style="font-family:{p["hfont"]};font-size:{fs}px;font-weight:{p["hw"]};line-height:{lh};letter-spacing:{ls};text-align:{align};{up}">{body}</div>'

# ---------------------------------------------------------------- frames for scene templates
def frame(kind, p, visual, e, top=None, hlfn=None, fs_for=None, kicker=None):
    """Layout of a scene template (visual block + headline + CTA + brand) in a non-glow look."""
    L = p["look"]; text = e.get("text", "")
    W, H = (1080, 1350) if kind == "post" else (1080, 1920)
    fs = (fs_for(text, 92, 80, 70) if kind == "post" else fs_for(text, 104, 92, 80)) if text else 0
    if L == "magazine": fs = int(fs * 1.06)
    if L == "pop":
        visual = f'<div style="align-self:center;filter:drop-shadow(12px 12px 0 #111)">{visual}</div>'
    if L == "paper":
        visual = f'<div style="align-self:center;transform:rotate(-1.2deg);filter:drop-shadow(0 18px 26px rgba(80,50,20,.25))">{visual}</div>'
    kick = kicker(e["kicker"], p) if e.get("kicker") else ""
    align = "left" if L in ("poster", "magazine", "paper", "split") else e.get("align", "center" if kind == "story" else "left")
    head = headline(text, p, fs, align, hlfn) if text else ""
    shell = f'width:{W}px;height:{H}px;position:relative;overflow:hidden;color:{p["fg"]};font-family:{INTER};{p["bg"]}'
    if L == "poster":
        pad = "200px 80px 80px" if kind == "post" else "230px 80px 200px"
        inner = (poster_meta(p) + f'<div style="display:flex;flex-direction:column;gap:46px;width:100%">{kick}{top or ""}{visual}{head}</div>'
                 + (cta(p) if kind == "story" else f'<div style="width:100%;display:flex;justify-content:space-between;border-top:3px solid rgba(255,255,255,.85);padding-top:20px;font-family:{COND};font-weight:700;font-size:34px;letter-spacing:3px;text-transform:uppercase"><span>Tune your events</span><span>balance your life</span></div>'))
        return f'<div style="{shell}">{p["deco"]()}<div style="position:relative;width:{W}px;height:{H}px;padding:{pad};display:flex;flex-direction:column;justify-content:space-between;align-items:stretch">{inner}</div></div>'
    if L == "magazine":
        pad = "190px 80px 50px" if kind == "post" else "230px 80px 210px"
        cover_lines = "".join(f'<div style="font-family:{INTER};font-size:26px;font-weight:800;letter-spacing:4px;color:{p["acc"]}">{E(t)}</div>' for t in rot(FACTS, 2 if kind == "post" else 3))
        foot = (f'<div style="width:100%;display:flex;justify-content:space-between;align-items:flex-end">'
                f'<div style="display:flex;flex-direction:column;gap:22px">{cover_lines if kind == "post" else cta(p)}</div>{barcode()}</div>')
        if kind == "post":  # compact single-row cover lines so tall scenes (quiz, chat) still fit
            cover_lines = f'<div style="font-family:{INTER};font-size:26px;font-weight:800;letter-spacing:4px;color:{p["acc"]}">{" · ".join(E(t) for t in rot(FACTS, 2))}</div>'
            foot = (f'<div style="width:100%;display:flex;justify-content:space-between;align-items:flex-end">'
                    f'<div>{cover_lines}</div>{barcode()}</div>')
        inner = masthead(p, W, 132 if kind == "post" else 150) + f'<div style="display:flex;flex-direction:column;gap:{32 if kind == "post" else 44}px;width:100%">{kick}{top or ""}{visual}{head}</div>' + foot
        return f'<div style="{shell}">{p["deco"]()}<div style="position:relative;width:{W}px;height:{H}px;padding:{pad};display:flex;flex-direction:column;justify-content:space-between">{inner}</div></div>'
    if L == "paper":
        pad = "110px 100px 90px" if kind == "post" else "230px 96px 230px"
        bottom = (f'<div style="width:100%;display:flex;justify-content:space-between;align-items:flex-end">'
                  f'<div>{cta(p) if kind == "story" else ""}</div>{stamp(p, 190 if kind == "post" else 220)}</div>')
        return (f'<div style="{shell}">{p["deco"]()}<div style="position:relative;width:{W}px;height:{H}px;padding:{pad};display:flex;flex-direction:column;justify-content:space-between;align-items:center">'
                f'<div></div><div style="display:flex;flex-direction:column;gap:50px;width:100%;align-items:{"center" if align == "center" else "flex-start"}">{kick}{top or ""}{visual}{head}</div>{bottom}</div></div>')
    if L == "pop":
        pad = "100px 90px 90px" if kind == "post" else "200px 90px 220px"
        return (f'<div style="{shell}">{p["deco"]()}<div style="position:relative;width:{W}px;height:{H}px;padding:{pad};display:flex;flex-direction:column;justify-content:space-between;align-items:center">'
                f'<div style="align-self:flex-start">{sticker(p)}</div>'
                f'<div style="display:flex;flex-direction:column;gap:56px;width:100%;align-items:center">{kick}{top or ""}{visual}{head}</div>'
                f'<div>{cta(p) if kind == "story" else ""}</div></div></div>')
    if L == "split":
        pad = "110px 110px 90px 90px" if kind == "post" else "220px 110px 230px 96px"
        return (f'<div style="{shell}">{p["deco"]()}{vertical_brand(p, H)}'
                f'<div style="position:relative;width:{W}px;height:{H}px;padding:{pad};display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start">'
                f'<div style="display:flex;align-items:center;gap:18px;color:#fff;font-family:{POP};font-weight:700;font-size:38px;letter-spacing:6px"><img src="{LOGO}" style="width:66px;height:66px;border-radius:16px">EVENTUN</div>'
                f'<div style="display:flex;flex-direction:column;gap:56px;width:100%;align-items:flex-start">{kick}{top or ""}{visual}{head}</div>'
                f'<div>{cta(p) if kind == "story" else ""}</div></div></div>')
    raise SystemExit(L)

# ---------------------------------------------------------------- reel chrome
def reel_brand(p):
    """Small brand element for reel scenes per look (glow keeps the centred signature)."""
    L = p["look"]
    if L == "paper": return A("right:70px;bottom:140px", stamp(p, 190))
    if L == "pop": return A("left:70px;bottom:150px", sticker(p, 58))
    if L == "poster": return A("left:80px;right:80px;top:215px", poster_meta(p))
    if L == "magazine": return A("left:80px;right:80px;top:210px", masthead(p, 1080, 120))
    if L == "split": return vertical_brand(p, 1920) + A(f"left:90px;top:170px;display:flex;align-items:center;gap:18px;color:#fff;font-family:{POP};font-weight:700;font-size:36px;letter-spacing:6px", f'<img src="{LOGO}" style="width:62px;height:62px;border-radius:15px">EVENTUN')
    return ""

# seasonal decoration that suits each look
SEASON_VARIANT = dict(glow="lights", paper="paper", poster="flat", pop="comic", magazine="gold", split="lights")
