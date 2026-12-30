#!/usr/bin/env python3
"""The daily cartoon with the EVENTUN avatars (since 2026-12-31): one file, content/daily/DATE.json. How to write it: HUMOR.md, structure: README "Day file".

  python3 tools/episode.py check DATE         -> exit 1 with a list of everything that has to change
  python3 tools/episode.py expand DATE [OUT]  -> folge.json for the 03:30 step: fixed bodies, style, castle and voices filled in from content/cast.json
  python3 tools/episode.py placeholder DATE   -> stories/DATE-platzhalter.mp4 (6 s), only to create the three drafts in Buffer
  python3 tools/episode.py md DATE            -> content/daily/DATE.md, readable
  python3 tools/episode.py log DATE [status]  -> adds/updates DATE in content/content_history.json (draft | scheduled | failed)
"""
import datetime, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIST = os.path.join(ROOT, "content", "content_history.json")
CAST = json.load(open(os.path.join(ROOT, "content", "cast.json")))
REEL_TIME, STORY_TIMES = "18:00", ["12:15", "20:00"]   # Europe/Berlin; the reel is scheduled at 17:50 in Buffer, which publishes some minutes late
ENGINES = ("todernst", "gegner", "status", "falsche-logik", "bild-luege", "falscher-rahmen", "gestaendnis", "ragebait", "antiklimax", "vier-toene")
ENDINGS = ("answer", "wrong-victim", "door", "too-late", "camera")   # HUMOR.md, "Thirsty until the last second"
TRACKS = ("arabisch", "bayrisch", "chaos", "doku", "epic", "goofy", "knast", "sad", "telenovela", "trend", "tuerkisch")   # own music of the 03:30 step
SOUNDS = ("alufolie", "boing", "boom", "donner", "drama", "engelschor", "fail", "fehler", "feuerzeug", "gasp", "pfft", "sauger", "scratch", "stempel", "whoosh")
YOUTH = ("digga", "ragebait", "peak", "crashout", "schere", "macker", "süper", "cringe", "lost", "safe", "sheesh", "slay", "aura", "bruder")
WORN = ("studien zeigen", "studie zeigt", "quelle: ich", "emotional verletzt")
BANNED = ("markier", "schick das", "schick es", "schickt das", "send this", "leite das", "an die person", "1 tap", "1-tap", "ein tap", "ein klick", "mit einem tipp", "18:30", "halb sieben")
REAL = r"\b(Merz|Klingbeil|Scholz|Söder|Weidel|Chrupalla|Habeck|Baerbock|Lindner|Wagenknecht|Reichinnek|Pistorius|Spahn|Dobrindt|Merkel|Stocker|Kickl|Babler|Trump|Putin|Musk|CDU|CSU|SPD|AfD|FDP|BSW|FPÖ|ÖVP|SPÖ|SVP|die Grünen|die Linke|Deutsche Bahn|ICE|Lidl|Aldi|ALDI|Rewe|REWE|Edeka|Penny|Kaufland|DHL|Amazon|Netflix|PayPal|WhatsApp|TikTok|Spotify|Ikea|IKEA|McDonald|Splitwise)\b"
ONLY = " Only the {} speaks, everybody else keeps the mouth closed; the mouth opens clearly on every word and matches the voice exactly."
QUIET = " Nobody speaks, all mouths stay closed."

def load(date): return json.load(open(os.path.join(ROOT, "content", "daily", date + ".json")))
def history(): return json.load(open(HIST)) if os.path.exists(HIST) else []
def words(s): return re.findall(r"[a-zäöüß0-9]+", re.sub(r"<[^>]+>|\||\[[^\]]*\]", " ", (s or "").lower()))
def seconds(e): return .42 * sum(len(words(l["text"])) for l in e["lines"]) + sum(l.get("pause_after", .08) for l in e["lines"])   # measured on the first episode
def hooks(d): return [d["episode"]["lines"][0]["text"], " ".join(d["episode"]["cover"]["lines"])] + [s["headline"] for s in d["stories"]] + [d["captions"]["reel"]["text"].split("\n")[0]]

def fill(text, date):
    """{Viktor} -> the same vampire, {gate} -> the castle gate (with snow from December to February)."""
    cold = int(date[5:7]) in (12, 1, 2)
    known = {k: "the same " + v["what"] for k, v in CAST["cast"].items()} | {k: v["prompt"] + (v["winter"] if cold else "") for k, v in CAST["sets"].items()}
    def one(m):
        if m[1] not in known: raise SystemExit(f"unknown name in a prompt: {{{m[1]}}}")
        return known[m[1]]
    return re.sub(r"\{(\w+)\}", one, text)

def ascii_(n): return n.replace("ö", "oe").replace("ä", "ae").replace("ü", "ue")   # picture names become file names

def expand(date, out=None):
    d = load(date); e = d["episode"]; cast = {n: CAST["cast"][n] for n in e["cast"]}; speakers = {l["speaker"] for l in e["lines"]}
    images = {ascii_(n): {"avatar": c["avatar"], "prompt": f"Full body of the same {c['what']} as in the reference avatar, {c['body']}; standing relaxed, both arms down, mouth closed, {fill('{' + e['set'] + '}', date)}."} for n, c in cast.items()}
    images |= {k: {"refs": [ascii_(n) for n in v["refs"]], "prompt": fill(v["prompt"], date)} for k, v in e["images"].items()}
    lines = [dict(l, tts=l.get("tts", l["text"]), speed=l.get("speed", 1.12), pause_after=l.get("pause_after", .08), motion=fill(l["motion"], date) + ONLY.format(cast[l["speaker"]]["what"]) if l.get("motion") else "") for l in e["lines"]]
    for a, b in zip(lines, lines[1:]):
        if not b["motion"]: b["clip"] = a.get("clip", a["key"])   # a line under a silent shot continues the clip before it
    f = {"nr": "eventun-" + date, "account": "eventun.de", "slug": e["slug"], "title": e["title"], "topic": d["metadata"]["topic"], "format": "FREE", "style": CAST["style"],
         "characters": {n: {k: cast[n][k] for k in ("voice_id", "voice", "color")} for n in cast if n in speakers}, "images": images, "lines": lines,
         "shots": {k: dict(v, motion=fill(v["motion"], date) + QUIET, seconds=v.get("seconds", 2.1)) for k, v in e["shots"].items()},
         "render": dict(e["render"], music={"track": e["render"]["music"]}), "cover": dict(e["cover"], refs=[ascii_(n) for n in e["cover"]["refs"]], prompt=fill(e["cover"]["prompt"], date)), "ending": dict(e["ending"], follow=lines[-1]["text"]), "stories": d["stories"],
         "caption": d["captions"]["reel"]["text"] + "\n\n" + " ".join(d["captions"]["reel"]["hashtags"])}
    s = json.dumps(f, ensure_ascii=False, indent=1)
    if out: open(out, "w").write(s); print(out)
    else: print(s)

def check_words(d):
    e = d["episode"]; m = d["metadata"]; L = e["lines"]; err = []; n = [len(words(l["text"])) for l in L]; sec = seconds(e)
    if not 58 <= sum(n) <= 76: err.append(f"{sum(n)} spoken words: 58 to 76, the character voices are slow")
    if not 28 <= sec <= 38: err.append(f"about {sec:.0f} s: 28 to 38 (words and pause_after)")
    if not 10 <= len(L) <= 16: err.append(f"{len(L)} lines: 10 to 16")
    for l, k in zip(L, n):
        if not 3 <= k <= 9: err.append(f"line {l['key']}: {k} words, allowed 3 to 9 (one word alone is spoken twice)")
        if re.search(r"\d|[()\[\]*\"„“]|[\U0001F300-\U0001FAFF]", l["text"]): err.append(f"line {l['key']}: no digits, brackets, quotes or emojis in the spoken text")
        if words(l.get("tts", l["text"])) != words(l["text"]): err.append(f"line {l['key']}: tts must have the same words as text, plus [tags]")
        if sum(w.strip(".,!?…-").isupper() and len(w.strip(".,!?…-")) > 1 for w in l["text"].split()) > 2: err.append(f"line {l['key']}: at most 2 words in capitals")
    if n[-1] > 7: err.append("the last line has at most 7 words")
    if sum(len(l["text"]) for l in L) > 500: err.append("more than 500 letters for the voices")
    app = [i for i, l in enumerate(L) for w in words(l["text"]) if w == "eventun"]
    if len(app) != 1 or app[0] < len(L) - 6: err.append("EVENTUN is said exactly once, in the last 6 lines")
    young = [w for l in L for w in words(l["text"]) if w in YOUTH]
    if not 1 <= len(young) <= 3 or len(set(young)) < len(young): err.append(f"youth words {young}: 1 to 3 different ones, each from the character it fits least")
    g = m.get("engines") or []
    if len(set(g)) != 2 or set(g) - set(ENGINES): err.append(f"metadata.engines: two different ones of {', '.join(ENGINES)}")
    for k in ("joke", "quote", "trend"):
        if not m.get(k): err.append(f"metadata.{k} is missing (HUMOR.md, steps)")
    return err

def check_ending(d):
    e = d["episode"]; L = e["lines"]; x = e.get("ending") or {}; err = []
    keys = [l["key"] for l in L]
    if x.get("type") not in ENDINGS: err.append(f"ending.type: one of {', '.join(ENDINGS)}")
    for k in ("question", "question_line", "answer_line", "rewatch", "loop"):
        if not x.get(k): err.append(f"ending.{k} is missing")
    if err: return err
    if x["question_line"] not in keys[:max(1, round(len(L) * .35))]: err.append("ending.question_line: the open question must stand in the first third")
    if x["answer_line"] not in keys[-2:]: err.append("ending.answer_line: the answer comes only in the last two lines")
    stick = [s["text"] for s in e["render"].get("stickers", [])]
    if x["question"].upper() not in [t.upper() for t in stick + [" ".join(e["cover"]["lines"])]]: err.append("ending.question must be readable: as a sticker or as the cover title")
    calm = [i for i, l in enumerate(L) if l.get("hold")]
    if not calm or calm[0] == 0 or L[calm[0] - 1].get("pause_after", 0) < .5: err.append("one line near the end needs \"hold\": true (calm picture) and the line before it pause_after 0.5 or more (dead silence before the punchline)")
    return err

def check_pictures(d):
    e = d["episode"]; L, I, S = e["lines"], e["images"], e["shots"]; err = []; cast = e["cast"]
    for n in cast:
        if n not in CAST["cast"]: err.append(f"unknown character {n}: only the ones in content/cast.json"); continue
        if not os.path.exists(os.path.join(ROOT, CAST["cast"][n]["avatar"])): err.append(f"{n}: {CAST['cast'][n]['avatar']} does not exist yet, take somebody else")
    speakers = {l["speaker"] for l in L}
    if not 2 <= len(speakers) <= 4 or not 3 <= len(cast) <= 7 or speakers - set(cast): err.append(f"{len(speakers)} speakers of {len(cast)} characters: 2 to 4 speak, 3 to 7 appear, everybody is listed in episode.cast")
    if e.get("set") not in CAST["sets"]: err.append(f"episode.set: one of {', '.join(CAST['sets'])}")
    if not 5 <= len(S) <= 9: err.append(f"{len(S)} silent slapstick shots: 5 to 9")
    talk = [l for l in L if l.get("motion")]
    if len(talk) + len(S) > 23: err.append(f"{len(talk)} talking clips and {len(S)} silent shots: together at most 23, the free video quota is small")
    if len(I) > 24: err.append(f"{len(I)} pictures: at most 24")
    for k, v in I.items():
        if not v.get("refs") or set(v["refs"]) - set(cast) or len(v["refs"]) > 3: err.append(f"picture {k}: refs are 1 to 3 names from episode.cast")
        for n in v.get("refs", []):
            if "{" + n + "}" not in v["prompt"]: err.append(f"picture {k}: write {{{n}}} in the prompt")
    used = [c["insert"] for l in L for c in l.get("cuts", []) if c.get("insert")] + [l["then"] for l in L if l.get("then")]
    for l in L:
        if l["image"] not in I: err.append(f"line {l['key']}: picture {l['image']} is missing"); continue
        if l["speaker"] not in I[l["image"]].get("refs", []): err.append(f"line {l['key']}: {l['speaker']} is not in picture {l['image']}")
        if not l.get("motion"):
            b = L[L.index(l) - 1]
            if not l.get("cuts") or l is L[0] or b["speaker"] != l["speaker"] or b["image"] != l["image"] or len(words(b["text"] + " " + l["text"])) > 9: err.append(f"line {l['key']}: motion is missing (only a line covered by a silent shot may leave it empty, right after a line of the same speaker in the same picture, together at most 9 words)")
        elif len(l["motion"].split()) < 14: err.append(f"line {l['key']}: motion with at least 14 words: body, face, clothes or things, background, camera")
        for c in l.get("cuts", []):
            if c.get("word", "").lower() not in l["text"].lower(): err.append(f"line {l['key']}: cut word {c.get('word')} is not in the line")
    for k, v in S.items():
        if v["image"] not in I: err.append(f"shot {k}: picture {v['image']} is missing")
        if len(v["motion"].split()) < 16: err.append(f"shot {k}: motion with at least 16 words, it must be funny without sound")
    parts = [p for s in d["stories"] for p in s.get("parts", [])]
    for p in parts + used:
        if p not in S and p not in [l["key"] for l in L]: err.append(f"{p}: neither a line nor a shot")
    for k in set(S) - set(used) - set(parts): err.append(f"shot {k} is never used (cuts, then or stories.parts)")
    for k in set(I) - {l["image"] for l in L} - {v["image"] for v in S.values()}: err.append(f"picture {k} is never used")
    if len(set(used)) < 4: err.append("at least 4 silent shots inside the reel (cuts or then)")
    p = " ".join([v["prompt"] for v in I.values()] + [v["motion"] for v in list(S.values()) + talk] + [e["cover"]["prompt"]]).lower()
    for w in sorted(set(re.findall(r"\b(photo\w*realis\w*|realistic|iphone|selfie video|real person|anime|child|children|kids?|teen\w*|bab(?:y|ies)|dark green|olive|forest|static camera|does not move|stands still|gun|blood|cigarette)\b", p))): err.append(f"\"{w}\" does not belong in a prompt (grown-up cartoon avatars, everything moves, bright colours)")
    for w in re.findall(r"(?:sign|banner|screen|paper|poster|label|letter)s?[^.,;]{0,25}(?:saying|reads|with the words?|with text|written)", p): err.append(f"\"{w}\": no readable text in the picture, use a sticker")
    return err

def check_rest(d, date):
    e = d["episode"]; m = d["metadata"]; err = []; st = d["stories"]
    if m.get("date") != date: err.append("metadata.date is not the date of the file")
    if [s.get("time") for s in st] != STORY_TIMES: err.append(f"exactly 2 stories, in this order: {STORY_TIMES}")
    for i, s in enumerate(st, 1):
        if not s.get("parts") or not s.get("sub"): err.append(f"story {i}: parts and sub are needed")
        if len(words(s["headline"])) > 7: err.append(f"story {i}: headline with at most 7 words")
    hide = set((e.get("ending") or {}).get("spoiler", [])) | {(e.get("ending") or {}).get("answer_line")}
    if hide & set(st[0].get("parts", [])): err.append(f"story 1 gives the ending away: {sorted(hide & set(st[0]['parts']))}")
    if REEL_TIME not in st[0].get("sub", ""): err.append(f"story 1 says {REEL_TIME} and asks the open question")
    if not 1 <= len(e["cover"]["lines"]) <= 2 or max(map(len, e["cover"]["lines"])) > 15: err.append("cover: 1 or 2 lines with at most 15 letters")
    for s in e["render"].get("stickers", []):
        if len(s["text"]) > 30: err.append(f"sticker longer than 30 letters: {s['text']}")
        if s.get("segment") not in [l["key"] for l in e["lines"]]: err.append(f"sticker {s['text']}: segment must be a line key")
    if not 3 <= len(e["render"].get("stickers", [])) <= 8: err.append("3 to 8 stickers")
    if e["render"].get("music") not in TRACKS: err.append(f"render.music: one of {', '.join(TRACKS)}")
    if not 5 <= len(e["render"].get("sfx", [])) <= 10: err.append("5 to 10 sfx")
    for s in e["render"].get("sfx", []):
        l = next((l for l in e["lines"] if l["key"] == s.get("segment")), None)
        if s.get("name") not in SOUNDS or not l or s.get("cue", "").lower() not in l["text"].lower(): err.append(f"sfx {s}: name is one of {', '.join(SOUNDS)}, segment a line key, cue a word of that line")
    c = d["captions"]["reel"]
    if not c["text"].rstrip().endswith("?"): err.append("the caption must end with a question")
    if len(c["hashtags"]) != 5 or "#" in c["text"]: err.append("exactly 5 hashtags, only in the hashtag list")
    seen = json.dumps([[l["text"] for l in e["lines"]], e["render"], e["cover"]["lines"], st, d["captions"]], ensure_ascii=False)
    if re.search(r"\b\d+([.,]\d\d)? ?(€|euro)", seen.lower()) and "beispiel" not in seen.lower(): err.append("an amount needs the word Beispiel somewhere (sticker or caption)")
    if "17:50" in seen: err.append(f"texts say {REEL_TIME}, 17:50 is only the time in Buffer")
    err += [f"real name, party or brand: {w}" for w in sorted(set(re.findall(REAL, seen)))]
    err += [f"banned or worn-out phrase: {w}" for w in BANNED + WORN if w in seen.lower()]
    return err

def check_history(d, date):
    e = d["episode"]; m = d["metadata"]; err = []; day = datetime.date.fromisoformat(date)
    grams = lambda t: {" ".join(words(t)[i:i+3]) for i in range(len(words(t)) - 2)}
    mine = set().union(*map(grams, hooks(d)))
    for h in history():
        gap = abs((day - datetime.date.fromisoformat(h["date"])).days)
        if not gap: continue
        for k in ("topic", "angle"):
            if h.get(k) and h[k].lower() == m[k].lower(): err.append(f"{k} already used on {h['date']}")
        rep = mine & set().union(set(), *map(grams, h["hooks"]))
        if rep and gap <= 60: err.append(f"hook phrase repeats {h['date']}: {sorted(rep)}")
        if gap == 1:
            if h.get("pillar") == m["pillar"]: err.append("same pillar as " + h["date"])
            if set(h.get("engines") or []) == set(m.get("engines") or [0]): err.append("same joke engines as " + h["date"])
            if h.get("music") == e["render"].get("music"): err.append(f"same music as {h['date']}")
            if h.get("set") == e["set"]: err.append(f"same place as {h['date']}: {e['set']}")
            if h.get("lead") == e["lines"][0]["speaker"]: err.append(f"{h['lead']} already opened the reel of {h['date']}")
        if gap <= 2 and h.get("ending") == e["ending"].get("type"): err.append(f"same kind of ending as {h['date']}")
        if gap <= 2 and set(h.get("cast") or []) == set(e["cast"]): err.append(f"exactly the same characters as {h['date']}")
    return err

def check(date):
    d = load(date)
    if "episode" not in d: raise SystemExit("this day file has the old form (before 2026-12-31): see README, \"Day file\"")
    err = check_pictures(d) + check_words(d) + check_ending(d) + check_rest(d, date) + check_history(d, date)
    e = d["episode"]; print(f"{sum(len(words(l['text'])) for l in e['lines'])} words, about {seconds(e):.0f} s, {len(e['lines'])} lines, {len(e['shots'])} silent shots, {len(e['images']) + len(e['cast'])} pictures")
    print("\n".join(err) or "OK"); sys.exit(1 if err else 0)

def placeholder(date):
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import glass
    d = load(date); e = d["episode"]; pic = lambda n: os.path.basename(CAST["cast"][n]["avatar"])[:-4]; bg = ("indigo", "coral", "mint", "gold")[int(date[-2:]) % 4]
    glass.video([{"bg": bg, "sticker": pic(e["lines"][0]["speaker"]), "headline": "|".join(e["cover"]["lines"]), "sub": f"Heute {REEL_TIME} · eventun.de", "start": 0, "end": 6}],
                f"stories/{date}-platzhalter.mp4", "funk", date, date[5:7] == "12")

def md(date):
    d = load(date); e = d["episode"]; clean = lambda t: re.sub(r"</?i>", "", t.replace("|", " "))
    out = [f"# EVENTUN {date}: {e['title']}", d["metadata"]["joke"], f"**Figuren:** {', '.join(e['cast'])} · **Ort:** {e['set']} · **Offene Frage:** {e['ending']['question']}", "## Reel (18:00, in Buffer 17:50)"]
    for l in e["lines"]:
        out.append(f"**{l['speaker']}:** {l['text']}")
        for k in [c["insert"] for c in l.get("cuts", []) if c.get("insert")] + ([l["then"]] if l.get("then") else []): out.append(f"> *{k}: {fill(e['shots'][k]['motion'], date)}*")
    out.append("## Stories"); out += [f"**{s['time']}:** {clean(s['headline'])} · {s['sub']} ({', '.join(s['parts'])})" for s in d["stories"]]
    c = d["captions"]["reel"]; out += ["## Caption", c["text"], " ".join(c["hashtags"])]
    open(os.path.join(ROOT, "content", "daily", date + ".md"), "w").write("\n\n".join(out) + "\n"); print(f"content/daily/{date}.md")

def log(date, status="draft"):
    d = load(date); m = d["metadata"]; e = d["episode"]
    rows = [h for h in history() if h["date"] != date]
    rows.append(dict(date=date, status=status, topic=m["topic"], angle=m["angle"], pillar=m["pillar"], goal=m["primary_goal"], format="avatar cartoon: reel+2 stories", hooks=hooks(d), engines=m["engines"],
                     cast=e["cast"], lead=e["lines"][0]["speaker"], set=e["set"], ending=e["ending"]["type"], music=e["render"]["music"], trend=m["trend"]))
    json.dump(sorted(rows, key=lambda h: h["date"]), open(HIST, "w"), ensure_ascii=False, indent=1); print("history:", len(rows))

if __name__ == "__main__":
    dict(check=check, expand=expand, placeholder=placeholder, md=md, log=log)[sys.argv[1]](*sys.argv[2:])
