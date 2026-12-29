# EVENTUN Social — rulebook (updated 2026-12-29)

Replaces all earlier routines (docs-old-routine.md, render.py, reel.py, plan.json are not used). Day files up to 2026-12-29 show the old form (photo, 3 stories, cartoon prompts): never copy their structure, use "Day file" below.

**Every day, always (owner, 2026-12-29), Europe/Berlin: Story 1 at 12:15 · Reel at 18:00 (scheduled in Buffer at 17:50, because Buffer publishes some minutes late) · Story 2 at 20:00.** Nothing else: no photo, no carousel, no third story. Realistic people, no cartoon.

## Brand
Eventun (eventun.de): group event planning and expense splitting. Audience 18-35, focus Gen Z (18-27). Witty, sharp, relatable, punchy, zero fluff. Everything public in natural **German** (du).

## Tone: really funny, silly, for Gen Z (owner, 2026-12-28 and 2026-12-29)
Every package is **really funny and silly** comedy about everyday life in Germany; the product is only the set-up of a punchline or the way out, never a sales pitch. **How to write it: [HUMOR.md](HUMOR.md), read it before every script.** In short:
- A normal person says absurd things **completely seriously**, a voice that is only heard (machine, intercom, hotline, notice) answers even more dryly and wins. It happens now, in front of the camera, never a retold story.
- 60 to 80 spoken words, at most 5 talking faces, every scene a joke or needed for the next one, two jokes that exist only as a picture, one turn in the middle, the last line leads back into the first.
- Calm and dry instead of shouting: funnier, and lips and teeth of the AI person look natural.
- **One speaker on screen:** the main person talks, everybody else reacts silently, talking objects are only heard (see "AI reel with realistic people").
- Change the format every day: POV, border control, therapy, hotline, Tatort questioning, wildlife film, job interview, house meeting, weather report.
- **Captions and stories** are jokes of their own, first line funny even without the video, product at most one sentence.
- **Visual gags** in the rendered layer: meme stickers, shake on the punchline, react emojis, tags like "BREAKING NEWS". At most one per scene, never over text, a mouth or the joke of the picture.
- **Voices:** a dry, funny character voice that sounds like a real human and fits the main person (gender, age); no cartoon voice, no trailer shouting. The same voice also plays the object that is only heard ([trocken, blechern], [freundliche Hotline-Stimme]). Never imitate a real person, a different voice every day.
- Limits: no hard swear words, no insults, nobody's origin, gender, looks or religion as a punchline, no alcohol or drug pressure, nothing sexual, nothing aimed at minors. Compliance below still applies in full.

## AI reel with realistic people (Hugging Face; owner, 2026-12-29, replaces the cartoon reel)
The reel is an **AI reel with realistic, natural people in smartphone-video style, no cartoon**, lip-synced to the ElevenLabs voice, made with LTX-2.5 (`naicoi/ltx25-image-audio-to-video`) and images from Hugging Face, on the owner's Hugging Face PRO quota.
- **motzzeug first.** The PRO GPU quota (about 40 min a day) is shared with the account @motzzeug, which always has priority. The AI reel for EVENTUN is built in the motzzeug session's nightly step at 03:30, after motzzeug's own reel, with whatever quota is left. It never buys GPU time and never touches motzzeug's posts.
- **Split of work:** this routine (02:00) writes the whole package, schedules the 2 stories (12:15, 20:00) and a code-rendered fallback reel (17:50), and writes `ai_reel` into content/daily/DATE.json (see "Day file"). The 03:30 step makes the clips, cuts in the same voice (never a second voice take), adds captions/meme stickers and swaps the videos of the three Buffer posts: story 1 first, then the reel (`buffer_reel_post`), then story 2 (about 7 s each, cut from the reel clips, text from `stories`). It never changes captions, so every time written in a caption or story must already be right.
- **People:** only invented adults, 20 to 60 years old, who resemble no real or known person. No children. The AI people are sketch characters, never presented as real users or customers.
- **Same main person in every scene**, described with the same words each time. Only this person speaks. Others react silently and funny (chewing, staring, sneaking away). Talking objects are only heard: show a close-up of the object, no face on it.
- **Reel 30 to 35 s, scenes 2 to 3.5 s**, 9:16. Change the framing from scene to scene (close-up, half-close, silent reaction of a second person, detail of an object).
- **Lips and teeth must look natural (owner, 2026-12-29):** every scene of `ai_reel` says `"talking": true` (the main person's mouth is visible and speaks) or `false`. At most 5 talking scenes, at least 5 without a mouth. A talking scene lasts 2.5 to 3.5 s (a longer sentence runs on over a scene without a mouth) and is one complete calm sentence of 4 to 10 words, lips closed at the start, nothing in front of the mouth, no whispering, shouting, laughing, crying or sounds like "äh".
- **Not the same selfie again and again:** a talking scene has a `"framing"`: `selfie` (large face), `table` (phone stands on something, person waist-up, 1.5 m away) or `side` (filmed by a friend from the side). Two talking scenes that follow each other never have the same one, and the image prompt says it too.
- **An ordinary face:** main person 28 to 55, not handsome, no model look: face shape, nose, hairline, eyes, one imperfection, one plain garment. A different person every day, no Santa hat.
- **What the video model can do:** one person, one simple action, one object per scene, at most 3 people. Bad: exact hand work, handing things over, liquids, walking towards the camera, readable text. One or two everyday, slightly messy places per reel, daylight rather than fairy lights.
- **`"heard": true`** marks a line that comes from an object (intercom, phone, loudspeaker). `glass.py mix` makes exactly these lines sound like a small loudspeaker; the 03:30 step should do the same.
- **`image_prompt` (English):** "raw unedited iPhone video frame, visible pores, uneven skin tone, flat boring daylight, ordinary mess in the background, vertical 9:16", never "beautiful", "cinematic", "warm light" or fairy lights, everyday places (WG kitchen, hallway, supermarket, car, balcony). No readable text (receipts, phones, letters from behind or blurred; captions are added afterwards), no logos or brand marks, no celebrity or politician likeness, never dark/olive green, winter until 31.12. (snow, jacket).
- **`motion_prompt` (English):** small natural movements of head, eyes, shoulders and hands, dry relaxed acting, no stiff arms, no big gestures.
- **Product scenes stay rendered:** the EVENTUN mockup scene (`keep_rendered`) is cut from the fallback reel, never AI-generated, so numbers and UI stay exact.
- If the quota runs out or the quality fails, the code-rendered fallback stays, unless the 03:30 step's own rules say to wait. Never schedule an old cartoon video.
- **Humour (owner, 2026-12-29):** besides everyday Germany: light satire about how Germany works (Bürokratie, Faxgerät, Digitalisierung, Bürgeramt, Bahn, Formulare, "das haben wir schon immer so gemacht"), and friendly generation jokes (Boomer vs Millennial vs Gen Z: WhatsApp-Sprachnachrichten, Daumen-hoch-Emoji, Facebook, "früher war alles besser"). Never name, show or imitate real politicians or parties, no party-political messages, no mocking of groups; generations are teased lovingly, nobody is insulted.
- **Voice budget (shared ElevenLabs account, Starter 40,000/month):** EVENTUN at most 400 credits a day (one take, ~800 characters), so that motzzeug keeps about 800 a episode. If remaining credits < days until reset × 1,200, EVENTUN drops to 250 a day and sends a push.

## Subscription alerts (owner, 2026-12-29)
Every run checks ElevenLabs (`account_get_usage`) and, when it fails, Hugging Face/Buffer. Send a push (in very simple Persian, first sentence = what is needed) when ElevenLabs remaining credits < days until reset × 1,200, when the tier is no longer paid, or when Buffer refuses the channel. Say: what is running out, how many days it still lasts for both accounts, which next plan or top-up would cover the month (look it up on https://elevenlabs.io/pricing at that moment, never from memory) and where to buy (subscription_url from `account_get_usage`, https://elevenlabs.io/app/subscription; Hugging Face https://huggingface.co/settings/billing; Buffer https://publish.buffer.com/settings/channels). Never buy anything yourself. The motzzeug 07:00 check already warns below 3,000 credits; do not send the same warning twice on one day.

## Daily volume and schedule (Europe/Berlin)

The daily routine runs at 02:00 Europe/Berlin and prepares and schedules all 3 posts for that same calendar day; Buffer publishes them automatically at the times below.
**1 Reel with voice + 2 Stories. No photo post, no carousel, no third story (owner, 2026-12-29).**
12:15 Story 1 (hook + question or reel teaser: "18:00: ...") · 18:00 Reel (dueAt **17:50**) · 20:00 Story 2 (soft CTA + link https://eventun.de)
Whenever a story, caption or scene names the time of the reel, it is **18:00**, never 17:50. `glass.py check` stops on other story times, a photo or the old reel time.

## Buffer limit
Free plan: at most 10 scheduled posts per channel (eventun.de has its own 10, motzzeug its own). Only ever schedule the current day, never ahead.

## Covers must never look alike
The reel covers (first scene) sit side by side in the profile grid. Every day the cover needs a different background colour than yesterday, a different main visual and a different headline. No cover look (background + visual) again within 14 days, no cover visual again within 3 days. The AI reel's first picture should differ from the last days in place, framing and colours too. `glass.py check` enforces the background and visual rules.

## Stories are short videos with music (from 2026-12-24)
Stories are rendered as 7 s animated videos with our own music (`glass.py story DATE`). The Reel plus 2 stories are the videos of the day. Instagram library music can only go on Reels and needs the channel connected to Buffer through Facebook Login; try search_instagram_audio on each run and use it for the Reel once it works. Never bake commercial songs into a video file.

## Music: never alike (owner, 2026-12-24)
tools/music.py has 23 styles (see STYLES). Pick by hand what fits the mood of each video: reel and 2 stories use three different styles, and no style from the last 3 days (`check` enforces both; `log` stores them). Examples: heist = mystery/puzzle, epic = drama, chiptune/funk/disco = humour, musicbox/gospel/swing = Christmas warmth, dnb/phonk/edm = energy, lofi/dreampop = calm CTA. Tracks follow the story: sparse start, groove from the first cut, breakdown before the payoff, full finale. December adds soft sleigh bells automatically. Add new styles or instruments now and then.

## Voice: every reel, whenever possible (owner, 2026-12-24)
Always try a German ElevenLabs voice; no voice only if the tools are missing, credits are short or it fails twice (then publish with music only and say so in the summary).
1. Load the tools with ToolSearch (`mcp__Elevenlabs_MCP__...`; the server can take a minute to connect). `account_get_usage`: since 2026-12-24 the account has the Starter plan (commercial licence, 40,000 credits a month, eleven_v4 about 0.5 credit per character). Check `tier`: if it is `free` again, voices may not be used commercially, so publish with music only and tell the owner by push. The account is shared with @motzzeug: EVENTUN uses at most 400 credits a day (one take of up to ~800 characters, never a second take), see "AI reel with realistic people". Never buy credits or change the plan.
2. Script = the scene `voiceover` lines joined (HUMOR.md: 60 to 80 words, short dry sentences, last line flows into the first). eleven_v4 tags for calm acting such as [trocken], [todernst], [ruhig], [seufzt], [kurze Pause], and one for the object that is only heard. No laughing tags on punchlines. `creative_generate_speech` with generations_count 1, one take only.
3. A dry, funny voice that fits the main person and the joke (see "Tone"), never the same two days running (`metadata.voice` = "Name (id)"): search `creative_list_voices(languages=["de"])` for conversational, characters, comedy, deadpan. No imitation of real people.
4. If the voice is longer than the reel: one cut per phrase (drops the pauses between sentences), `reel.voice_speed` at most 1.1 (faster ruins the timing of the jokes and the lips), shorten the pauses between lines but keep the one before the punchline, and split long scenes so each spoken joke gets its own scene. Still too long: the script has too many words. Read the word times from `creative_get_flow_run_status`, set `reel.voice_cuts` = [[from, to, at second in reel], ...] per sentence so each one lands on its scene (the payoff exactly on its scene). Whenever scene times change, copy them to `ai_reel.scenes` and run `check` again: the 03:30 step needs identical times. Push the reel first.
5. `creative_attach_reference_file` (raw URL of the reel, flow_id) -> `creative_add_flow_node` type sandbox, model eleven_sandbox, model_parameters {script: output of `glass.py mix DATE`, assets: {clip: {kind: video}, voice: {kind: audio}}, output: {filename: out.mp4, content_schema: {type: video}}, size: normal, timeout_seconds: 60} -> `creative_connect_flow_nodes` with target_port clip / voice -> `creative_run_flow_nodes` -> poll -> `upload_asset` with its download_url. (Files from `creative_execute_sandbox` have no download link: do not use it for the final file.)
If ElevenLabs is busy: first schedule the reel with music only, so the day is safe, finish the rest, then `send_later` 15 minutes and try the mix again, then swap the video with `edit_post`.

## Season
Until 31 December everything is Christmas / festive winter: Weihnachtsmarkt, Glühwein, Wichteln, Weihnachtseinkäufe, Raclette, holidays with friends and family, year-end gatherings. tools/glass.py adds lights, snow and sparkles. From 1 January remove the festive layer.

## Colours (strict)
NO dark, olive, forest or muddy green, also not as a blend (no gold glow on navy, no green tint on dark). No dark-green emojis (tree, champagne bottle, banknotes).
#22C55E / #34D399 bright green · #6366F1 indigo · #FF4D6D coral · #FACC15 gold · #F8FAFC snow · #0F172A midnight. Glassmorphism, bold sans, max 7 words per headline.

## Variety first: avatars are the exception (owner feedback 2026-12-23)
Avatar stickers (assets/stickers/) are NOT on every post. At most one story or reel scene per day, never on the reel cover; some days none at all. Everything else gets a different creative visual: "art" (receipt, bignum, checklist, notify, versus, gift; fields in art() in tools/glass.py), UI mockup, chat bubbles, big emoji. Avoid repeating yesterday's mix, and feel free to add new art types to glass.py. Example names show initials/no face unless an item sets "faces": true (that counts as its one avatar).

## Retention
- Reels motion-driven: kinetic words, animated UI, bouncy pop-ups, floating icons, falling snow. Meme layer in glass.py: `meme` (slam-in sticker caption, `meme_at` ms, `meme_y` 0-1), `react` (space-separated emojis rising like live reactions), `shake` (camera shake on the punchline, `shake_at` ms). Check that a meme sticker never covers text. Pattern interrupt every 2-3.5 s. 30-35 s.
- Double hook in the first 3 s, open loop in 0-3 s, answered only in the last 20% of the reel. Seamless loop: last spoken line flows into the first.

## Captions
- NEVER "send this to a friend", "Schick das …", "Markier …" or similar.
- Written in the same Gen Z voice as the reel (see "Tone"): short, funny, a bit of slang, emojis welcome.
- The text ENDS with a sharp, relatable, curiosity-driven question that invites a like and a comment. Nothing after it except hashtags (no signature).
- At most 5 high-impact German hashtags.

## Stories
Buffer cannot add tappable polls or sliders in automatic publishing: ask viewers to reply; never draw fake buttons.

## Compliance
Only true facts (rooms, expenses, fixed costs, who-owes-whom, chat, polls, PDF, CSV, 16 currencies/ECB, 2FA, invite link/QR, username-only sign-up, free, no ads/tracking, hosted in Germany). Never "1 tap". EVENTUN calculates the splits; users transfer the money themselves. Example names and amounts are labelled "Beispiel", arithmetic checked. Mockups are never passed off as screenshots. No invented statistics or community results. isAiGenerated: true on everything.

## Pillars (7-day cycle, 2026-12-27 = day 1)
1 & 4 group/bill humour · 2 & 5 problem -> solution demo · 3 etiquette debate · 6 feature spotlight · 7 recap / community question / behind the scenes.

## Files and steps
content/daily/DATE.json = whole package, see "Day file". content/content_history.json = date, topic, angle, pillar, hooks, engines, status: read first, never repeat topic, angle or hook. If content/drafts/DATE.json exists, it is the script for that day: copy it to content/daily/DATE.json, add voice, times and the Buffer ID, and change a line only if the new one is funnier.
    python3 tools/glass.py check DATE    # exit 0 required
    python3 tools/glass.py reel DATE     # look at frames of every scene
    python3 tools/glass.py story DATE    # 2 story videos; look at a frame of each
    python3 tools/glass.py mix DATE      # script for the voice mix
    python3 tools/glass.py md DATE
    python3 tools/glass.py log DATE      # after scheduling (scheduled | partial | failed)
Public media URL: https://raw.githubusercontent.com/eventun-social/eventun-social/<commit>/<path>

## Day file
Structure of content/daily/DATE.json (shortened: a real reel has 11 to 15 scenes that follow each other, 30 to 35 s together). Text fields and visuals of a scene or story: see the top of tools/glass.py.
```json
{
 "metadata": {"date": "2026-12-30", "pillar": "...", "primary_goal": "Comments", "language": "de", "topic": "...", "angle": "...", "theme": "...", "joke": "the joke retold in one sentence", "engines": ["gegner", "bild-luege"], "quote": "the line people will write in the comments", "voice": "Name (id)"},
 "reel": {
  "music": "funk",
  "scenes": [
   {"voiceover": "...", "bg": "gold", "emoji": "📦", "headline": "Max. 7 <i>Wörter.</i>", "meme": "...", "start": 0.0, "end": 2.6},
   {"voiceover": "...", "bg": "indigo", "mock": {"title": "...", "total": "...", "rows": [["Lea → Kai", "12,00 €"]]}, "headline": "...", "start": 2.6, "end": 5.8}
  ],
  "voice_cuts": [[0.14, 1.44, 0.0]],
  "voice_speed": 1.0
 },
 "stories": [
  {"time": "12:15", "bg": "mint", "emoji": "🫣", "headline": "...", "sub": "18:00: die ganze Fehde 🎬", "music": "heist"},
  {"time": "20:00", "bg": "gold", "emoji": "🧾", "headline": "...", "sub": "Raum auf, Ausgaben rein · eventun.de", "music": "lofi"}
 ],
 "captions": {"reel": {"text": "... endet mit einer Frage?", "hashtags": ["#..."]}},
 "ai_reel": {
  "status": "planned",
  "voice": {"source": "ElevenLabs", "flow_id": "...", "session_id": "...", "node_id": "...", "name": "Name (id)", "note": "Stimme schon bezahlt: wiederverwenden, keine neue erzeugen."},
  "fallback_reel": "reels/2026-12-30-reel.mp4",
  "buffer_reel_post": "ID of the reel post (17:50), after scheduling",
  "scenes": [
   {"start": 0.0, "end": 2.6, "talking": true, "framing": "selfie", "line": "= voiceover", "caption": "= headline", "meme": "...",
    "image_prompt": "raw unedited iPhone video frame, visible pores, uneven skin tone, flat boring daylight, ordinary mess in the background, vertical 9:16: large selfie of an ordinary 41-year-old woman, round face, broad nose, short straight black hair, slightly crooked glasses, plain coral sweater ...",
    "motion_prompt": "talks calmly to the camera, small nod, blinks"},
   {"start": 2.6, "end": 5.8, "talking": false, "heard": true, "line": "= voiceover", "caption": "= headline", "meme": null, "keep_rendered": true}
  ]
 }
}
```
