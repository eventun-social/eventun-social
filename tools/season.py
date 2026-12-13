"""Seasonal decoration layer for EVENTUN images and reels.

season_for("2026-12-14") -> "xmas"   (1–30 December: fairy lights, baubles, snow, sparkles)
season_for("2026-12-31") -> "nye"    (31 Dec and 1 Jan: gold garland, fireworks, confetti)
otherwise None. A spec can force it with "season": "xmas" | "nye" | "none".
overlay(w, h, season, dur=None) returns an absolutely positioned layer; with dur (reels) the snow falls and lights twinkle.
"""
import math, random

def season_for(date):
    if not date: return None
    try:
        y, m, d = (int(x) for x in date[:10].split("-"))
    except Exception:
        return None
    if m == 12 and d <= 30: return "xmas"
    if (m == 12 and d == 31) or (m == 1 and d == 1): return "nye"
    return None

KEYFRAMES = """
@keyframes snowfall{0%{transform:translateY(-260px)}100%{transform:translateY(260px)}}
@keyframes twinkle{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes burst{0%{transform:scale(.2);opacity:0}30%{opacity:1}100%{transform:scale(1.15);opacity:0}}
"""

def _quad(p0, p1, p2, t):
    return ((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0], (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1])

def garland(w, gold=False, dur=None, style="glow"):
    """style: glow (soft glowing bulbs), gold, comic (black outlines), flat (no glow, graphic)"""
    if gold: style = "gold"
    swags = 3; seg = (w + 40) / swags; pts = []; path = "M-20,26"
    for i in range(swags):
        a = (-20 + i * seg, 26); c = (-20 + (i + .5) * seg, 150); b = (-20 + (i + 1) * seg, 26)
        path += f" Q{c[0]:.0f},{c[1]:.0f} {b[0]:.0f},{b[1]:.0f}"
        for k in range(1, 8):
            pts.append(_quad(a, c, b, k / 8))
    cols = ["#FFD166"] * 4 if style == "gold" else ["#FF4D5E", "#FFD166", "#3DDC84", "#22D3FF"]
    if style == "flat": cols = ["#FFFFFF", "#FFD166", "#FFFFFF", "#FF4D5E"]
    wire = "#111" if style == "comic" else "#1F3B2D" if style != "flat" else "rgba(255,255,255,.85)"
    bulbs = ""
    for i, (x, y) in enumerate(pts):
        col = cols[i % 4]
        tw = f"animation:twinkle {1.1 + (i % 3) * .35}s ease-in-out {(i % 5) * .2}s infinite;" if dur else ""
        halo = f'<circle cx="{x:.0f}" cy="{y+14:.0f}" r="26" fill="{col}" opacity=".45" filter="url(#glow)"/>' if style in ("glow", "gold") else ""
        stroke = ' stroke="#111" stroke-width="4"' if style == "comic" else ""
        size = (13, 18) if style == "comic" else (10, 14)
        bulbs += (f'<g style="{tw}transform-origin:{x:.0f}px {y:.0f}px">{halo}'
                  f'<rect x="{x-6:.0f}" y="{y-2:.0f}" width="12" height="11" rx="2" fill="{"#111" if style == "comic" else "#2B3A33" if style != "flat" else "#fff"}"/>'
                  f'<ellipse cx="{x:.0f}" cy="{y+21:.0f}" rx="{size[0]}" ry="{size[1]}" fill="{col}"{stroke}/>'
                  + (f'<ellipse cx="{x-3:.0f}" cy="{y+15:.0f}" rx="3" ry="5" fill="#fff" opacity=".7"/>' if style != "flat" else "") + '</g>')
    return (f'<svg width="{w}" height="230" style="position:absolute;left:0;top:0;overflow:visible"><defs><filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="9"/></filter></defs>'
            f'<path d="{path}" fill="none" stroke="{wire}" stroke-width="{6 if style == "comic" else 4}"/>{bulbs}</svg>')

def paper_ornaments(w):
    """Twine with hanging paper-cut ornaments (fir tree, star, bauble) for the paper look."""
    path = f"M-20,30 Q{w*.25:.0f},120 {w*.5:.0f},40 T{w+20},30"
    def tree(x, y, c): return f'<g transform="translate({x},{y})"><line x1="0" y1="-60" x2="0" y2="0" stroke="#8B6B4A" stroke-width="2"/><path d="M0 0 L34 56 L18 56 L40 92 L-40 92 L-18 56 L-34 56 Z" fill="{c}" stroke="#1F1A2E" stroke-width="2.5" stroke-linejoin="round"/><rect x="-7" y="92" width="14" height="14" fill="#8B6B4A"/></g>'
    def star(x, y, c): return f'<g transform="translate({x},{y})"><line x1="0" y1="-50" x2="0" y2="0" stroke="#8B6B4A" stroke-width="2"/><path d="M0 0 l12 30 32 2-25 20 9 31-28-18-28 18 9-31-25-20 32-2z" fill="{c}" stroke="#1F1A2E" stroke-width="2.5" stroke-linejoin="round"/></g>'
    def ball(x, y, c): return f'<g transform="translate({x},{y})"><line x1="0" y1="-55" x2="0" y2="0" stroke="#8B6B4A" stroke-width="2"/><rect x="-9" y="0" width="18" height="10" fill="#C9A227" stroke="#1F1A2E" stroke-width="2"/><circle cx="0" cy="40" r="32" fill="{c}" stroke="#1F1A2E" stroke-width="2.5"/><path d="M-30 34 Q0 50 30 34" stroke="#fff" stroke-width="5" fill="none" stroke-dasharray="6 6"/></g>'
    items = tree(120, 95, "#2F7D4F") + ball(300, 112, "#D62839") + star(500, 70, "#F4B400") + tree(690, 88, "#2F7D4F") + ball(860, 75, "#D62839") + star(1000, 52, "#F4B400")
    return (f'<svg width="{w}" height="260" style="position:absolute;left:0;top:0;overflow:visible">'
            f'<path d="{path}" fill="none" stroke="#8B6B4A" stroke-width="4"/>{items}</svg>')

def bauble(x, y, r, c1, c2, string):
    return (f'<svg style="position:absolute;left:{x-r-4}px;top:0;overflow:visible" width="{2*r+8}" height="{y+r+6}">'
            f'<defs><radialGradient id="b{x}" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".25" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient></defs>'
            f'<line x1="{r+4}" y1="{y-string}" x2="{r+4}" y2="{y-r-6}" stroke="#C9A227" stroke-width="2"/>'
            f'<rect x="{r-4}" y="{y-r-10}" width="16" height="10" rx="3" fill="#D4AF37"/>'
            f'<circle cx="{r+4}" cy="{y}" r="{r}" fill="url(#b{x})"/>'
            f'<path d="M{4+r*0.25} {y+r*0.1} Q{r+4} {y+r*0.55} {r*1.75+4} {y+r*0.1}" stroke="#fff" stroke-opacity=".55" stroke-width="3" fill="none"/></svg>')

def flake(x, y, s, o):
    arms = "".join(f'<line x1="0" y1="0" x2="{s*math.cos(a):.1f}" y2="{s*math.sin(a):.1f}"/>' for a in [k * math.pi / 3 for k in range(6)])
    return f'<svg style="position:absolute;left:{x}px;top:{y}px;overflow:visible;opacity:{o}" width="1" height="1"><g stroke="#fff" stroke-width="2.4" stroke-linecap="round">{arms}</g></svg>'

def snow(w, h, dur=None, seed=7):
    rnd = random.Random(seed); dots = ""
    for _ in range(80):
        x = rnd.randint(0, w); y = rnd.randint(-260, h); r = rnd.choice([2, 2, 3, 3, 4, 5, 6]); o = rnd.uniform(.35, .85)
        blur = "filter:blur(1px);" if r >= 5 else ""
        dots += f'<div style="position:absolute;left:{x}px;top:{y}px;width:{2*r}px;height:{2*r}px;border-radius:50%;background:#fff;opacity:{o:.2f};{blur}box-shadow:0 0 6px rgba(255,255,255,.6)"></div>'
    for _ in range(9):
        dots += flake(rnd.choice([rnd.randint(20, 160), rnd.randint(w - 160, w - 20)]), rnd.randint(120, h - 220), rnd.randint(10, 18), round(rnd.uniform(.45, .8), 2))
    anim = f"animation:snowfall {dur}s linear 0s both;" if dur else ""
    return f'<div style="position:absolute;inset:0;{anim}">{dots}</div>'

def sparkles(w, h, gold="#FFD166"):
    star = lambda x, y, s: f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{s}" height="{s}" viewBox="0 0 24 24"><path d="M12 0l2.6 9.4L24 12l-9.4 2.6L12 24l-2.6-9.4L0 12l9.4-2.6z" fill="{gold}"/></svg>'
    return star(w - 120, 190, 34) + star(70, 230, 22) + star(w - 70, h - 380, 24) + star(56, h - 420, 30)

def fireworks(w, h, dur=None):
    out = ""
    for (x, y, r, c) in [(150, 170, 120, "#FFD166"), (w - 170, 150, 140, "#FF4D5E"), (w // 2, 110, 90, "#22D3FF")]:
        lines = "".join(f'<line x1="{r + r*0.25*math.cos(a):.0f}" y1="{r + r*0.25*math.sin(a):.0f}" x2="{r + r*math.cos(a):.0f}" y2="{r + r*math.sin(a):.0f}"/>' for a in [k * math.pi / 8 for k in range(16)])
        anim = f"animation:burst 1.6s ease-out {(x % 7) * .15}s infinite;transform-origin:{r}px {r}px;" if dur else ""
        out += f'<svg style="position:absolute;left:{x-r}px;top:{y-r}px;{anim}" width="{2*r}" height="{2*r}"><g stroke="{c}" stroke-width="5" stroke-linecap="round" opacity=".9">{lines}</g></svg>'
    rnd = random.Random(3)
    for _ in range(40):
        out += f'<div style="position:absolute;left:{rnd.randint(0,w)}px;top:{rnd.randint(0,h)}px;width:{rnd.choice([8,10,14])}px;height:{rnd.choice([4,6])}px;background:{rnd.choice(["#FFD166","#FF4D5E","#22D3FF","#fff"])};transform:rotate({rnd.randint(0,180)}deg);opacity:.7;border-radius:2px"></div>'
    return out

def big_flakes(w, h, seed=5, stroke="#FFFFFF"):
    """A few large graphic snowflakes (poster / pop looks)."""
    rnd = random.Random(seed); out = ""
    for (x, y, s) in [(w - 42, int(h * .30), 34), (40, int(h * .18), 30), (w - 40, int(h * .68), 32), (40, int(h * .84), 28)]:
        arms = "".join(f'<line x1="0" y1="0" x2="{s*math.cos(a):.1f}" y2="{s*math.sin(a):.1f}"/><line x1="{s*.55*math.cos(a):.1f}" y1="{s*.55*math.sin(a):.1f}" x2="{s*.55*math.cos(a)+s*.25*math.cos(a+.8):.1f}" y2="{s*.55*math.sin(a)+s*.25*math.sin(a+.8):.1f}"/><line x1="{s*.55*math.cos(a):.1f}" y1="{s*.55*math.sin(a):.1f}" x2="{s*.55*math.cos(a)+s*.25*math.cos(a-.8):.1f}" y2="{s*.55*math.sin(a)+s*.25*math.sin(a-.8):.1f}"/>' for a in [k * math.pi / 3 for k in range(6)])
        out += f'<svg style="position:absolute;left:{x}px;top:{y}px;overflow:visible;transform:rotate({rnd.randint(0,30)}deg)" width="1" height="1"><g stroke="{stroke}" stroke-width="{max(4, s//9)}" stroke-linecap="round" opacity=".9">{arms}</g></svg>'
    return out

def doodle_stars(w, h, col="#C9A227"):
    st = lambda x, y, s, r: f'<svg style="position:absolute;left:{x}px;top:{y}px;transform:rotate({r}deg)" width="{s}" height="{s}" viewBox="0 0 24 24"><path d="M12 1.5l2.7 7.6 8 .3-6.3 5 2.2 7.7L12 17.6 5.4 22.1l2.2-7.7-6.3-5 8-.3z" fill="none" stroke="{col}" stroke-width="1.6" stroke-linejoin="round"/></svg>'
    return st(w - 200, 300, 60, 12) + st(70, 520, 40, -10) + st(w - 120, h - 600, 46, 20) + st(140, h - 760, 30, 5)

def light_snow(w, h, dur=None, n=26, seed=11):
    rnd = random.Random(seed); dots = ""
    for _ in range(n):
        x = rnd.randint(0, w); y = rnd.randint(-200, h); r = rnd.choice([3, 4, 5, 6])
        dots += f'<div style="position:absolute;left:{x}px;top:{y}px;width:{2*r}px;height:{2*r}px;border-radius:50%;background:#fff;opacity:.75;box-shadow:0 0 6px rgba(255,255,255,.6)"></div>'
    anim = f"animation:snowfall {dur}s linear 0s both;" if dur else ""
    return f'<div style="position:absolute;inset:0;{anim}">{dots}</div>'

def overlay(w, h, season, dur=None, variant="lights"):
    """variant: lights (garland+baubles+snow), snow (snow+sparkles), stars (doodle stars), flakes (big graphic flakes),
    sparkle (gold sparkles + light snow), none."""
    z = '<div style="position:absolute;inset:0;pointer-events:none;z-index:50">'
    if variant == "none" or not season: return ""
    if season == "xmas":
        b1 = bauble(int(w * .62), 150, 24, "#E63946", "#7A0F1E", 70); b2 = bauble(int(w * .86), 118, 20, "#FFD166", "#B8860B", 50)
        if variant == "paper":    # paper look: twine with paper-cut ornaments, light snow, doodle stars
            return z + light_snow(w, h, dur, 30) + doodle_stars(w, h) + paper_ornaments(w) + "</div>"
        if variant == "flat":     # poster look: graphic flat garland + big flakes + snow
            return z + light_snow(w, h, dur, 36) + big_flakes(w, h) + garland(w, dur=dur, style="flat") + b1 + b2 + "</div>"
        if variant == "comic":    # pop look: outlined bulbs + baubles + big flakes
            return z + big_flakes(w, h) + light_snow(w, h, dur, 24) + garland(w, dur=dur, style="comic") + b1 + b2 + "</div>"
        if variant == "gold":     # magazine look: golden lights, baubles, sparkles, snow
            return z + snow(w, h, dur) + sparkles(w, h) + garland(w, dur=dur, style="gold") + b1 + b2 + "</div>"
        return (z + f'{snow(w, h, dur)}{sparkles(w, h)}{garland(w, dur=dur)}' + b1 + b2 + "</div>")
    if season == "nye":
        if variant == "lights": return z + f'{fireworks(w, h, dur)}{garland(w, gold=True, dur=dur)}</div>'
        return z + fireworks(w, h, dur) + "</div>"
    return ""
