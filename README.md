# EVENTUN Social — rulebook (updated 2026-12-30)

Replaces all earlier routines (docs-old-routine.md, render.py, reel.py, plan.json are not used). Day files up to 2026-12-30 show older forms (photo, realistic people): never copy their structure, use "Day file" below.

**Every day, always (owner, 2026-12-29), Europe/Berlin: Story 1 at 12:15 · Reel at 18:00 (scheduled in Buffer at 17:50, because Buffer publishes some minutes late) · Story 2 at 20:00.** Nothing else: no photo, no carousel, no third story.
**Reel and both stories are full cartoon animation with exactly the avatars of eventun.de (owner, 2026-12-30). Never realistic people, never only moving text.**

## Brand
Eventun (eventun.de): group event planning and expense splitting. Audience 18-35, focus Gen Z (18-27). Witty, sharp, relatable, punchy, zero fluff. Everything public in natural **German** (du).

## Tone: extremely funny and silly (owner, 2026-12-28 to 2026-12-30)
**How to write it: [HUMOR.md](HUMOR.md), read it before every script.** In short: the avatars live together in Schloss EVENTUN, a disaster is already happening in second 0, everybody is dead serious, one open question is answered only in the last two lines, slapstick shots that work without sound, trends and youth words of the German-speaking countries, political satire without real names or parties, EVENTUN once as the set-up of a punchline.

## Avatars
[content/cast.json](content/cast.json) is the fixed cast: name, avatar picture (assets/stickers), body, voice (ElevenLabs id), subtitle colour, character, running joke, and the places in the castle. Bodies, names and voices never change. An avatar without a picture file cannot be used yet (`check` says so). ninja.png is not part of the cast.

## Who does what
1. **02:00 routine:** writes the script (content/daily/DATE.json), runs `check`, renders a 6 s placeholder and creates the three Buffer posts **as drafts** with final captions and times. It makes no voices and no clips.
2. **03:30 step (motzzeug session, after motzzeug's own reel, motzzeug always comes first):** `tools/episode.py expand DATE folge.json` gives it the complete production file with all bodies, places, voices and the style. It makes voices, pictures, clips and cut, story 1 first, then the reel, then story 2, puts the finished videos into the three drafts and schedules them at 12:15, 17:50 and 20:00. It never changes captions.
3. **No good video, no post:** if the quota is empty or a clip looks bad, the post stays a draft (owner, 2026-12-29). The placeholder, an old video or a video with realistic people is never published.
The clips are made with LTX-2.5 and images from Hugging Face on the owner's PRO quota (about 40 min a day, shared with @motzzeug). Never buy GPU time or credits.

## Subscription alerts (owner, 2026-12-29)
Every run checks ElevenLabs (`account_get_usage`) and, when it fails, Hugging Face/Buffer. Send a push (in very simple Persian, first sentence = what is needed) when ElevenLabs remaining credits < days until reset × 1,200, when the tier is no longer paid, or when Buffer refuses the channel. Say: what is running out, how many days it still lasts for both accounts, which next plan or top-up would cover the month (look it up on https://elevenlabs.io/pricing at that moment, never from memory) and where to buy (subscription_url from `account_get_usage`, https://elevenlabs.io/app/subscription; Hugging Face https://huggingface.co/settings/billing; Buffer https://publish.buffer.com/settings/channels). Never buy anything yourself. The motzzeug 07:00 check already warns below 3,000 credits; do not send the same warning twice on one day.

## Voices
Several character voices per reel, made by the 03:30 step with the ids from cast.json (eleven_v4), at most about 500 spoken letters a day and one take per line, so that motzzeug has enough of the shared credits. If remaining credits < days until reset × 1,200: at most 350 letters and a push (see above). Never imitate a real person. In `tts` the text is repeated with acting tags in English in square brackets, for example `[bored hotline]`, `[offended]`, `[squashed, but very official]`.

## Daily volume and schedule (Europe/Berlin)
The routine runs at 02:00 and prepares the posts of that same calendar day. **1 reel + 2 stories. No photo post, no carousel, no third story (owner, 2026-12-29).**
12:15 Story 1 (first seconds of the disaster + open question: "18:00: ...") · 18:00 Reel (dueAt **17:50**) · 20:00 Story 2 (a silly shot of its own + soft CTA + link https://eventun.de)
Whenever a story, caption or scene names the time of the reel, it is **18:00**, never 17:50.

## Buffer limit
Free plan: at most 10 scheduled posts per channel (eventun.de has its own 10, motzzeug its own). Only ever schedule the current day, never ahead.

## Covers must never look alike
The covers sit side by side in the profile grid. Every day another main character, place, colour mood and title. The title has 1 or 2 lines of at most 15 letters and opens the question; the face fills about half of the picture.

## Music
Only the own tracks of the 03:30 step (`render.music`), another one than yesterday; it may take another one if @motzzeug uses the same track that day. Never bake commercial songs into a video file. Try search_instagram_audio on each run (needs Facebook Login in Buffer) and use it for the reel once it works.

## Season
December to February: the outdoor places get snow automatically. Until 31 December lanterns, fireworks and parties fit; from 1 January no Christmas decoration. Then follow the year: Fasching, Easter, Spargel, Freibad, Oktoberfest, first Lebkuchen in September.

## Colours (strict)
NO dark, olive, forest or muddy green, also not as a blend (no gold glow on navy, no green tint on dark). No dark-green emojis (tree, champagne bottle, banknotes).
#22C55E / #34D399 bright green · #6366F1 indigo · #FF4D6D coral · #FACC15 gold · #F8FAFC snow · #0F172A midnight. Bright and saturated everywhere, max 7 words per headline.

## Captions
- NEVER "send this to a friend", "Schick das …", "Markier …" or similar.
- Same voice as the reel: short, funny, emojis welcome. The caption never gives the ending away.
- The text ENDS with a sharp, relatable, curiosity-driven question that invites a like and a comment. Nothing after it except hashtags (no signature).
- Exactly 5 German hashtags.

## Stories
Buffer cannot add tappable polls or sliders in automatic publishing: ask viewers to reply; never draw fake buttons.

## Compliance
Only true facts (rooms, expenses, fixed costs, who-owes-whom, chat, polls, PDF, CSV, 16 currencies/ECB, 2FA, invite link/QR, username-only sign-up, free, no ads/tracking, hosted in Germany). Never "1 tap". EVENTUN calculates the splits; users transfer the money themselves. Example names and amounts are labelled "Beispiel", arithmetic checked. No fake app screens: phones and papers in the pictures have no readable text. No invented statistics or community results. The avatars are cartoon characters, never presented as real users. A reel with a political joke is never boosted as an ad. isAiGenerated: true on everything.

## Pillars (7-day cycle, 2026-12-27 = day 1)
1 & 4 group/bill humour · 2 & 5 problem -> solution demo · 3 etiquette debate · 6 feature spotlight · 7 recap / community question / behind the scenes.

## Files and steps
content/daily/DATE.json = whole package. content/content_history.json = what was used on earlier days: read first, never repeat topic, angle or hook. If content/drafts/DATE.json exists, it is the script for that day: copy it to content/daily/DATE.json and change a line only if the new one is funnier.
    python3 tools/episode.py check DATE         # exit 0 required
    python3 tools/episode.py placeholder DATE   # 6 s video for the drafts
    python3 tools/episode.py md DATE
    python3 tools/episode.py log DATE draft     # after creating the drafts
    python3 tools/episode.py expand DATE folge.json   # 03:30 step
Public media URL: https://raw.githubusercontent.com/eventun-social/eventun-social/<commit>/<path>
tools/glass.py only renders the placeholder now.

## Day file
Complete example: [content/drafts/2026-12-31.json](content/drafts/2026-12-31.json). In every English prompt write `{Heike}` for a character and `{clock}` for a place of cast.json.
- `metadata`: date, pillar, primary_goal, language, topic, angle, theme, joke, engines (2), quote, trend (list).
- `episode.cast`: everybody who appears. `episode.set`: main place.
- `episode.images`: name -> `refs` (1 to 3 characters) and `prompt`: framing, what the characters do, face, things, place. Pictures may be used several times.
- `episode.lines`: `key`, `speaker`, `text`, `tts`, `image`, `motion`, `pause_after` (seconds), and if needed:
  - `cuts`: `[{"word": "Taschen", "insert": "R2", "len": 1.9}]` shows a silent shot while the voice goes on.
  - `then`: `"R1"` shows a silent shot in the pause after the line (`pause_after` 0.8 or more).
  - `hold`: `true` for the calm line before the punchline.
  - `motion` stays empty only for a second line of the same speaker in the same picture that is covered by a silent shot.
- `episode.shots`: silent slapstick, name -> `image`, `motion`, `seconds` (standard 2.1). Extra shots for story 2 stand here too.
- `episode.render`: `music`, `sfx` (`name`, `segment` = line key, optional `cue`, `offset`), `stickers` (`text`, `segment`), `sound_note`.
- `episode.cover`: `refs`, `prompt`, `lines`. `episode.ending`: `type`, `question`, `question_line`, `answer_line`, `spoiler` (lines and shots story 1 must not show), `rewatch`, `loop`.
- `stories`: `time`, `headline`, `sub`, optional `bubbles`, `parts` (line keys and shots, about 7 s), `idea`.
- `captions.reel`: `text`, `hashtags`. `buffer`: ids of the three drafts (`story1`, `reel`, `story2`), added after creating them.
