# EVENTUN Social — rulebook (updated 2026-12-31)

Replaces all earlier routines. Not used any more: docs-old-routine.md, render.py, reel.py, glass.py, plan.json, everything with avatars or cartoons. Day files up to 2026-12-31 have old forms: never copy their structure, use "Day file" below.

**Every day, always (owner, 2026-12-29), Europe/Berlin: Story 1 at 12:15 · Reel at 18:00 (scheduled in Buffer at 17:50, because Buffer publishes some minutes late) · Story 2 at 20:00.** Nothing else: no photo, no carousel, no third story.
**Reel and stories are a chic, real-looking mini series told through a group chat (owner, 2026-12-31). No cartoon, no avatars, hardly any animation, no Hugging Face.**

## Brand
Eventun (eventun.de): group event planning and expense splitting. Audience 18-35, focus Gen Z (18-27). Witty, sharp, relatable, punchy, zero fluff. Everything public in natural **German** (du).

## Tone: a small crime, told completely seriously
**How to write it: [STORY.md](STORY.md), read it before every script. People and running case: [content/series.json](content/series.json).** In short: true crime about cheese. The scandal in line 1, one open question, a turn every few seconds, the answer, then a cliffhanger that makes people follow. Elegant pictures, big type, one very natural voice, dry humour from everyday life in Germany, Austria and Switzerland.

## Who does what
1. **02:00 routine:** writes the script (content/daily/DATE.json), updates content/series.json, runs `check`, renders a 6 s placeholder and creates the three Buffer posts **as drafts** with final captions and times. It makes no voices and no pictures.
2. **03:30 step (another session):** reads the day file, makes voices (ElevenLabs), the new pictures from the prompts in the day file (free or very cheap model, never 182 credits each), film and sound, puts the finished videos into the three drafts and schedules them at 12:15, 17:50 and 20:00. New pictures are kept under the name they have in `new_pictures` and are never used again (owner, 2027-01-02). It never changes captions.
3. **No good video, no post:** the post stays a draft. The placeholder, an old video or a cartoon is never published. If a part was not published, the next run does not write the following part but keeps this one for the new day.
Nothing is ever bought.

## Subscription alerts (owner, 2026-12-29)
Every run checks ElevenLabs (`account_get_usage`) and, when it fails, Hugging Face/Buffer. Send a push (in very simple Persian, first sentence = what is needed) when ElevenLabs remaining credits < days until reset × 1,200, when the tier is no longer paid, or when Buffer refuses the channel. Say: what is running out, how many days it still lasts for all three pages, which next plan or top-up would cover the month (look it up on https://elevenlabs.io/pricing at that moment, never from memory) and where to buy (subscription_url from `account_get_usage`, https://elevenlabs.io/app/subscription; Hugging Face https://huggingface.co/settings/billing; Buffer https://publish.buffer.com/settings/channels). Never buy anything yourself. The motzzeug 07:00 check already warns below 3,000 credits; do not send the same warning twice on one day.

## Voices
Narrator and Jonas with the ids in series.json (eleven_v4), one take; if the case has its own `voices`, those count. Since 1 January 2027 the model costs double, and the owner wants the credits of January to last for all three pages until the reset on 24 January, with the best voices and without buying more. So eventun.de uses about 350 a day on average: the voices of a part cost at most 360 (320 from 7 January) (`check` calculates it; `budget` in series.json allows 720 for part 3 and 500 for part 4 of the Käse-Fall) and pictures do not come from ElevenLabs. Never imitate a real person. A new voice for a new person: only one that the 03:30 step has listened to; until then the narrator quotes them.

## Daily volume and schedule (Europe/Berlin)
The routine runs at 02:00 and prepares the posts of that same calendar day. **1 reel + 2 stories. No photo post, no carousel, no third story (owner, 2026-12-29).**
12:15 Story 1 (one teaser question, nothing given away, "Teil N heute um 18:00") · 18:00 Reel (dueAt **17:50**) · 20:00 Story 2 (the best joke of the reel on its own + soft CTA + link https://eventun.de)
Whenever a story, caption or scene names the time of the reel, it is **18:00**, never 17:50.

## Buffer limit
Free plan: at most 10 scheduled posts per channel (eventun.de has its own 10, motzzeug its own). The routine only makes the current day; days ahead only when the owner asks.

## Covers must never look alike
The covers sit side by side in the profile grid. Every day another picture and another title: one line of at most 34 letters that is already a scandal, one word in gold.

## On the screen
**No extra writing on the videos (owner, 2027-01-01):** no series name, no part number in the corner, no "Fiktive Story · Beträge: Beispiel". Only the logo, very small, in one corner, and very tiny below it "Eventun.de". On the screen stands only what tells the story: captions of the voice, chat, card, cover title and the end card.

## Music
Only the own tracks of the 03:30 step (`episode.music`), quiet under the voice, off before the cliffhanger. `trend` and `doku` fit the series best. Never bake commercial songs into a video file. Try search_instagram_audio on each run (needs Facebook Login in Buffer) and use it for the reel once it works.

## Season
The pictures fit the season: snow and cold breath in winter. From 1 January no Christmas decoration (a case that started on New Year's Eve may finish there). Then follow the year: Fasching, Easter, Spargel, Freibad, Oktoberfest, first Lebkuchen in September.

## Colours (strict)
NO dark, olive, forest or muddy green, also not as a blend (no gold glow on navy, no green tint on dark). No dark-green emojis (tree, champagne bottle, banknotes).
#22C55E / #34D399 bright green · #6366F1 indigo · #FF4D6D coral · #FACC15 gold · #F8FAFC snow · #0F172A midnight. Pictures are cinematic: night blue with warm light, type in white and gold.

## Captions
- NEVER "send this to a friend", "Schick das …", "Markier …" or similar.
- Same voice as the reel: short, dry, few emojis. The caption never gives the ending away.
- It says: part number, "Teil N kommt morgen um 18:00 Uhr" (or the new case), that EVENTUN calculates and people transfer the money themselves, "Geschichte erfunden, Beträge: Beispiel."
- The text ENDS with a sharp, relatable, curiosity-driven question that invites a like and a comment. Nothing after it except hashtags (no signature).
- Exactly 5 German hashtags.

## Stories
Buffer cannot add tappable polls or sliders in automatic publishing: ask viewers to reply; never draw fake buttons.

## Compliance
Only true facts (rooms, expenses, fixed costs, who-owes-whom, chat, polls, PDF, CSV, 16 currencies/ECB, 2FA, invite link/QR, username-only sign-up, free, no ads/tracking, hosted in Germany). Never "1 tap". EVENTUN calculates the splits; users transfer the money themselves. Example names and amounts are labelled "Beispiel", arithmetic checked. No fake app screens (only the neutral card): phones and papers in the pictures have no readable text. Never a phone number that could be real. No invented statistics or community results. The people are invented, never presented as real users: the caption says so, not the video. isAiGenerated: true on everything.

## Files and steps
content/daily/DATE.json = whole package. content/content_history.json = what was used on earlier days: read first, never repeat topic, angle or hook. If content/drafts/DATE.json exists, it is the script for that day: copy it to content/daily/DATE.json and change a line only if the new one is better (series.json already knows it).
    python3 tools/episode.py check DATE         # exit 0 required
    python3 tools/episode.py placeholder DATE   # 6 s video for the drafts
    python3 tools/episode.py md DATE
    python3 tools/episode.py log DATE draft     # after creating the drafts
    python3 tools/episode.py status YESTERDAY published|failed   # first step of every run, from Buffer
Public media URL: https://raw.githubusercontent.com/eventun-social/eventun-social/<commit>/<path>

## Day file
Complete example: [content/daily/2027-01-05.json](content/daily/2027-01-05.json) (earlier files repeat pictures, which is not allowed any more).
- `metadata`: date, language, primary_goal, topic, angle, joke (the whole part in one sentence), quote.
- `episode`: `series`, `part`, `title`, `question` + `question_line`, `answer_line`, `quote_line`, `cliff` + `cliff_line`, `next` (what the next part does), `music`, `sound_note`, `cover` (`title`, `picture`), `new_pictures` (name -> English prompt, at most 8 from 7 January, never a picture of an earlier day).
- `episode.lines`: `id`, `speaker` (Erzählerin, one person with a voice, or `Chat` = beat without voice: text "", `items`, `seconds`), `text`, `tts`, `picture`, `crop` (whole, face, hands, object), `cap` (big type, one *gold* part), `items`, `pause_after` (seconds).
- `items`: `bubble` (name, text, time) · `typing` (name) · `pill` (text, chat notice) · `photo` (name, picture) · `voice` (name) · `count` (num, text, unit) · `big` (text) · `card` (title, rows: `l`, `num`, `pre`, `post`, or `v` as ready text for zero and cents, `c` gold/green/coral).
- `stories`: `time`, `question`, `lines` (ids of the reel, its voice is reused), `end`, `idea`.
- `captions.reel`: `text`, `hashtags`. `buffer`: ids of the three drafts (`story1`, `reel`, `story2`), added after creating them.