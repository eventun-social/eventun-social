#!/usr/bin/env python3
"""Text variety check for one plan entry against the previous days.

  python3 tools/textcheck.py N            (checks plan[N] against plan[N-21 .. N-1])

Reports
  - REPEATED PHRASES: any 3-word sequence in plan[N] (headlines, lines, scene texts, cover, bar, caption hook)
    that already appeared in the previous 21 entries  -> must be rewritten (exit code 1)
  - OVERUSED WORDS: words (5+ letters) of plan[N] that appear in 3 or more of the last 7 entries -> replace with fresh wording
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

def main():
    n = int(sys.argv[1])
    plan = json.load(open(os.path.join(ROOT, "content", "plan.json")))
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
    if not rep and not over: print("OK: all texts fresh")
    sys.exit(1 if rep else 0)

if __name__ == "__main__":
    main()
