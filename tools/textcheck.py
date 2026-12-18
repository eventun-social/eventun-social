#!/usr/bin/env python3
"""Text variety check for one plan entry against the previous days.

  python3 tools/textcheck.py N            (checks plan[N] against plan[N-21 .. N-1])

Reports
  - REPEATED PHRASES: any 3-word sequence in plan[N] (headlines, lines, scene texts, cover, bar, caption hook)
    that already appeared in the previous 21 entries  -> must be rewritten (exit code 1)
  - OVERUSED WORDS: words (5+ letters) of plan[N] that appear in 3 or more of the last 7 entries -> replace with fresh wording
  - TOO MUCH TEXT: visible words per piece above the limits (post 10, story 12, reel scene 8, cover 10, chat 14 / 3 bubbles) -> exit code 1
Brand words (EVENTUN, eventun.de), the motto and hashtags are ignored.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IGNORE = {"eventun", "eventunde", "tune", "your", "events", "balance", "life", "link", "bio", "der", "die", "das", "und", "mit", "ein", "eine", "ist",
          "nicht", "auch", "wenn", "dann", "noch", "schon", "alle", "jeder", "jede", "dein", "deine", "deiner", "deinen", "einen", "einem", "einer", "werden", "wird"}
SKIP_KEYS = {"palette", "look", "template", "type", "music", "season", "dur", "emoji", "badge", "transitions"}

def texts(obj, out, key=""):
    if isinstance(obj, str):
        if key in SKIP_KEYS: return
        if key == "caption":
            body = obj.split("—")[0]  # drop signature + hashtags
            body = re.sub(r"#\w+", "", body)
            out.append(body)
        else:
            out.append(obj)
    elif isinstance(obj, list):
        for x in obj: texts(x, out, key)
    elif isinstance(obj, dict):
        for k, v in obj.items(): texts(v, out, k)

def words(s):
    s = re.sub(r"<[^>]+>", " ", s).lower().replace("eventun.de", "eventun")
    return [w for w in re.findall(r"[a-zäöüß0-9€%]+", s)]

def grams(ws, n=3):
    return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1) if not all(w in IGNORE for w in ws[i:i + n])}

def entry_words(e):
    t = []; texts(e, t); return [words(x) for x in t]

# visible-text limits (marketing: one message, readable in ~3 seconds)
LIMITS = {"post": 10, "story": 12, "story2": 12}
SCENE_LIMIT = 8; SCENE_LIMITS = {"cover": 10, "chat": 14, "cta": 8, "app": 12}
NOT_VISIBLE = SKIP_KEYS | {"caption", "alt", "parts", "result", "fix", "music", "label_color", "beat", "size", "gap", "align"}

def visible_words(obj, key=""):
    if isinstance(obj, str):
        if key in NOT_VISIBLE: return 0
        return len([w for w in words(obj) if re.search(r"[a-zäöüß0-9]", w)])
    if isinstance(obj, list): return sum(visible_words(x, key) for x in obj)
    if isinstance(obj, dict): return sum(visible_words(v, k) for k, v in obj.items())
    return 0

def length_check(e):
    errs = []
    for k, lim in LIMITS.items():
        if k in e:
            c = visible_words(e[k])
            if c > lim: errs.append(f"{k}: {c} words on the image (max {lim})")
    for i, sc in enumerate((e.get("reel") or {}).get("scenes", [])):
        lim = SCENE_LIMITS.get(sc.get("type"), SCENE_LIMIT); c = visible_words(sc)
        if c > lim: errs.append(f"reel scene {i} ({sc.get('type')}): {c} words (max {lim})")
        if sc.get("type") == "chat" and len(sc.get("bubbles", [])) > 3: errs.append(f"reel scene {i} (chat): {len(sc['bubbles'])} bubbles (max 3)")
    return errs

def main():
    n = int(sys.argv[1])
    plan = json.load(open(os.path.join(ROOT, "content", "plan.json")))
    too_much = length_check(plan[n])
    cur = entry_words(plan[n])
    prev = [entry_words(plan[i]) for i in range(max(0, n - 21), n)]
    seen = set()
    for e in prev:
        for ws in e: seen |= grams(ws)
    rep = set()
    for ws in cur: rep |= grams(ws) & seen
    recent = [set(w for ws in entry_words(plan[i]) for w in ws) for i in range(max(0, n - 7), n)]
    curw = set(w for ws in cur for w in ws if len(w) >= 5 and w not in IGNORE)
    over = sorted(w for w in curw if sum(w in r for r in recent) >= 3)
    if rep: print("REPEATED PHRASES (rewrite):", "; ".join(sorted(rep)))
    if over: print("OVERUSED WORDS (replace if possible):", ", ".join(over))
    if too_much: print("TOO MUCH TEXT (cut to the essence, move details into the caption):\n  " + "\n  ".join(too_much))
    if not rep and not over and not too_much: print("OK: all texts fresh and short")
    sys.exit(1 if (rep or too_much) else 0)

if __name__ == "__main__":
    main()
