"""HERO templates: minimal-text, full-canvas designs (one big idea per image).

The motif fills about two thirds of the canvas, the type is huge and fitted to the width,
and every image carries the logo + EVENTUN wordmark. Works as post (1080x1350), story (1080x1920)
and as animated reel scene (1080x1920, see reel.py).

Templates (spec["template"] for posts/stories, scene["type"] for reels):
  hero      {emoji, text, sticker?}                one giant emoji on a colour disc + 1-4 huge words
  heroword  {text, emoji?}                         pure typography poster, lines split with "|", each line fills the width
  heromath  {parts:[e,e,e], result, fix:[EVENTUN, e], word?}   emoji equation, stacked big
  herosplit {before:[emoji,word], after:[emoji,word], labels?} two-tone before/after, half canvas each

Style comes from spec["look"] (glow, paper, poster, pop, magazine, split) + spec["palette"] (colour family).
Use <i>…</i> in text for the accent word.
"""
import html, os
E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = "file://" + os.path.join(ROOT, "assets", "logo.png")
EMO = "'Noto Color Emoji'"
INTER = "'Inter Display','Inter',sans-serif"
LORA = "'Lora',Georgia,serif"
COND = "'TeX Gyre Heros Cn','Inter Display',sans-serif"
POP = "'Poppins','Inter Display',sans-serif"
ARROW = '<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
TEMPLATES = ("hero", "heroword", "heromath", "herosplit")
SEASON_VARIANT = dict(glow="lights", paper="paper", poster="flat", pop="comic", magazine="gold", split="lights")


def style(look, palname):
    """Colour/typography set for a hero image."""
    import looks
    c = looks.FAM.get(palname, looks.FAM["neon"])
    L = look or "glow"
    if L == "paper":
        return dict(L=L, c=c, bg=f"background-color:{c['light']};background-image:{looks.GRAIN}", fg="#1F1A2E", acc=c["primary"],
                    disc=c["primary"], disc2=c["accent"], font=LORA, w=700, up=False, ls="-0.02em", tile="#FFFFFF", tilebd="none",
                    tsh="0 18px 36px rgba(60,30,10,.22)", band=c["primary"], bandfg="#FFFFFF", pill="#1F1A2E", pillfg="#FFFFFF", sticker=c["accent"], stfg="#1F1A2E",
                    dark=False, ital=True)
    if L == "poster":
        return dict(L=L, c=c, bg=f"background:{c['primary']}", fg="#FFFFFF", acc=c["accent"], disc="#FFFFFF", disc2=c["accent"], font=COND, w=700,
                    up=True, ls="-0.005em", tile="rgba(255,255,255,.14)", tilebd="5px solid #FFFFFF", tsh="none", band="#111111", bandfg="#FFFFFF",
                    pill="#111111", pillfg="#FFFFFF", sticker=c["accent"], stfg="#111111", dark=True, ital=False)
    if L == "pop":
        return dict(L=L, c=c, bg=f"background-color:{c['pop']};background-image:radial-gradient(rgba(0,0,0,.14) 3.4px,transparent 4px);background-size:32px 32px",
                    fg="#111111", acc=c["primary"], disc="#FFFFFF", disc2=c["primary"], font=POP, w=800, up=False, ls="-0.03em", tile="#FFFFFF",
                    tilebd="7px solid #111", tsh="12px 12px 0 #111", band=c["primary"], bandfg="#FFFFFF", pill="#111111", pillfg="#FFFFFF",
                    sticker=c["primary"], stfg="#FFFFFF", dark=False, ital=False, outline=True)
    if L == "magazine":
        return dict(L=L, c=c, bg=f"background:radial-gradient(110% 70% at 50% 35%,{c['primary']} 0%,{c['deep']} 60%,#05030D 100%)", fg="#FFFFFF",
                    acc=c["accent"], disc=c["accent"], disc2=c["accent"], font=LORA, w=700, up=False, ls="-0.02em", tile="rgba(255,255,255,.08)",
                    tilebd="2px solid rgba(255,209,102,.55)", tsh="0 20px 50px rgba(0,0,0,.4)", band=c["accent"], bandfg=c["deep"], pill=c["accent"],
                    pillfg=c["deep"], sticker=c["accent"], stfg=c["deep"], dark=True, ital=True, glowdisc=True)
    if L == "split":
        return dict(L=L, c=c, bg=f"background:linear-gradient(165deg,{c['primary']} 0%,{c['primary']} 47%,{c['deep']} 47.1%,{c['deep']} 100%)", fg="#FFFFFF",
                    acc=c["accent"], disc=c["light"], disc2=c["accent"], font=POP, w=800, up=False, ls="-0.03em", tile="#FFFFFF", tilebd="none",
                    tsh="0 22px 44px rgba(0,0,0,.3)", band=c["accent"], bandfg=c["deep"], pill="#FFFFFF", pillfg=c["deep"], sticker=c["accent"],
                    stfg=c["deep"], dark=True, ital=False)
    # glow (default): deep night with neon glow
    return dict(L="glow", c=c, bg=f"background:radial-gradient(90% 60% at 50% 38%,{c['primary']} 0%,{c['deep']} 70%)", fg="#FFFFFF", acc=c["accent"],
                disc=c["accent"], disc2="#FF2DA8", font=INTER, w=800, up=False, ls="-0.035em", tile="rgba(255,255,255,.10)",
                tilebd="2px solid rgba(255,255,255,.28)", tsh="0 24px 60px rgba(0,0,0,.35)", band="linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8)",
                bandfg="#FFFFFF", pill="linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8)", pillfg="#FFFFFF", sticker=c["accent"], stfg=c["deep"], dark=True,
                ital=False, glowdisc=True)


def words(text, s):
    """'Wer <i>zahlt?</i>' -> html with the accent word coloured (italic in serif looks)."""
    t = E(text).replace("&lt;i&gt;", f'<span style="color:{s["acc"]};{"font-style:italic;" if s["ital"] else ""}">').replace("&lt;/i&gt;", "</span>")
    return t


def A(st, c=""): return f'<div style="position:absolute;{st}">{c}</div>'


def an(anim, name, t, d=.6):
    return anim(name, t, d) if anim else ""


def brand(s, top, center=True):
    fg = s["fg"]
    return A(f"left:0;right:0;top:{top}px;display:flex;justify-content:{'center' if center else 'flex-start'};padding:0 80px;z-index:5",
             f'<div style="display:flex;align-items:center;gap:20px"><img src="{LOGO}" style="width:78px;height:78px;border-radius:19px;box-shadow:0 8px 20px rgba(0,0,0,.25)">'
             f'<span style="font-family:{INTER};font-size:44px;font-weight:800;letter-spacing:12px;color:{fg}">EVENTUN</span></div>')


def footer(s, kind, H, reel=False):
    if reel: return ""
    if kind == "story":
        return A(f"left:0;right:0;bottom:190px;display:flex;justify-content:center;z-index:5",
                 f'<div style="display:inline-flex;align-items:center;gap:22px;height:118px;padding:0 60px;border-radius:999px;background:{s["pill"]};color:{s["pillfg"]};'
                 f'font-family:{INTER};font-size:50px;font-weight:800;box-shadow:0 18px 40px rgba(0,0,0,.28);{"border:5px solid #111;" if s.get("outline") else ""}">eventun.de{ARROW}</div>')
    return A(f"left:0;right:0;bottom:62px;display:flex;justify-content:center;z-index:5",
             f'<div style="font-family:{INTER};font-size:38px;font-weight:800;letter-spacing:3px;color:{s["fg"]};opacity:.92">eventun.de</div>')


def fitline(text, s, cap, group="g", align="center", extra=""):
    """One line of big type that the FIT script scales to fill its box (cap = max font size)."""
    up = "text-transform:uppercase;" if s["up"] else ""
    return (f'<div style="width:100%;text-align:{align};white-space:nowrap;line-height:.98;{extra}">'
            f'<span data-hfit="{group}" data-cap="{cap}" style="display:inline-block;font-family:{s["font"]};font-weight:{s["w"]};letter-spacing:{s["ls"]};'
            f'font-size:{cap}px;color:{s["fg"]};{up}">{words(text, s)}</span></div>')


# scale [data-hfit] spans so the widest line of each group fills its parent (never above data-cap)
FIT = """<script>(function(){var g={};[].slice.call(document.querySelectorAll('[data-hfit]')).forEach(function(e){(g[e.dataset.hfit]=g[e.dataset.hfit]||[]).push(e)});
Object.keys(g).forEach(function(k){var els=g[k],f=1e9;els.forEach(function(e){var cap=parseFloat(e.dataset.cap),fs=parseFloat(getComputedStyle(e).fontSize),
w=e.offsetWidth,box=e.parentNode.clientWidth;f=Math.min(f,cap,fs*box/Math.max(1,w))});
f=Math.floor(f);els.forEach(function(e){e.style.fontSize=f+'px'})});})();</script>"""


def tile(x, s, size, extra="", hot=False):
    bg = "#FFFFFF" if hot else s["tile"]
    bd = s["tilebd"] if not hot or s.get("outline") else "none"
    inner = (f'<img src="{LOGO}" style="width:{int(size*.74)}px;height:{int(size*.74)}px;border-radius:{int(size*.17)}px">' if x == "EVENTUN"
             else f'<span style="font-family:{EMO};font-size:{int(size*.6)}px;line-height:1">{E(x)}</span>')
    rad = "50%" if s["L"] == "magazine" else "0" if s["L"] == "poster" else f"{int(size*.2)}px"
    return (f'<div style="flex:none;width:{size}px;height:{size}px;display:flex;align-items:center;justify-content:center;background:{bg};border:{bd};'
            f'border-radius:{rad};box-shadow:{s["tsh"]};{extra}">{inner}</div>')


def opsym(sym, s, size, extra=""):
    col = s["acc"] if s["L"] not in ("pop",) else "#111"
    return f'<div style="flex:none;font-family:{INTER};font-size:{size}px;font-weight:900;line-height:1;color:{col};{extra}">{sym}</div>'


def disc(s, d, cx, cy, anim=None):
    if s.get("glowdisc"):
        return A(f"left:{cx-d//2}px;top:{cy-d//2}px;width:{d}px;height:{d}px;border-radius:50%;background:radial-gradient(circle,{s['disc']} 0%,rgba(0,0,0,0) 66%);opacity:.75")
    ring = f"border:7px solid #111;box-shadow:16px 16px 0 #111;" if s.get("outline") else ""
    return A(f"left:{cx-d//2}px;top:{cy-d//2}px;width:{d}px;height:{d}px;border-radius:50%;background:{s['disc']};{ring}{an(anim,'pop',0,.5)}")


# ---------------------------------------------------------------- templates
def t_hero(e, s, kind, H, anim=None):
    st = kind == "story"
    d, cy, es = (860, 800, 560) if st else (700, 600, 450)
    if kind == "reel": d, cy, es = 860, 820, 560
    em_col = "" if s["disc"] not in ("#FFFFFF",) else ""
    sticker = ""
    if e.get("sticker"):
        sticker = A(f"right:70px;top:{cy + d//2 - 190}px;z-index:4",
                    f'<div style="padding:20px 38px;border-radius:22px;background:{s["sticker"]};color:{s["stfg"]};font-family:{INTER};font-size:56px;font-weight:900;'
                    f'transform:rotate(-7deg);box-shadow:0 14px 34px rgba(0,0,0,.3);{"border:6px solid #111;" if s.get("outline") else ""}{an(anim,"slam",.55,.5)}">{E(e["sticker"])}</div>')
    emo = A(f"left:0;right:0;top:{cy - es//2 - 20}px;display:flex;justify-content:center;z-index:3",
            f'<div style="font-family:{EMO};font-size:{es}px;line-height:1;transform:rotate(-8deg);filter:drop-shadow(0 36px 40px rgba(0,0,0,.35));{an(anim,"slam",.15,.55)}">{E(e["emoji"])}</div>')
    lines = e.get("text", "").split("|")
    top = cy + d // 2 + (60 if st or kind == "reel" else 40)
    bottom = 340 if st else (150 if kind == "post" else 300)
    txt = A(f"left:80px;right:80px;top:{top}px;bottom:{bottom}px;display:flex;flex-direction:column;justify-content:center;z-index:4;{an(anim,'pop',.45,.55)}",
            "".join(fitline(l, s, 230 if kind != "post" else 170) for l in lines))
    return disc(s, d, 540, cy, anim) + emo + sticker + txt


def t_heroword(e, s, kind, H, anim=None):
    lines = e["text"].split("|")
    top = 320 if kind != "post" else 270
    bottom = 340 if kind == "story" else (150 if kind == "post" else 300)
    cap = 420 if kind != "post" else 330
    # never let the stacked lines grow taller than their box (they would run into the brand / the emoji)
    avail = H - (top + 40) - (bottom + ((340 if kind != "post" else 280) if e.get("emoji") else 0))
    cap = min(cap, int(avail / max(1, len(lines)) / 1.0))
    rows = "".join(f'<div style="{an(anim,"pop",.12 + i*.28,.5)}">{fitline(l, s, cap, "w%d" % i, "left")}</div>' for i, l in enumerate(lines))
    emo = ""
    sz = 340 if kind != "post" else 280
    if e.get("emoji"):
        emo = A(f"right:70px;bottom:{bottom - 30}px;z-index:4",
                f'<div style="font-family:{EMO};font-size:{sz}px;line-height:1;transform:rotate(12deg);filter:drop-shadow(0 26px 30px rgba(0,0,0,.35));{an(anim,"slam",.2 + len(lines)*.28,.5)}">{E(e["emoji"])}</div>')
    return A(f"left:80px;right:80px;top:{top + 40}px;bottom:{bottom + (sz if e.get('emoji') else 0)}px;display:flex;flex-direction:column;justify-content:center;gap:6px;z-index:3", rows) + emo


def t_heromath(e, s, kind, H, anim=None):
    post = kind == "post"
    ts, rs, fs = (210, 300, 190) if post else (262, 400, 230)
    parts = e["parts"]
    n = len(parts)
    ts = min(ts, int((920 - (n - 1) * 70) / n))
    row, t = [], .1
    for i, x in enumerate(parts):
        if i: row.append(opsym("+", s, int(ts * .45), an(anim, "pop", t - .12, .4)))
        row.append(tile(x, s, ts, an(anim, "pop", t, .45))); t += .3
    r1 = f'<div style="display:flex;align-items:center;justify-content:center;gap:16px">{"".join(row)}</div>'
    r2 = (f'<div style="display:flex;align-items:center;justify-content:center;gap:40px">{opsym("=", s, int(rs*.42), an(anim,"pop",t,.4))}'
          f'{tile(e["result"], s, rs, "transform:rotate(-5deg);" + an(anim,"slam",t + .2,.5))}</div>')
    t += .8
    fix = ""
    if e.get("fix"):
        a, b = e["fix"][0], e["fix"][-1]
        word = (f'<div style="font-family:{s["font"]};font-size:{78 if post else 92}px;font-weight:{s["w"]};color:{s["bandfg"]};letter-spacing:{s["ls"]};'
                f'{"text-transform:uppercase;" if s["up"] else ""}white-space:nowrap">{E(e["word"])}</div>' if e.get("word") else "")
        fsz = 160 if post else 190
        fix = (f'<div style="display:flex;align-items:center;justify-content:center;gap:28px;padding:{26 if post else 34}px 50px;border-radius:999px;background:{s["band"]};'
               f'box-shadow:0 20px 50px rgba(0,0,0,.3);{"border:7px solid #111;" if s.get("outline") else ""}{an(anim,"rise",t,.55)}">'
               f'{tile(a, s, fsz, "", True)}<div style="font-family:{INTER};font-size:{int(fsz*.5)}px;font-weight:900;color:{s["bandfg"]}">=</div>'
               f'<span style="font-family:{EMO};font-size:{int(fsz*.78)}px;line-height:1">{E(b)}</span>{word}</div>')
    top = 300 if not post else 250
    bottom = 340 if kind == "story" else (130 if post else 300)
    return A(f"left:60px;right:60px;top:{top}px;bottom:{bottom}px;display:flex;flex-direction:column;align-items:center;justify-content:space-evenly;z-index:3",
             r1 + r2 + fix)


def t_herosplit(e, s, kind, H, anim=None):
    c = s["c"]
    la, lb = e.get("labels", ["VORHER", "MIT EVENTUN"])
    post = kind == "post"
    dull = "#2B2B33" if s["dark"] else "#E9E4DA"
    good_bg = c["primary"] if s["L"] != "poster" else c["deep"]
    up = "text-transform:uppercase;" if s["up"] else ""

    def block(lbl, em, word, good, t0, es, cap, gap):
        fg = "#FFFFFF" if (good or s["dark"]) else "#2B2B33"
        chip = (f'<div style="padding:10px 28px;border-radius:999px;background:{c["accent"] if good else ("rgba(255,255,255,.14)" if s["dark"] else "rgba(0,0,0,.08)")};'
                f'color:{c["deep"] if good else fg};font-family:{INTER};font-size:30px;font-weight:900;letter-spacing:5px;white-space:nowrap">{E(lbl)}</div>')
        tilt = "rotate(-8deg)" if not good else "rotate(6deg)"
        filt = "grayscale(.35)" if not good else "drop-shadow(0 30px 34px rgba(0,0,0,.35))"
        strike = "" if good else f"text-decoration:line-through;text-decoration-thickness:8px;text-decoration-color:{c['accent']};"
        return (f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:{gap}px;width:100%;height:100%">' + chip
                + f'<div style="font-family:{EMO};font-size:{es}px;line-height:1;transform:{tilt};filter:{filt};{an(anim,"slam",t0,.5)}">{E(em)}</div>'
                + f'<div style="white-space:nowrap;width:100%;text-align:center"><span data-hfit="split" data-cap="{cap}" style="display:inline-block;font-family:{s["font"]};font-weight:{s["w"]};'
                  f'letter-spacing:{s["ls"]};color:{fg};font-size:{cap}px;{up}{strike}{an(anim,"pop",t0+.2,.45)}">{E(word)}</span></div></div>')
    badge_st = "width:150px;height:150px;border-radius:50%;background:#FFFFFF;display:flex;align-items:center;justify-content:center;box-shadow:0 16px 40px rgba(0,0,0,.35);z-index:6;"
    logo = f'<img src="{LOGO}" style="width:104px;height:104px;border-radius:24px">'
    if post:  # side by side
        bgs = A(f"left:0;top:0;width:1080px;height:{H}px;background:{dull}") + A(f"left:540px;top:-100px;width:900px;height:{H+200}px;background:{good_bg};transform:rotate(4deg);transform-origin:0 50%")
        y0, y1 = 300, H - 140
        return (bgs + A(f"left:30px;top:{y0}px;width:500px;height:{y1-y0}px;z-index:3", block(la, e["before"][0], e["before"][1], False, .1, 260, 96, 30))
                + A(f"left:560px;top:{y0}px;width:490px;height:{y1-y0}px;z-index:3", block(lb, e["after"][0], e["after"][1], True, 1.1, 260, 96, 30))
                + A(f"left:{540-75}px;top:{(y0+y1)//2-75}px;{badge_st}{an(anim,'slam',.9,.45)}", logo))
    mid = 1000
    bgs = (A(f"left:0;top:0;width:1080px;height:{mid}px;background:{dull}") + A(f"left:0;top:{mid}px;width:1080px;height:{H-mid}px;background:{good_bg}")
           + A(f"left:-40px;top:{mid-60}px;width:1160px;height:120px;background:{good_bg};transform:rotate(-4deg)"))
    yb = H - (330 if kind == "story" else 250)
    return (bgs + A(f"left:60px;right:60px;top:320px;height:{mid-80-320}px;z-index:3", block(la, e["before"][0], e["before"][1], False, .1, 300, 130, 20))
            + A(f"left:60px;right:60px;top:{mid+70}px;height:{yb-mid-70}px;z-index:3", block(lb, e["after"][0], e["after"][1], True, 1.1, 290, 130, 20))
            + A(f"right:70px;top:{mid-95}px;{badge_st}{an(anim,'slam',.9,.45)}", logo))


T = dict(hero=t_hero, heroword=t_heroword, heromath=t_heromath, herosplit=t_herosplit)


def build(kind, e, anim=None):
    """Full canvas html (without season overlay). kind: post | story | reel."""
    s = style(e.get("look", "glow"), e.get("palette", "xmas"))
    H = 1350 if kind == "post" else 1920
    tpl = e.get("template") or e.get("type")
    body = T[tpl](e, s, kind, H, anim)
    btop = 195 if kind == "post" else 205
    return (f'<div data-nofit style="width:1080px;height:{H}px;position:relative;overflow:hidden;color:{s["fg"]};{s["bg"]}">'
            f'{body}{brand(s, btop)}{footer(s, kind, H, kind == "reel")}</div>')
