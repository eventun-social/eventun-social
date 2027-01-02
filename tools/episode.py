#!/usr/bin/env python3
"""The daily part of the mini series (since 2027-01-01): one file, content/daily/DATE.json. How to write it: STORY.md, structure: README "Day file".

  python3 tools/episode.py check DATE         -> exit 1 with a list of everything that has to change
  python3 tools/episode.py placeholder DATE   -> stories/DATE-platzhalter.mp4 (6 s), only to create the three drafts in Buffer
  python3 tools/episode.py md DATE            -> content/daily/DATE.md, readable
  python3 tools/episode.py log DATE [status]  -> adds/updates DATE in content/content_history.json (draft)
  python3 tools/episode.py status DATE published|failed  -> the next run notes what really happened; a failed part does not count and is written again for the new day
"""
import datetime, glob, json, os, re, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIST = os.path.join(ROOT, "content", "content_history.json")
SERIES = json.load(open(os.path.join(ROOT, "content", "series.json")))
NARRATOR = "Erzählerin"
CHAT = "Chat"   # a beat without voice: text "", only items on the screen, costs nothing
BUDGET = 360    # ElevenLabs credits for the voices of one day; "budget" of a case in series.json can allow more for single parts
LEAN_FROM, LEAN_BUDGET, LEAN_PICTURES = "2027-01-07", 320, 8   # from this day on: about 300 characters of narration, at most 8 new pictures
REEL_TIME, STORY_TIMES = "18:00", ["12:15", "20:00"]   # Europe/Berlin; the reel is scheduled at 17:50 in Buffer, which publishes some minutes late
NEEDS = {"bubble": ("name", "text", "time"), "typing": ("name",), "pill": ("text",), "photo": ("name", "picture"), "voice": ("name",), "count": ("num", "text"), "big": ("text",), "card": ("title", "rows")}
CROPS = ("whole", "face", "hands", "object")
MUSIC = ("arabisch", "bayrisch", "chaos", "doku", "epic", "goofy", "knast", "sad", "telenovela", "trend", "tuerkisch")
BANNED = ("markier", "schick das", "schick es", "schickt das", "send this", "leite das", "an die person", "1 tap", "1-tap", "ein tap", "ein klick", "mit einem tipp", "18:30", "halb sieben",
          "glaubst du nicht", "letztes mal", "letzten teil", "was bisher geschah", "schloss eventun")
REAL = r"\b(Merz|Klingbeil|Scholz|Söder|Weidel|Habeck|Baerbock|Lindner|Merkel|Trump|Putin|Musk|CDU|CSU|SPD|AfD|FDP|BSW|FPÖ|ÖVP|SPÖ|SVP|Deutsche Bahn|Lidl|Aldi|ALDI|Rewe|REWE|Edeka|Penny|Kaufland|DHL|Amazon|Netflix|PayPal|WhatsApp|TikTok|Spotify|Ikea|IKEA|McDonald|Splitwise)\b"

def day_file(date): return os.path.join(ROOT, "content", "daily", date + ".json")
def load(date): return json.load(open(day_file(date)))
def history(): return json.load(open(HIST)) if os.path.exists(HIST) else []
def words(s): return re.findall(r"[a-zäöüß0-9]+", re.sub(r"<[^>]+>|\*|\[[^\]]*\]", " ", (s or "").lower()))
def seconds(e): return .42 * sum(len(words(l["text"])) for l in e["lines"]) + sum(l.get("pause_after", .1) + l.get("seconds", 0) for l in e["lines"]) + 1.5   # end card
def voices(e): return {**SERIES["voices"], **next((c.get("voices", {}) for c in SERIES["cases"] if c["name"] == e["series"]), {})}   # a case can keep its own voices
def cost(e): return round(sum(len(l.get("tts", l["text"])) * voices(e).get(l["speaker"], {}).get("credits", 0) for l in e["lines"]))
def budget(e, date=""): return LEAN_BUDGET if date >= LEAN_FROM else next((c.get("budget", {}).get(str(e["part"]), BUDGET) for c in SERIES["cases"] if c["name"] == e["series"]), BUDGET)
def hooks(d): return [d["episode"]["lines"][0]["text"], d["episode"]["cover"]["title"]] + [s["question"] for s in d["stories"]] + [d["captions"]["reel"]["text"].split("\n")[0]]
def items(d): return [i for l in d["episode"]["lines"] for i in l.get("items", [])]

def known_pictures(date):
    """library plus every new picture of an earlier day file"""
    names = set(SERIES["library"]); failed = {h["date"] for h in history() if h.get("status") == "failed"}
    for f in glob.glob(os.path.join(ROOT, "content", "daily", "*.json")):
        if os.path.basename(f)[:10] < date and os.path.basename(f)[:10] not in failed: names |= set(json.load(open(f)).get("episode", {}).get("new_pictures", {}))
    return names

def check_words(d):
    e = d["episode"]; L = e["lines"]; err = []; n = [len(words(l["text"])) for l in L]; sec = seconds(e)
    if not 30 <= sum(n) <= 62: err.append(f"{sum(n)} spoken words: 30 to 62")
    if not 25 <= sec <= 40: err.append(f"about {sec:.0f} s: 25 to 40")
    top = budget(e, d["metadata"].get("date", ""))
    if cost(e) > top: err.append(f"the voices cost about {cost(e)} credits: at most {top} (shorter lines, fewer tags, more Chat beats)")
    if n[0] > 10: err.append("line 1: at most 10 words")
    for l, k in zip(L, n):
        if l["speaker"] == CHAT:
            if l["text"] or l.get("cap") or not l.get("items") or not 1 <= l.get("seconds", 0) <= 3: err.append(f"line {l['id']}: a Chat beat has text \"\", no cap, items and seconds from 1 to 3")
            continue
        if not k: err.append(f"line {l['id']}: no text")
        for t in re.findall(r"\[([^\]]*)\]", l.get("tts", "")):
            if len(t.split()) > 1: err.append(f"line {l['id']}: tag [{t}] with one word only, tags cost credits")
        if k > 12: err.append(f"line {l['id']}: {k} words, at most 12")
        if re.search(r"\d|[()\[\]*]|[\U0001F300-\U0001FAFF]", l["text"]): err.append(f"line {l['id']}: no digits, brackets, stars or emojis in the spoken text")
        if words(l.get("tts", l["text"])) != words(l["text"]): err.append(f"line {l['id']}: tts must have the same words as text, plus [tags]")
        if l.get("cap") and not set(words(" ".join(l["cap"]))) <= set(words(l["text"])): err.append(f"line {l['id']}: cap contains words that are not spoken")
        if sum(c.count("*") for c in l.get("cap", [])) not in (0, 2): err.append(f"line {l['id']}: one *gold* part per line")
        if not l.get("cap") and not l.get("items"): err.append(f"line {l['id']}: cap or items, most people watch without sound")
    if len({l["id"] for l in L}) < len(L): err.append("line ids must be different")
    voices = {l["speaker"] for l in L} - {CHAT}
    if L[0]["speaker"] != NARRATOR or len(voices) > 2 or voices - set(SERIES["voices"]): err.append(f"voices {sorted(voices)}: the narrator starts, at most one more, both from series.json")
    if sum(k for l, k in zip(L, n) if l["speaker"] != NARRATOR) > 20: err.append("the voice message has at most 20 words")
    app = [i for i, l in enumerate(L) for w in words(l["text"]) if w == "eventun"]
    if len(app) != 1 or app[0] < len(L) // 2: err.append("EVENTUN is said exactly once, in the second half")
    if any(w == "eventun" for i in items(d) for w in words(i.get("text"))): err.append("no EVENTUN in the chat bubbles, once in the voice is enough")
    return err

def check_story(d, date):
    e = d["episode"]; L = e["lines"]; ids = [l["id"] for l in L]; err = []
    for k in ("series", "part", "title", "question", "question_line", "answer_line", "quote_line", "cliff", "cliff_line", "next"):
        if not e.get(k): err.append(f"episode.{k} is missing")
    for k in ("topic", "angle", "joke", "quote", "primary_goal"):
        if not d["metadata"].get(k): err.append(f"metadata.{k} is missing")
    if err: return err
    for k in ("question_line", "answer_line", "quote_line", "cliff_line"):
        if e[k] not in ids: return [f"episode.{k}: {e[k]} is not a line id"]
    at = lambda k: ids.index(e[k])
    if at("question_line") > 2: err.append("the open question stands in the first three lines")
    if at("cliff_line") < len(L) - 3: err.append("the cliffhanger starts in the last three lines")
    if not at("question_line") < at("answer_line") < at("cliff_line"): err.append("order: question, answer, cliffhanger")
    if max(l.get("pause_after", 0) for l in L[at("answer_line"):at("cliff_line")]) < .5: err.append("a breath of silence (pause_after 0.5 or more) before the cliffhanger")
    case = next((c for c in SERIES["cases"] if c["name"] == e["series"]), None)
    if not case: err.append(f"{e['series']} is not in series.json")
    elif not any(date in s and f"Teil {e['part']} " in s for s in case["so_far"]): err.append(f"series.json: so_far needs a line \"Teil {e['part']} ({date}): ...\"")
    before = [h for h in history() if h["date"] < date and h.get("status") != "failed" and h.get("series") == e["series"]]
    want = max((h["part"] for h in before), default=0) + 1
    if e["part"] != want: err.append(f"part {e['part']} of {e['series']}: it has to be {want}")
    if e["part"] > 5: err.append("at most 5 parts, then a new case")
    return err

def check_pictures(d, date):
    e = d["episode"]; err = []; new = e.get("new_pictures", {}); have = set(new)   # owner, 2027-01-02: no scene ever comes back
    for k in set(new) & known_pictures(date): err.append(f"new picture {k}: this name already exists")
    for k, p in new.items():
        if not re.fullmatch(r"[a-z0-9-]+", k): err.append(f"new picture {k}: small letters, digits and - only (it becomes a file name)")
        if len(p.split()) < 18: err.append(f"new picture {k}: at least 18 words (who from where, thing, place, light, camera)")
        for w in re.findall(r"\b(cartoon|anime|illustration|3d render|avatar|child\w*|kids?|teen\w*|bab(?:y|ies)|talking|speaking|shouting|logo|dark green|olive|gun|blood|cigarette)\b", p.lower()): err.append(f"new picture {k}: \"{w}\" does not belong here")
        if re.search(r"(sign|banner|screen|paper|label|receipt|note)s?[^.,;]{0,25}(saying|reads|with the words?|with text)", p.lower()): err.append(f"new picture {k}: no readable text, use an item")
    used = set(); last = None; lean = date >= LEAN_FROM
    if lean and len(new) > LEAN_PICTURES: err.append(f"{len(new)} new pictures: at most {LEAN_PICTURES}")
    for l in e["lines"]:
        if l.get("picture") not in have: err.append(f"line {l['id']}: picture {l.get('picture')} is not in new_pictures of this day (every scene is new, nothing from earlier days)")
        if l.get("crop", "whole") not in CROPS: err.append(f"line {l['id']}: crop is one of {', '.join(CROPS)}")
        if not lean and l.get("picture") in used: err.append(f"line {l['id']}: picture {l['picture']} is already used in this part, every line gets its own")
        if lean and l.get("picture") == last: err.append(f"line {l['id']}: same picture as the line before")
        last = l.get("picture")
        used.add(l.get("picture"))
        for i in l.get("items", []):
            miss = [k for k in NEEDS.get(i.get("type"), ("type",)) if i.get(k) in (None, "", [])]
            if miss: err.append(f"line {l['id']}: item {i.get('type')} needs {', '.join(miss)} (types: {', '.join(NEEDS)})")
            if i.get("type") == "photo" and i.get("picture") not in have: err.append(f"line {l['id']}: photo {i.get('picture')} does not exist")
            if i.get("type") == "bubble" and len(i.get("text", "")) > 60: err.append(f"line {l['id']}: bubble with at most 60 letters")
    shown = json.dumps([[l.get("cap"), l.get("items")] for l in e["lines"]] + [e["cover"]["title"]], ensure_ascii=False).lower()
    for w in ("fiktiv", "erfunden", "beispiel", "teil " + str(e.get("part")), e.get("series", "-").lower()):
        if w in shown: err.append(f"\"{w}\" on the screen: no extra writing on the video, such notes stand only in the caption")
    for k in set(new) - {l["picture"] for l in e["lines"]}: err.append(f"new picture {k} is not used in the reel")
    if e["cover"]["picture"] not in have: err.append(f"cover picture {e['cover']['picture']} does not exist")
    return err

def check_rest(d, date):
    e = d["episode"]; m = d["metadata"]; err = []; st = d["stories"]; ids = [l["id"] for l in e["lines"]]
    if m.get("date") != date: err.append("metadata.date is not the date of the file")
    if [s.get("time") for s in st] != STORY_TIMES: err.append(f"exactly 2 stories, in this order: {STORY_TIMES}")
    for i, s in enumerate(st, 1):
        if not s.get("lines") or set(s["lines"]) - set(ids) or all(l["speaker"] == CHAT for l in e["lines"] if l["id"] in s["lines"]): err.append(f"story {i}: lines are ids of the reel (its voice is reused)")
        if not s.get("end") or not s.get("question") or len(words(s.get("question"))) > 9: err.append(f"story {i}: question (at most 9 words) and end are needed")
    hide = set(ids[ids.index(e["answer_line"]):]) if e.get("answer_line") in ids else set()
    if hide & set(st[0].get("lines", [])): err.append(f"story 1 gives the answer away: {sorted(hide & set(st[0]['lines']))}")
    if REEL_TIME not in st[0].get("end", ""): err.append(f"story 1 says {REEL_TIME} in end")
    if len(e["cover"]["title"].replace("*", "")) > 34: err.append("cover title: at most 34 letters")
    if e.get("music") not in MUSIC: err.append(f"episode.music: one of {', '.join(MUSIC)}")
    c = d["captions"]["reel"]; low = c["text"].lower()
    if not re.search(r"\?\W*$", c["text"]): err.append("the caption must end with a question")
    if len(c["hashtags"]) != 5 or "#" in c["text"]: err.append("exactly 5 hashtags, only in the hashtag list")
    if "erfunden" not in low or "beispiel" not in low: err.append("the caption says that the story is invented and the amounts are examples")
    if "selbst" not in low: err.append("the caption says that people transfer the money themselves")
    if not re.search(r"teil \d+ kommt morgen|neuer fall", low): err.append("the caption promises the next part (Teil N kommt morgen) or the new case")
    seen = json.dumps([e["lines"], e["cover"], st, d["captions"]], ensure_ascii=False)
    if "17:50" in seen: err.append(f"texts say {REEL_TIME}, 17:50 is only the time in Buffer")
    if re.search(r"\b0\d{3,}", seen): err.append("no phone number that could be real, hide the digits with •")
    err += [f"real name, party or brand: {w}" for w in sorted(set(re.findall(REAL, seen)))]
    err += [f"banned or worn-out phrase: {w}" for w in BANNED if w in seen.lower()]
    return err

def check_history(d, date):
    m = d["metadata"]; err = []; day = datetime.date.fromisoformat(date)
    grams = lambda t: {" ".join(words(t)[i:i+3]) for i in range(len(words(t)) - 2)}
    mine = set().union(*map(grams, hooks(d))) - grams("teil kommt morgen um")
    for h in history():
        gap = abs((day - datetime.date.fromisoformat(h["date"])).days)
        if not gap or h.get("status") == "failed": continue
        for k in ("topic", "angle"):
            if h.get(k) and h[k].lower() == m[k].lower(): err.append(f"{k} already used on {h['date']}")
        rep = mine & set().union(set(), *map(grams, h["hooks"]))
        if rep and gap <= 60: err.append(f"hook phrase repeats {h['date']}: {sorted(rep)}")
        if gap == 1 and h.get("cover_picture") == d["episode"]["cover"]["picture"]: err.append(f"same cover picture as {h['date']}")
    return err

def check(date):
    d = load(date)
    if "part" not in d.get("episode", {}): raise SystemExit("this day file has an old form (before 2027-01-01): see README, \"Day file\"")
    err = check_story(d, date) + check_words(d) + check_pictures(d, date) + check_rest(d, date) + check_history(d, date)
    e = d["episode"]; print(f"{sum(len(words(l['text'])) for l in e['lines'])} words, about {seconds(e):.0f} s, {len(e['lines'])} lines, {len(e.get('new_pictures', {}))} new pictures, about {cost(e)} credits for the voices")
    print("\n".join(err) or "OK"); sys.exit(1 if err else 0)

def placeholder(date):
    from playwright.sync_api import sync_playwright
    e = load(date)["episode"]; out = os.path.join(ROOT, "stories", date + "-platzhalter.mp4"); html = open(os.path.join(ROOT, "tools", "placeholder.html")).read()
    html = html.replace("SERIE", f"{e['series']} · Teil {e['part']}").replace("TITLE", e["cover"]["title"].replace("*", ""))
    with tempfile.TemporaryDirectory() as t:
        with sync_playwright() as pw:
            exe = "/opt/pw-browsers/chromium"; b = pw.chromium.launch(**({"executable_path": exe} if os.path.isfile(exe) else {})); p = b.new_page(viewport={"width": 1080, "height": 1920}); p.set_content(html); p.screenshot(path=t + "/p.png"); b.close()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", t + "/p.png", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "6", "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", out], check=True)
    print(out)

def md(date):
    d = load(date); e = d["episode"]
    out = [f"# EVENTUN {date}: {e['series']}, Teil {e['part']}: {e['title']}", d["metadata"]["joke"], f"**Offene Frage:** {e['question']} · **Cliffhanger:** {e['cliff']}", "## Reel (18:00, in Buffer 17:50)"]
    for l in e["lines"]:
        show = "; ".join(f"{i['type']}: {i.get('text') or i.get('title') or i.get('picture') or i.get('name')}" for i in l.get("items", []))
        out.append(f"**{l['speaker']}:** {l['text'] or '(ohne Stimme)'}\n> *{l['picture']} ({l.get('crop', 'whole')}){' · ' + show if show else ''}*")
    if e.get("new_pictures"): out.append("## Neue Bilder"); out += [f"**{k}:** {p}" for k, p in e["new_pictures"].items()]
    out.append("## Stories"); out += [f"**{s['time']}:** {s['question']} · {s['end']} ({', '.join(s['lines'])})" for s in d["stories"]]
    c = d["captions"]["reel"]; out += ["## Caption", c["text"], " ".join(c["hashtags"])]
    open(os.path.join(ROOT, "content", "daily", date + ".md"), "w").write("\n\n".join(out) + "\n"); print(f"content/daily/{date}.md")

def log(date, status="draft"):
    d = load(date); m = d["metadata"]; e = d["episode"]
    rows = [h for h in history() if h["date"] != date]
    rows.append(dict(date=date, status=status, topic=m["topic"], angle=m["angle"], goal=m["primary_goal"], format="mini series: reel+2 stories", series=e["series"], part=e["part"], hooks=hooks(d), quote=m["quote"], cliff=e["cliff"], cover_picture=e["cover"]["picture"], music=e["music"]))
    json.dump(sorted(rows, key=lambda h: h["date"]), open(HIST, "w"), ensure_ascii=False, indent=1); print("history:", len(rows))

def status(date, value):
    if value not in ("published", "failed"): raise SystemExit("published or failed")
    rows = history(); row = [h for h in rows if h["date"] == date]
    if not row: raise SystemExit(f"{date} is not in the history")
    row[0]["status"] = value; json.dump(rows, open(HIST, "w"), ensure_ascii=False, indent=1); print(date, value)

if __name__ == "__main__":
    dict(check=check, placeholder=placeholder, md=md, log=log, status=status)[sys.argv[1]](*sys.argv[2:])
