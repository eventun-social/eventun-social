"""Universal scene templates: each works as a feed post (1080x1350) and as a story (1080x1920), in any palette.
Every scene builder returns the visual block; frame() adds headline, CTA pill (stories) and brand signature."""
from render import A, R, E, P, LOGO, CHECK, CROSS, ARROW, hl, plain, sig, kicker, fs_for

MONO = "'DejaVu Sans Mono',monospace"

def frame(kind, p, visual, e, top=None):
    text = e.get("text", "")
    if kind == "post":
        fs = fs_for(text, 92, 80, 70) if visual else fs_for(text, 128, 112, 96)
        headline = f'<div style="font-size:{fs}px;font-weight:700;line-height:1.05;letter-spacing:-0.03em;text-align:{e.get("align","left")}">{hl(text, p)}</div>' if text else ""
        inner = (f'<div style="display:flex;flex-direction:column;gap:{e.get("gap",50)}px;{"align-items:center" if e.get("align")=="center" else ""}">'
                 + (kicker(e["kicker"], p) if e.get("kicker") else "") + (top or "") + visual + headline + "</div>")
        return (f'<div style="width:1080px;height:1350px;position:relative;overflow:hidden;color:{p["fg"]};{p["bg"]}">' + p["deco"]()
                + A(f'top:40px;left:40px;right:40px;bottom:40px;border:2px solid {p["line"]};border-radius:44px')
                + R("width:1080px;height:1350px;padding:110px 110px 96px;display:flex;flex-direction:column;justify-content:space-between", "<div></div>" + inner + sig(p)) + "</div>")
    fs = fs_for(text, 104, 92, 80)
    headline = f'<div style="font-size:{fs}px;font-weight:700;line-height:1.04;letter-spacing:-0.03em;text-align:center">{hl(text, p)}</div>' if text else ""
    pill = (f'<div style="display:inline-flex;align-items:center;gap:20px;height:112px;padding:0 52px;border-radius:999px;background:{p["btn"]};color:{p["btnfg"]};font-size:44px;font-weight:700">eventun.de{ARROW}</div>')
    return (f'<div style="width:1080px;height:1920px;position:relative;overflow:hidden;color:{p["fg"]};{p["bg"]}">' + p["deco"]()
            + R("width:1080px;height:1920px;padding:220px 96px 250px;display:flex;flex-direction:column;align-items:center;justify-content:space-between",
                (kicker(e["kicker"], p).replace("align-self:flex-start", "align-self:center") if e.get("kicker") else "<div></div>")
                + (top or "") + visual + f'<div style="display:flex;flex-direction:column;align-items:center;gap:48px;width:100%">{headline}{pill}</div>' + sig(p, 64)) + "</div>")

def card_bg(p): return "#FFFFFF" if not p["dark"] else "rgba(255,255,255,.08)"

# 1 nutrition label: rows [[label,value]], serving
def nutrition(e, p, W):
    rows = "".join(f'<div style="display:flex;justify-content:space-between;border-top:{"10px" if i == 0 else "3px"} solid #111;padding:12px 0;font-size:36px"><b>{E(a)}</b><span style="font-weight:700">{E(b)}</span></div>' for i, (a, b) in enumerate(e["rows"]))
    return (f'<div style="width:{min(W,760)}px;align-self:center;background:#fff;color:#111;border:8px solid #111;padding:26px 34px 22px;transform:rotate(-1.5deg);box-shadow:0 30px 70px rgba(0,0,0,.3)">'
            f'<div style="font-size:84px;font-weight:900;letter-spacing:-2px;line-height:1">Nährwerte</div>'
            f'<div style="font-size:30px;padding:8px 0 14px">Portion: {E(e.get("serving","1 Gruppenreise"))}</div>{rows}'
            f'<div style="border-top:10px solid #111;padding-top:10px;font-size:24px">{E(e.get("foot", "* Tagesbedarf an Zettelchaos: 0 %"))}</div></div>')

# 2 boarding pass: from, to, fields [[k,v]x3]
def boarding(e, p, W):
    bar = "".join(f'<div style="width:{w}px;height:100%;background:#111"></div>' for w in [5,10,3,8,4,12,3,6,9,4,7,3,10,5])
    f3 = "".join(f'<div style="display:flex;flex-direction:column;gap:6px"><span style="font-size:22px;letter-spacing:4px;opacity:.6">{E(k)}</span><span style="font-size:34px;font-weight:800">{E(v)}</span></div>' for k, v in e["fields"])
    return (f'<div style="width:{W}px;align-self:center;display:flex;border-radius:40px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.35);background:#fff;color:#14123A">'
            f'<div style="flex:1;padding:40px 44px;display:flex;flex-direction:column;gap:30px">'
            f'<div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:26px;font-weight:800;letter-spacing:6px">BORDKARTE</span><img src="{LOGO}" style="width:60px;height:60px;border-radius:14px"></div>'
            f'<div style="display:flex;align-items:center;justify-content:space-between"><div><div style="font-size:22px;letter-spacing:4px;opacity:.6">VON</div><div style="font-size:72px;font-weight:900;letter-spacing:-2px">{E(e["from"])}</div></div>'
            f'<svg width="80" height="80" viewBox="0 0 24 24" fill="#7A2BFF"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg>'
            f'<div style="text-align:right"><div style="font-size:22px;letter-spacing:4px;opacity:.6">NACH</div><div style="font-size:72px;font-weight:900;letter-spacing:-2px;background:linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8);-webkit-background-clip:text;color:transparent">{E(e["to"])}</div></div></div>'
            f'<div style="display:flex;justify-content:space-between;gap:28px">{f3}</div></div>'
            f'<div style="width:120px;border-left:4px dashed #ccc;padding:30px 24px;display:flex;gap:4px">{bar}</div></div>')

# 3 music player: song, artist
def player(e, p, W):
    side = 520 if W > 860 else 330
    return (f'<div style="width:{W}px;align-self:center;padding:44px;border-radius:52px;background:{card_bg(p)};border:2px solid {p["line"]};display:flex;flex-direction:column;align-items:center;gap:30px;box-shadow:0 30px 80px rgba(0,0,0,.25)">'
            f'<div style="width:{side}px;height:{side}px;border-radius:36px;background:linear-gradient(135deg,#22D3FF,#8B3DFF,#FF2DA8);display:flex;align-items:center;justify-content:center;box-shadow:0 20px 60px rgba(139,61,255,.5)"><img src="{LOGO}" style="width:{int(side*.45)}px;height:{int(side*.45)}px;border-radius:40px"></div>'
            f'<div style="align-self:stretch"><div style="font-size:44px;font-weight:800">{E(e["song"])}</div><div style="font-size:32px;color:{p["sub"]}">{E(e["artist"])}</div></div>'
            f'<div style="align-self:stretch;height:10px;border-radius:5px;background:{p["line"]};position:relative"><div style="position:absolute;left:0;top:0;bottom:0;width:62%;border-radius:5px;background:{p["acc"]}"></div><div style="position:absolute;left:62%;top:-9px;width:28px;height:28px;border-radius:50%;background:{p["acc"]}"></div></div>'
            f'<div style="display:flex;gap:80px;align-items:center"><svg width="56" height="56" viewBox="0 0 24 24" fill="{p["fg"]}"><path d="M6 6h2v12H6zM9.5 12L18 6v12z"/></svg>'
            f'<div style="width:110px;height:110px;border-radius:50%;background:{p["btn"]};display:flex;align-items:center;justify-content:center"><svg width="50" height="50" viewBox="0 0 24 24" fill="{p["btnfg"]}"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg></div>'
            f'<svg width="56" height="56" viewBox="0 0 24 24" fill="{p["fg"]}"><path d="M16 6h2v12h-2zM6 6l8.5 6L6 18z"/></svg></div></div>')

# 4 search bar: query, suggestions [..], last suggestion highlighted
def search(e, p, W):
    ic = f'<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#666" stroke-width="2.5" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>'
    sug = "".join(f'<div style="display:flex;align-items:center;gap:22px;padding:22px 34px;font-size:34px;{"background:linear-gradient(90deg,rgba(34,211,255,.18),rgba(255,45,168,.18));font-weight:700" if i == len(e["suggestions"]) - 1 else "color:#444"}">{ic}<span>{E(s)}</span></div>' for i, s in enumerate(e["suggestions"]))
    return (f'<div style="width:{W}px;align-self:center;background:#fff;color:#111;border-radius:44px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.3)">'
            f'<div style="display:flex;align-items:center;gap:22px;padding:30px 34px;border-bottom:2px solid #eee;font-size:38px;font-weight:600">{ic}<span>{E(e["query"])}</span><span style="width:3px;height:44px;background:#7A2BFF"></span></div>{sug}</div>')

# 5 pizza / pie split: names [..]
def pizza(e, p, W):
    import math
    n = len(e["names"]); size = min(W, 640); r = size / 2 - 10; c = size / 2
    cols = ["#22D3FF", "#5B8CFF", "#8B3DFF", "#C04BFF", "#FF2DA8", "#FF6B8A"]
    sl, lb = "", ""
    for i, name in enumerate(e["names"]):
        a0 = 2 * math.pi * i / n - math.pi / 2; a1 = 2 * math.pi * (i + 1) / n - math.pi / 2
        x0, y0, x1, y1 = c + r * math.cos(a0), c + r * math.sin(a0), c + r * math.cos(a1), c + r * math.sin(a1)
        sl += f'<path d="M{c},{c} L{x0:.1f},{y0:.1f} A{r},{r} 0 0,1 {x1:.1f},{y1:.1f} Z" fill="{cols[i % 6]}" stroke="#fff" stroke-width="8"/>'
        am = (a0 + a1) / 2; lx, ly = c + r * .62 * math.cos(am), c + r * .62 * math.sin(am)
        lb += f'<text x="{lx:.0f}" y="{ly:.0f}" text-anchor="middle" dominant-baseline="middle" font-family="Inter Display" font-weight="800" font-size="{int(size/14)}" fill="#fff">{E(name)}</text>'
    return (f'<div style="align-self:center;position:relative;width:{size}px;height:{size}px;filter:drop-shadow(0 30px 50px rgba(0,0,0,.3))">'
            f'<svg width="{size}" height="{size}">{sl}{lb}<circle cx="{c}" cy="{c}" r="{int(size*.13)}" fill="#fff"/></svg>'
            f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:{int(size/9)}px;font-weight:900;color:#14123A">=</div></div>')

# 6 scoreboard: left, right, ls, rs, status
def scoreboard(e, p, W):
    dig = lambda t: f'<div style="font-family:{MONO};font-size:150px;font-weight:700;color:#FFD166;text-shadow:0 0 30px rgba(255,209,102,.8);background:#0B0B0B;border-radius:20px;padding:10px 40px;line-height:1">{E(t)}</div>'
    return (f'<div style="width:{W}px;align-self:center;background:#151515;border:10px solid #2a2a2a;border-radius:40px;padding:40px;display:flex;flex-direction:column;align-items:center;gap:26px;box-shadow:0 30px 80px rgba(0,0,0,.4);color:#fff">'
            f'<div style="font-size:26px;letter-spacing:8px;color:#FF5C5C;font-weight:800">● {E(e.get("status","ABPFIFF"))}</div>'
            f'<div style="display:flex;align-items:center;justify-content:space-between;width:100%;gap:20px"><div style="flex:1;text-align:center;font-size:44px;font-weight:800">{E(e["left"])}</div>{dig(e["ls"])}<div style="font-size:90px;font-weight:900;color:#FFD166">:</div>{dig(e["rs"])}<div style="flex:1;text-align:center;font-size:44px;font-weight:800">{E(e["right"])}</div></div></div>')

# 7 sticky notes: notes [4], last one is the EVENTUN answer
def sticky(e, p, W):
    cols = ["#FFE680", "#FFB3D9", "#B9F2FF", "#C6FF3D"]; rots = [-6, 5, -3, 4]
    ns = "".join(f'<div style="width:{int(W/2)-30}px;height:{int(W/2)-(110 if W < 880 else 60)}px;padding:34px;background:{cols[i%4]};color:#1a1a1a;transform:rotate({rots[i%4]}deg);box-shadow:0 18px 30px rgba(0,0,0,.25);font-family:{MONO};font-size:{40 if len(t)<22 else 34}px;font-weight:700;line-height:1.25;display:flex;align-items:center;{"text-decoration:line-through;opacity:.85" if i < len(e["notes"])-1 else ""}">{E(t)}</div>' for i, t in enumerate(e["notes"]))
    return f'<div style="width:{W}px;align-self:center;display:flex;flex-wrap:wrap;gap:34px 40px;justify-content:center">{ns}</div>'

# 8 horoscope: title, signs [[sign, text]x3]
def horoscope(e, p, W):
    rows = "".join(f'<div style="display:flex;gap:26px;align-items:flex-start;padding:26px 0;border-top:2px solid {p["line"]}"><div style="flex:none;width:200px;font-size:34px;font-weight:800;{p["ac"]}">{E(s)}</div><div style="font-size:34px;line-height:1.3">{E(t)}</div></div>' for s, t in e["signs"])
    stars = "".join(A(f"left:{x}%;top:{y}%;width:{s}px;height:{s}px;border-radius:50%;background:{p['acc']};opacity:.7") for x, y, s in [(94, 6, 10), (97, 50, 7), (90, 94, 8), (60, 3, 6)])
    return (f'<div style="width:{W}px;align-self:center;position:relative;padding:44px 48px;border-radius:44px;background:{card_bg(p)};border:2px solid {p["line"]}">{stars}'
            f'<div style="font-size:30px;letter-spacing:8px;font-weight:800;padding-bottom:18px">✶ {E(e.get("title","DEIN GELD-HOROSKOP"))}</div>{rows}</div>')

# 9 quiz: options [4]
def quiz(e, p, W):
    L = "ABCD"
    ops = "".join(f'<div style="display:flex;align-items:center;gap:26px;padding:{20 if W < 940 else 26}px 30px;border-radius:30px;background:{"linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8)" if i == len(e["options"])-1 else card_bg(p)};{"color:#fff;" if i == len(e["options"])-1 else ""}border:2px solid {p["line"]}"><div style="flex:none;width:64px;height:64px;border-radius:50%;background:{p["btn"] if i < len(e["options"])-1 else "#fff"};color:{p["btnfg"] if i < len(e["options"])-1 else "#7A2BFF"};display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:900">{L[i]}</div><div style="font-size:36px;font-weight:600;line-height:1.2">{E(o)}</div></div>' for i, o in enumerate(e["options"]))
    return f'<div style="width:{W}px;align-self:center;display:flex;flex-direction:column;gap:{16 if W < 940 else 20}px">{ops}</div>'

# 10 trip map: stops [3-4 city names], tag
def tripmap(e, p, W):
    H = 520; pts = [(90, 400), (300, 170), (520, 380), (720, 150)][:len(e["stops"])]
    sc = W / 860; pts = [(int(x * sc), y) for x, y in pts]
    path = "M" + " C".join(f"{x},{y}" for x, y in pts[:1]) + "".join(f" Q{(pts[i][0]+pts[i+1][0])//2},{min(pts[i][1],pts[i+1][1])-90} {pts[i+1][0]},{pts[i+1][1]}" for i in range(len(pts)-1))
    pins = "".join(f'<g><circle cx="{x}" cy="{y}" r="22" fill="{["#22D3FF","#8B3DFF","#FF2DA8","#FFD166"][i%4]}" stroke="#fff" stroke-width="6"/><text x="{x}" y="{y+70}" text-anchor="middle" font-family="Inter Display" font-weight="800" font-size="34" fill="{p["fg"]}">{E(n)}</text></g>' for i, ((x, y), n) in enumerate(zip(pts, e["stops"])))
    return (f'<div style="width:{W}px;height:{H+40}px;align-self:center;position:relative;border-radius:44px;background:{card_bg(p)};border:2px solid {p["line"]};overflow:hidden">'
            f'<div style="position:absolute;inset:0;background-image:linear-gradient({p["line"]} 2px,transparent 2px),linear-gradient(90deg,{p["line"]} 2px,transparent 2px);background-size:70px 70px;opacity:.5"></div>'
            f'<svg width="{W}" height="{H+40}" style="position:absolute;inset:0"><path d="{path}" fill="none" stroke="{p["acc"]}" stroke-width="7" stroke-dasharray="18 14" stroke-linecap="round"/>{pins}</svg>'
            f'<div style="position:absolute;right:30px;bottom:30px;padding:14px 26px;border-radius:999px;background:{p["btn"]};color:{p["btnfg"]};font-size:28px;font-weight:800">{E(e.get("tag","all costs: shared"))}</div></div>')

# 11 week calendar: days [7 short notes], last is the EVENTUN fix
def week(e, p, W):
    names = ["MO", "DI", "MI", "DO", "FR", "SA", "SO"]
    cw = (W - 6 * 14) // 4
    cells = "".join(f'<div style="width:{cw}px;height:{cw}px;border-radius:26px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;background:{"linear-gradient(135deg,#22D3FF,#8B3DFF,#FF2DA8)" if i == 6 else card_bg(p)};{"color:#fff;" if i == 6 else ""}border:2px solid {p["line"]}"><span style="font-size:22px;font-weight:800;letter-spacing:3px;opacity:.7">{names[i]}</span><span style="font-size:{26 if len(t)>12 else 30}px;font-weight:700;line-height:1.15">{E(t)}</span></div>' for i, t in enumerate(e["days"]))
    return f'<div style="width:{W}px;align-self:center;display:flex;flex-wrap:wrap;gap:14px;justify-content:center">{cells}</div>'

# 12 slider poll: question (as kicker-like), left, right
def slider(e, p, W):
    return (f'<div style="width:{W}px;align-self:center;padding:46px 50px;border-radius:44px;background:#fff;color:#14123A;box-shadow:0 30px 80px rgba(0,0,0,.3);display:flex;flex-direction:column;gap:40px">'
            f'<div style="font-size:44px;font-weight:800;text-align:center;line-height:1.15">{E(e["question"])}</div>'
            f'<div style="position:relative;height:24px;border-radius:12px;background:linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8)"><div style="position:absolute;left:84%;top:-28px;width:80px;height:80px;border-radius:50%;background:#fff;box-shadow:0 8px 24px rgba(0,0,0,.3);display:flex;align-items:center;justify-content:center"><img src="{LOGO}" style="width:56px;height:56px;border-radius:14px"></div></div>'
            f'<div style="display:flex;justify-content:space-between;font-size:30px;font-weight:700;opacity:.7"><span>{E(e["left"])}</span><span>{E(e["right"])}</span></div></div>')

# 13 social thought card: name, handle, quote
def thought(e, p, W):
    return (f'<div style="width:{W}px;align-self:center;padding:46px 50px;border-radius:44px;background:{"#fff" if not p["dark"] else "#0F0F1A"};color:{"#111" if not p["dark"] else "#fff"};border:2px solid {p["line"]};box-shadow:0 30px 80px rgba(0,0,0,.3);display:flex;flex-direction:column;gap:30px">'
            f'<div style="display:flex;align-items:center;gap:22px"><div style="width:90px;height:90px;border-radius:50%;background:linear-gradient(135deg,#FFD166,#FF2DA8)"></div><div><div style="font-size:36px;font-weight:800">{E(e["name"])}</div><div style="font-size:28px;opacity:.6">{E(e["handle"])}</div></div></div>'
            f'<div style="font-size:52px;font-weight:600;line-height:1.25;letter-spacing:-0.01em">{E(e["quote"]).replace("&lt;i&gt;", '<span style="background:linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8);-webkit-background-clip:text;background-clip:text;color:transparent">').replace("&lt;/i&gt;", "</span>")}</div>'
            f'<div style="display:flex;gap:60px;opacity:.55">' + "".join(f'<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="{d}"/></svg>' for d in ["M21 12a8 8 0 0 1-12 7l-5 1 1-4a8 8 0 1 1 16-4z", "M17 2l4 4-4 4M3 12V9a3 3 0 0 1 3-3h15M7 22l-4-4 4-4M21 12v3a3 3 0 0 1-3 3H3", "M12 21s-8-5-8-11a4.5 4.5 0 0 1 8-3 4.5 4.5 0 0 1 8 3c0 6-8 11-8 11z"]) + '</div></div>')

# 14 countdown: steps [3 short lines]
def countdown(e, p, W):
    st = "".join(f'<div style="display:flex;align-items:center;gap:36px"><div style="flex:none;width:150px;height:150px;border-radius:40px;background:{["linear-gradient(135deg,#22D3FF,#5B8CFF)","linear-gradient(135deg,#8B3DFF,#C04BFF)","linear-gradient(135deg,#FF2DA8,#FF6B8A)"][i]};display:flex;align-items:center;justify-content:center;font-size:96px;font-weight:900;color:#fff">{3-i}</div><div style="font-size:52px;font-weight:700;line-height:1.15">{E(t)}</div></div>' for i, t in enumerate(e["steps"]))
    return f'<div style="width:{W}px;align-self:center;display:flex;flex-direction:column;gap:34px">{st}</div>'

# 15 weather forecast widget: place, now [icon, condition], days [[day, icon, text] x3, last is the EVENTUN fix]
#    icons: sun, cloud, rain, storm, snow
def wx_icon(kind, s):
    sun = f'<circle cx="12" cy="12" r="5" fill="#FFB800"/>' + "".join(f'<path d="M{12+7.5*c:.1f} {12+7.5*d:.1f}L{12+10*c:.1f} {12+10*d:.1f}" stroke="#FFB800" stroke-width="2" stroke-linecap="round"/>' for c, d in [(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7)])
    cloud = '<path d="M7 18h10.5a4 4 0 0 0 .4-8 5.5 5.5 0 0 0-10.6 1.2A3.4 3.4 0 0 0 7 18z" fill="#fff"/>'
    dark = '<path d="M7 15h10.5a4 4 0 0 0 .4-8 5.5 5.5 0 0 0-10.6 1.2A3.4 3.4 0 0 0 7 15z" fill="#C9D3EA"/>'
    drops = "".join(f'<path d="M{x} 17.5l-1 3" stroke="#7FE0FF" stroke-width="2.4" stroke-linecap="round"/>' for x in (9, 13, 17))
    bolt = '<path d="M13 14l-3 5h3l-1.5 4 4.5-6h-3l1.5-3z" fill="#FFD166"/>'
    flakes = "".join(f'<circle cx="{x}" cy="{y}" r="1.2" fill="#fff"/>' for x, y in [(9, 18.5), (13, 20.5), (17, 18.5), (11, 22.5), (15, 22.5)])
    body = dict(sun=sun, cloud=f'<g transform="translate(-3 -4) scale(.6)">{sun}</g>' + cloud, rain=dark + drops, storm=dark + bolt, snow=dark + flakes)[kind]
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24">{body}</svg>'

def forecast(e, p, W):
    ic, cond = e["now"]
    rows = "".join(
        f'<div style="display:flex;align-items:center;gap:26px;padding:22px 28px;border-radius:30px;'
        f'{"background:linear-gradient(90deg,#FFD166,#FF9F43);color:#2A1300;box-shadow:0 14px 36px rgba(255,159,67,.45)" if i == len(e["days"]) - 1 else "background:rgba(255,255,255,.16)"}">'
        f'<div style="flex:none;width:100px;font-size:32px;font-weight:800;letter-spacing:3px">{E(d)}</div>'
        f'<div style="flex:none;width:104px;height:104px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:{"#fff" if i == len(e["days"]) - 1 else "rgba(15,40,130,.35)"}">{wx_icon(k, 80)}</div>'
        f'<div style="font-size:36px;font-weight:700;line-height:1.15">{E(t)}</div></div>'
        for i, (d, k, t) in enumerate(e["days"]))
    return (f'<div style="width:{W}px;align-self:center;padding:44px 44px 40px;border-radius:52px;background:linear-gradient(165deg,#2F6BFF 0%,#4FA3FF 55%,#8FD3FF 100%);color:#fff;'
            f'box-shadow:0 30px 80px rgba(0,0,0,.35);display:flex;flex-direction:column;gap:22px;position:relative;overflow:hidden">'
            + A("right:-60px;top:-60px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.35),rgba(255,255,255,0) 70%)")
            + f'<div style="display:flex;align-items:center;gap:14px;font-size:30px;font-weight:700;opacity:.9"><svg width="30" height="30" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>{E(e["place"])}</div>'
            f'<div style="display:flex;align-items:center;gap:24px;padding-bottom:10px">{wx_icon(ic, 170)}<div style="font-size:50px;font-weight:800;line-height:1.08;letter-spacing:-0.01em">{E(cond)}</div></div>'
            f'{rows}</div>')

# 16 advent calendar: day (door that is open), surprise (text behind the open door, EVENTUN fix, <i> = marker), optional rows (3|4), label
def advent(e, p, W):
    import random
    day = int(e.get("day", 18)); rows = int(e.get("rows", 3)); cols = 5; gap = 16
    cw = (W - gap * (cols - 1)) // cols; ch = int(cw * 1.1)
    n_small = cols * rows - 4
    rnd = random.Random(day * 7 + rows)
    nums = rnd.sample([d for d in range(1, 25) if d != day], n_small)
    fills = ["#B3122E", "#17603A", "#D9A520", "#1E3A8A", "#7A1F5C", "#0F5257"]
    pop = p.get("look") == "pop"
    bd = "4px solid #111" if pop else "3px solid rgba(255,255,255,.22)"
    deco = ["✶", "❄", "★", "✦", "❅", ""]
    cells = ""
    for i, d in enumerate(nums):
        f = fills[(i * 5 + d) % len(fills)]
        cells += (f'<div style="width:{cw}px;height:{ch}px;border-radius:18px;background:{f};border:{bd};position:relative;overflow:hidden;'
                  f'box-shadow:inset 0 0 0 6px rgba(255,255,255,.08),0 10px 22px rgba(0,0,0,.22);display:flex;align-items:center;justify-content:center">'
                  f'<div style="position:absolute;left:0;right:0;top:50%;height:10px;margin-top:-5px;background:rgba(255,215,120,.55)"></div>'
                  f'<div style="position:absolute;top:0;bottom:0;left:50%;width:10px;margin-left:-5px;background:rgba(255,215,120,.55)"></div>'
                  f'<div style="position:relative;width:{int(cw*.62)}px;height:{int(cw*.62)}px;border-radius:50%;background:rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;'
                  f'font-family:{p.get("hfont","Inter Display")};font-size:{int(cw*.36)}px;font-weight:800;color:#FFF3D6">{d}</div>'
                  f'<div style="position:absolute;right:8px;top:4px;font-size:22px;color:rgba(255,243,214,.8)">{deco[(i+d) % 6]}</div></div>')
    bw, bh = cw * 2 + gap, ch * 2 + gap
    sur = E(e["surprise"]).replace("&lt;i&gt;", '<span style="background:#FFD166;color:#1a1a1a;padding:0 .12em;border-radius:6px;-webkit-box-decoration-break:clone;box-decoration-break:clone">').replace("&lt;/i&gt;", "</span>")
    fs = 44 if len(e["surprise"]) < 34 else 38 if len(e["surprise"]) < 52 else 33
    big = (f'<div style="grid-column:2 / span 2;grid-row:1 / span 2;width:{bw}px;height:{bh}px;position:relative;z-index:2">'
           f'<div style="position:absolute;inset:0;border-radius:20px;background:radial-gradient(circle at 50% 35%,#FFFBEF 0%,#FBE7B8 100%);border:{"5px solid #111" if pop else "5px solid #D9A520"};'
           f'box-shadow:inset 0 10px 30px rgba(120,70,0,.25),0 0 50px rgba(255,209,102,.55);padding:26px 26px 22px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;color:#1a1a1a;text-align:center">'
           f'<div style="font-size:22px;font-weight:800;letter-spacing:5px;color:#B3122E">{E(e.get("label", f"TÜRCHEN {day}"))}</div>'
           f'<img src="{LOGO}" style="width:{int(bw*.2)}px;height:{int(bw*.2)}px;border-radius:22px;box-shadow:0 8px 20px rgba(0,0,0,.25)">'
           f'<div style="font-size:{fs}px;font-weight:800;line-height:1.16;letter-spacing:-0.01em">{sur}</div></div>'
           f'<div style="position:absolute;left:{-int(bw*.5)+4}px;top:0;width:{int(bw*.5)}px;height:{bh}px;transform-origin:right center;transform:perspective(700px) rotateY(-58deg);'
           f'border-radius:18px;background:#B3122E;border:{"5px solid #111" if pop else "3px solid rgba(255,255,255,.35)"};box-shadow:12px 0 30px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center">'
           f'<div style="font-family:{p.get("hfont","Inter Display")};font-size:{int(cw*.6)}px;font-weight:900;color:#FFF3D6">{day}</div></div></div>')
    small = cells
    # insert the big door at grid position (col 2-3, row 1-2) via CSS grid placement
    return (f'<div style="width:{W}px;align-self:center;display:grid;grid-template-columns:repeat({cols},{cw}px);grid-auto-rows:{ch}px;gap:{gap}px;grid-auto-flow:dense">'
            f'{big}{small}</div>')

# ---------------------------------------------------------------- minimal-text visuals (emoji storytelling)
EMO = "'Noto Color Emoji'"

def tile_style(p):
    L = p.get("look", "glow")
    if L == "pop": return "background:#fff;border:6px solid #111;box-shadow:10px 10px 0 #111;border-radius:36px"
    if L == "paper": return "background:#fff;border-radius:22px;box-shadow:0 16px 30px rgba(80,50,20,.22)"
    if L == "poster": return "background:rgba(255,255,255,.12);border:4px solid rgba(255,255,255,.8)"
    if L == "magazine": return "background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.35);border-radius:50%"
    if L == "split": return "background:#fff;border-radius:40px;box-shadow:0 20px 40px rgba(0,0,0,.18)"
    return "background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.2);border-radius:44px"

def tile(content, p, size, extra=""):
    """Square tile with one emoji, or the EVENTUN logo when content == 'EVENTUN'."""
    inner = (f'<img src="{LOGO}" style="width:{int(size*.7)}px;height:{int(size*.7)}px;border-radius:{int(size*.16)}px">' if content == "EVENTUN"
             else f'<span style="font-family:{EMO};font-size:{int(size*.56)}px;line-height:1">{E(content)}</span>')
    return f'<div style="flex:none;width:{size}px;height:{size}px;display:flex;align-items:center;justify-content:center;{tile_style(p)};{extra}">{inner}</div>'

def op(sym, p, size, extra=""):
    return f'<div style="flex:none;font-size:{size}px;font-weight:900;line-height:1;color:{p["acc"]};{extra}">{sym}</div>'

def eq_row(parts, result, p, W, anim_fn=None, t0=0.0):
    n = len(parts) + 1; ops = n - 1
    size = int(min(230, (W - ops * 96) / n))
    out, t = [], t0
    for i, x in enumerate(parts):
        if i: out.append(op("+", p, int(size * .5), anim_fn("pop", t - .1) if anim_fn else ""))
        out.append(tile(x, p, size, anim_fn("pop", t) if anim_fn else "")); t += .35
    out.append(op("=", p, int(size * .5), anim_fn("pop", t) if anim_fn else ""))
    out.append(tile(result, p, size, (anim_fn("slam", t + .25, .5, "cubic-bezier(.2,.8,.3,1)") if anim_fn else "") + ";transform:rotate(-4deg)"))
    return f'<div style="display:flex;align-items:center;justify-content:center;gap:24px;width:100%">{"".join(out)}</div>', t + .75

# emoji equation: parts ["🍷","🥞","👯"], result "🤯", optional fix ["EVENTUN","😌"] (second row: EVENTUN = 😌)
def equation(e, p, W):
    row, _ = eq_row(e["parts"], e["result"], p, W)
    fix = ""
    if e.get("fix"):
        fix, _ = eq_row(e["fix"][:-1], e["fix"][-1], p, int(W * .72))
    return f'<div style="display:flex;flex-direction:column;gap:46px;width:{W}px;align-self:center;align-items:center">{row}{fix}</div>'

# one giant emoji hero with a glow disc; optional tiny sticker label (≤ 2 words)
def emoji(e, p, W):
    size = int(min(W, 640) * .62)
    lab = (f'<div style="position:absolute;right:-10px;bottom:20px;padding:14px 26px;border-radius:16px;background:{p["btn"]};color:{p["btnfg"]};font-size:40px;font-weight:800;transform:rotate(-6deg);box-shadow:0 12px 30px rgba(0,0,0,.3)">{E(e["label"])}</div>'
           if e.get("label") else "")
    return (f'<div style="position:relative;align-self:center;width:{int(size*1.35)}px;height:{int(size*1.25)}px;display:flex;align-items:center;justify-content:center">'
            f'<div style="position:absolute;inset:6%;border-radius:50%;background:radial-gradient(circle,{p["acc"]} 0%,rgba(0,0,0,0) 68%);opacity:.45"></div>'
            f'<div style="position:relative;font-family:{EMO};font-size:{size}px;line-height:1;filter:drop-shadow(0 30px 40px rgba(0,0,0,.35));transform:rotate(-6deg)">{E(e["emoji"])}</div>{lab}</div>')

# before / after: before ["😵‍💫","Zettelchaos"], after ["😌","Alles klar"], labels optional
def beforeafter(e, p, W):
    la, lb = e.get("labels", ["VORHER", "MIT EVENTUN"])
    big = W >= 860
    def card(lbl, em, word, good):
        bg = p["btn"] if good else card_bg(p)
        fg = p["btnfg"] if good else (p["fg"] if p["dark"] else "#16131F")
        return (f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:22px;padding:40px 20px 44px;border-radius:36px;background:{bg};color:{fg};'
                f'{"transform:rotate(1.5deg);box-shadow:0 24px 60px rgba(0,0,0,.3)" if good else "transform:rotate(-1.5deg);opacity:.92"}">'
                f'<div style="font-size:28px;font-weight:800;letter-spacing:5px;opacity:.8">{E(lbl)}</div>'
                f'<div style="font-family:{EMO};font-size:{230 if big else 170}px;line-height:1">{E(em)}</div>'
                f'<div style="font-size:{54 if big else 46}px;font-weight:800;text-align:center;line-height:1.1">{E(word)}</div></div>')
    return (f'<div style="display:flex;gap:30px;width:{W}px;align-self:center">'
            + card(la, e["before"][0], e["before"][1], False) + card(lb, e["after"][0], e["after"][1], True) + '</div>')

SCENES = dict(nutrition=nutrition, boarding=boarding, player=player, search=search, pizza=pizza, scoreboard=scoreboard, sticky=sticky,
              horoscope=horoscope, quiz=quiz, tripmap=tripmap, week=week, slider=slider, thought=thought, countdown=countdown,
              forecast=forecast, advent=advent, equation=equation, emoji=emoji, beforeafter=beforeafter)

def build_scene(kind, e):
    import looks
    p = looks.palette(e.get("look", "glow"), e.get("palette", "neon"))
    W = 860 if kind == "post" else 888
    if p["look"] != "glow":
        W = 840 if kind == "post" else 860
        return looks.frame(kind, p, SCENES[e["template"]](e, p, W), e, hlfn=hl, fs_for=fs_for, kicker=kicker)
    return frame(kind, p, SCENES[e["template"]](e, p, W), e)
