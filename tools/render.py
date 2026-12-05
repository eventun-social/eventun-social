#!/usr/bin/env python3
"""EVENTUN social image renderer.
Usage:
  render.py post  --style 0|1|2 --text "Line one. <i>Highlight.</i>" --out file.png
  render.py story --style ring|phone|ticket|arch|glass --lines "Line 1|Line 2|*Highlight*" --out file.png
In --lines, wrap the highlighted line in *stars*.
"""
import argparse, html, os, tempfile
from playwright.sync_api import sync_playwright

FONT = "'Inter Display','Inter',sans-serif"
G = "background:linear-gradient(90deg,#22D3FF,#B26BFF 55%,#FF2DA8);-webkit-background-clip:text;background-clip:text;color:transparent"
GB = "linear-gradient(90deg,#22D3FF,#8B3DFF,#FF2DA8)"
ARROW = '<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def A(s, c=""): return f'<div style="position:absolute;{s}">{c}</div>'
def R(s, c=""): return f'<div style="position:relative;{s}">{c}</div>'
def orb(l, t, c, o, s): return A(f"left:{l}px;top:{t}px;width:{s}px;height:{s}px;border-radius:50%;background:radial-gradient(circle,{c} 0%,rgba(0,0,0,0) 68%);opacity:{o}")
def page(w, h, inner): return f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0}}*{{-webkit-font-smoothing:antialiased}}</style></head><body><div style="width:{w}px;height:{h}px;position:relative;overflow:hidden;font-family:{FONT}">{inner}</div></body></html>'

# ---------- FEED POSTS (1080x1350), 3 column looks ----------
POST_STYLES = [
 dict(bg="background:#06141B;color:#fff", fg="#fff", bar="#C6FF3D", ac="color:#C6FF3D",
  deco=A("inset:0;background-image:radial-gradient(rgba(198,255,61,.5) 2.5px,transparent 3px);background-size:54px 54px;opacity:.35")
   + A("top:-260px;right:-260px;width:820px;height:820px;border-radius:50%;background:radial-gradient(circle,#2EF2C0 0%,rgba(0,0,0,0) 68%);opacity:.45")
   + A("bottom:-300px;left:-280px;width:860px;height:860px;border-radius:50%;background:radial-gradient(circle,#C6FF3D 0%,rgba(0,0,0,0) 68%);opacity:.25")
   + A("right:120px;top:150px;width:96px;height:96px;border-radius:50%;background:#C6FF3D;box-shadow:0 0 60px #C6FF3D")),
 dict(bg="background:linear-gradient(170deg,#FFB347 0%,#FF6B4A 45%,#E0256B 100%);color:#fff", fg="#fff", bar="#fff", ac="color:#2A0A3D",
  deco=A("top:-180px;right:-160px;width:620px;height:620px;border-radius:50%;background:radial-gradient(circle,#FFE680 0%,#FFC94D 40%,rgba(255,201,77,0) 70%);opacity:.95")
   + "".join(A(f"left:0;right:0;bottom:{b}px;height:{h}px;background:#fff;opacity:{o}") for b, h, o in [(270, 8, .28), (310, 6, .18), (345, 4, .12)])),
 dict(bg="background:#FFF4E2;color:#14123A", fg="#14123A", bar="#5B3DF5", ac="color:#5B3DF5",
  deco=A("right:-110px;top:-110px;width:420px;height:420px;border-radius:50%;background:#5B3DF5")
   + A("right:250px;top:110px;width:150px;height:150px;border-radius:0 0 0 150px;background:#FF5E7E")
   + A("right:90px;top:340px;width:120px;height:120px;border-radius:28px;background:#FFC23D;transform:rotate(14deg)")
   + A("left:-140px;bottom:-160px;width:420px;height:420px;border-radius:50%;border:34px solid #14123A;opacity:.08")),
]

def post_html(style, text):
    g = POST_STYLES[style]
    plain = text.replace("<i>", "").replace("</i>", "")
    n = len(plain); fs = 128 if n <= 26 else 112 if n <= 40 else 100
    ht = text.replace("<i>", f'<span style="{g["ac"]}">').replace("</i>", "</span>")
    fr = A(f'top:44px;left:44px;right:44px;bottom:44px;border:2px solid {g["fg"]};border-radius:44px;opacity:.3')
    wm = A(f'left:0;right:0;bottom:92px;text-align:center;font-size:44px;font-weight:700;letter-spacing:16px;color:{g["fg"]}', "EVENTUN")
    body = (f'<div style="width:1080px;height:1350px;box-sizing:border-box;padding:140px 120px 200px;position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:center;gap:44px;{g["bg"]}">'
            + g["deco"] + fr + wm + R(f'width:120px;height:10px;border-radius:6px;background:{g["bar"]}')
            + R(f"font-size:{fs}px;font-weight:700;line-height:1.05;letter-spacing:-3px", ht) + "</div>")
    return page(1080, 1350, body)

# ---------- STORIES (1080x1920), 5 looks ----------
def pill(bg=GB, fg="#fff"):
    return f'<div style="position:relative;flex:none;display:inline-flex;align-items:center;gap:20px;height:112px;padding:0 52px;box-sizing:border-box;border-radius:999px;background:{bg};color:{fg};font-size:44px;font-weight:700;white-space:nowrap">eventun.de{ARROW}</div>'
WM = '<div style="position:relative;flex:none;font-size:42px;font-weight:700;letter-spacing:18px;padding-left:18px;line-height:1;color:#fff">EVENTUN</div>'

def lines_html(lines, hl_style=G):
    out = []
    for l in lines:
        l = html.escape(l)
        if l.startswith("*") and l.endswith("*"):
            out.append(f'<span style="{hl_style}">{l[1:-1]}</span>')
        else:
            out.append(l)
    return "<br>".join(out)

def fit(lines, width, maxfs):
    longest = max(len(l.strip("*")) for l in lines)
    return int(min(maxfs, width / (0.56 * longest)))

def head(lines, width, maxfs, align="center", color="#fff", hl=G):
    fs = fit(lines, width, maxfs)
    return f'<div style="position:relative;flex:none;width:100%;font-size:{fs}px;font-weight:700;line-height:1.04;letter-spacing:-3px;text-align:{align};color:{color}">{lines_html(lines, hl)}</div>'

def frame(bg, inner):
    return f'<div style="width:1080px;height:1920px;box-sizing:border-box;padding:220px 96px 250px;position:relative;overflow:hidden;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:space-between;{bg}">{inner}</div>'

def block(*x, gap=52, align="center"):
    return R(f"flex:none;width:100%;display:flex;flex-direction:column;align-items:{align};gap:{gap}px", "".join(x))

def story_ring(lines, badge="50/50"):
    ring = ('<svg width="700" height="700" viewBox="0 0 700 700" style="position:relative;display:block"><defs><linearGradient id="r" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22D3FF"/><stop offset=".5" stop-color="#8B3DFF"/><stop offset="1" stop-color="#FF2DA8"/></linearGradient><filter id="b" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="20"/></filter></defs>'
            '<circle cx="350" cy="350" r="290" fill="none" stroke="url(#r)" stroke-width="36" filter="url(#b)"/><circle cx="350" cy="350" r="290" fill="none" stroke="url(#r)" stroke-width="14"/><circle cx="350" cy="350" r="222" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="2"/></svg>')
    rw = R("flex:none;width:700px;height:700px", ring + A("inset:0;display:flex;align-items:center;justify-content:center;font-size:136px;font-weight:700;letter-spacing:-4px", html.escape(badge)))
    return frame("background:#05022E", orb(-300, 1000, "#FF2DA8", .45, 1000) + orb(400, -200, "#22D3FF", .4, 900) + rw + block(head(lines, 888, 110), pill()) + WM)

def story_phone(lines):
    def row(av, c, name, amt, ac): return f'<div style="display:flex;align-items:center;gap:20px;padding:20px 24px;border-radius:26px;background:rgba(255,255,255,.07)"><div style="flex:none;width:60px;height:60px;border-radius:50%;background:{c};display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:700">{av}</div><div style="flex:1;font-size:30px">{name}</div><div style="font-size:30px;font-weight:700;color:{ac}">{amt}</div></div>'
    phone = R("flex:none;width:520px;height:760px;border-radius:68px;background:#0B0740;border:10px solid #2A2580;box-shadow:0 0 80px rgba(139,61,255,.55);box-sizing:border-box;padding:56px 32px;display:flex;flex-direction:column;gap:18px;transform:rotate(-5deg)",
              '<div style="width:130px;height:14px;border-radius:7px;background:#2A2580;align-self:center;margin-bottom:22px"></div><div style="font-size:26px;letter-spacing:5px;opacity:.6;margin-bottom:6px">WEEKEND TRIP · EXAMPLE</div>'
              + row("A", "linear-gradient(135deg,#22D3FF,#1E5BFF)", "Groceries", "42 €", "#7FE9FF") + row("M", "linear-gradient(135deg,#B26BFF,#8B3DFF)", "Gas", "60 €", "#D5B8FF")
              + row("S", "linear-gradient(135deg,#FF2DA8,#FF7AC4)", "Dinner", "85 €", "#FF9BD3") + row("J", "linear-gradient(135deg,#22D3FF,#8B3DFF)", "Tickets", "120 €", "#7FE9FF"))
    return frame("background:linear-gradient(180deg,#05022E 0%,#1A0A6B 100%)", orb(-260, 100, "#22D3FF", .45, 900) + orb(500, 700, "#FF2DA8", .45, 900) + phone + block(head(lines, 888, 108), pill()) + WM)

def story_ticket(lines):
    bar = "".join(f'<div style="width:{w}px;height:84px;background:#fff;opacity:.85"></div>' for w in [6, 12, 4, 10, 6, 14, 4, 8])
    t = R("flex:none;width:888px;height:1180px",
          R("width:888px;height:1180px;border-radius:56px;background:linear-gradient(165deg,#1E5BFF 0%,#7A2BFF 55%,#FF2DA8 100%);box-shadow:0 40px 100px rgba(255,45,168,.35);overflow:hidden;box-sizing:border-box;display:flex;flex-direction:column",
            R("flex:none;height:840px;box-sizing:border-box;padding:80px 72px;display:flex;flex-direction:column;justify-content:space-between",
              '<div style="display:flex;justify-content:space-between;font-size:30px;font-weight:700;letter-spacing:6px;opacity:.85"><span>ADMIT ALL</span><span>EVENTUN</span></div>'
              + head(lines, 744, 128, "left", "#fff", "color:#05022E"))
            + R("flex:none;height:0;border-top:5px dashed rgba(255,255,255,.55);margin:0 72px")
            + R("flex:1;box-sizing:border-box;padding:0 72px;display:flex;justify-content:space-between;align-items:center", pill("#fff", "#2A0A6B") + f'<div style="display:flex;gap:8px;align-items:center">{bar}</div>'))
          + A("left:-40px;top:800px;width:80px;height:80px;border-radius:50%;background:#05022E") + A("right:-40px;top:800px;width:80px;height:80px;border-radius:50%;background:#05022E"))
    return frame("background:#05022E", orb(-300, -200, "#22D3FF", .4, 900) + orb(400, 1300, "#FF2DA8", .4, 900) + t + WM)

def story_arch(lines):
    conf = "".join(A(f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c};transform:rotate({r}deg);border-radius:6px") for x, y, w, h, c, r in [(90, 110, 56, 20, "#fff", 25), (540, 190, 20, 56, "#fff", -30), (180, 330, 20, 54, "#FFD6F0", 40), (470, 420, 56, 20, "#fff", -20), (110, 510, 50, 18, "#E0FAFF", 30), (560, 560, 18, 50, "#FFD6F0", -40), (320, 150, 16, 46, "#fff", 10)])
    arch = R("flex:none;width:680px;height:720px;border-radius:340px 340px 44px 44px;background:linear-gradient(180deg,#22D3FF 0%,#8B3DFF 55%,#FF2DA8 100%);overflow:hidden;box-shadow:0 0 90px rgba(139,61,255,.55);border:3px solid rgba(255,255,255,.5);box-sizing:border-box",
             A("left:110px;top:90px;width:460px;height:460px;border-radius:50%;background:radial-gradient(circle,#fff 0%,rgba(255,255,255,0) 65%);opacity:.45") + conf)
    return frame("background:#05022E", orb(-300, 1100, "#FF2DA8", .4, 900) + orb(400, -200, "#22D3FF", .35, 900) + arch + block(head(lines, 888, 108), pill(), gap=48) + WM)

def story_glass(lines):
    star = '<svg width="34" height="34" viewBox="0 0 24 24"><path d="M12 2l2.4 7.6L22 12l-7.6 2.4L12 22l-2.4-7.6L2 12l7.6-2.4z" fill="#fff"/></svg>'
    card = R("flex:1;width:100%;margin:0 0 60px;border-radius:64px;background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.22);box-sizing:border-box;padding:72px;display:flex;flex-direction:column;justify-content:space-between",
             f'<div style="display:flex;align-items:center;justify-content:space-between"><div style="font-size:40px;font-weight:700;letter-spacing:10px">EVENTUN</div>{star}</div>'
             + block('<div style="width:120px;height:10px;border-radius:6px;background:linear-gradient(90deg,#22D3FF,#FF2DA8)"></div>', head(lines, 744, 140, "left"), '<div>' + pill() + '</div>', gap=56, align="flex-start"))
    return frame("background:#05022E", orb(-260, 120, "#22D3FF", .55, 900) + orb(560, 1180, "#FF2DA8", .55, 960) + orb(250, 800, "#8B3DFF", .35, 700) + card)

STORIES = dict(ring=story_ring, phone=story_phone, ticket=story_ticket, arch=story_arch, glass=story_glass)

def render(html_str, w, h, out):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(html_str); p = f.name
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.goto("file://" + p); pg.wait_for_timeout(300)
        pg.screenshot(path=out, clip={"x": 0, "y": 0, "width": w, "height": h}, type="png"); b.close()
    os.unlink(p)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["post", "story"])
    ap.add_argument("--style", required=True)
    ap.add_argument("--text"); ap.add_argument("--lines"); ap.add_argument("--badge", default="50/50")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.kind == "post":
        render(post_html(int(a.style), a.text), 1080, 1350, a.out)
    else:
        lines = a.lines.split("|")
        fn = STORIES[a.style]
        h = fn(lines, a.badge) if a.style == "ring" else fn(lines)
        render(page(1080, 1920, h), 1080, 1920, a.out)
    print(a.out)
