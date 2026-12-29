# EVENTUN Social — rulebook (updated 2026-12-29)

Replaces all earlier routines (docs-old-routine.md, render.py, reel.py, plan.json are not used).

## Brand
Eventun (eventun.de): group event planning and expense splitting. Audience 18-35, focus Gen Z (18-27). Witty, sharp, relatable, punchy, zero fluff. Everything public in natural **German** (du).

## Tone: Gen Z comedy first (owner, 2026-12-28)
From 2026-12-29 every package is **really funny** content for Gen Z, about everyday life in Germany. Funny beats informative: the product appears only as the punchline or the way out, never as a sales pitch.
- **Everyday Germany:** WG-Einkauf und Putzplan, Pfandflaschen-Diskussion, Döner- oder Lieferando-Sammelbestellung, Deutsche Bahn mit Verspätung auf dem Gruppentrip, Späti-Runde, Festival-Camp, Geburtstagsgeschenk sammeln, Streaming-Abo teilen, Mallorca/Ballermann mit 18+, Grillen im Park, Shisha-Bar-Rechnung, "Ich zahl dich morgen zurück". Seasonal hooks still apply (until 31.12 festive).
- **Formats that work:** POV, "Niemand: / Ich:", "Typen von …", Mini-Sketch with 2-3 characters, fake documentary / nature-film voice about the WG, news-anchor parody, overdramatic slow-motion, plot twist at the end. Each reel is a tiny story with a punchline, not an explainer.
- **Language:** natural youth slang, used the way people really talk, not in every word: digga, alter, bro, safe, wild, lost, cringe, sus, no cap, lowkey, Ehrenmann/Ehrenfrau, bodenlos, gönn dir, flex, Aura, "ich kann nicht mehr", "wer hat gefragt". Short, fast sentences, exaggeration, self-irony. No swearing beyond "alter/digga", no insults, nothing mocking groups of people (origin, gender, looks, religion), no alcohol pressure, nothing aimed at minors.
- **Very animated:** every scene moves: kinetic words that bounce/shake, emoji reactions popping in, zooms on the punchline, meme-style captions ("*schaut weg*", "Ehm… 👀"), fast cuts every 2-3 s, a visual gag on the payoff. Stories too: one joke each.
- **Voices:** funny character voices, not neutral narrators: overdramatic movie-trailer voice, gossip/"Tratsch" voice, tired WG mum, hyped streamer, nature-documentary narrator, sleepy/lost bro. Lots of eleven_v4 tags: [lacht], [kichert], [genervt], [übertrieben dramatisch], [flüstert], [seufzt], [schreit fast]. Still never imitate a real person, and still a different voice every day.
- Compliance below still applies in full: EVENTUN calculates, people transfer themselves; example names/amounts marked "Beispiel"; no invented stats; no "1 tap".

## Level up: absurd shitpost humour (owner feedback 2026-12-28, the 28.12 WG-Doku was "not funny enough")
The owner wants it MUCH funnier and weirder: everyday German stuff, roasted, with lots of nonsense talk ("einfach Scheiße labern"). What was wrong on 28.12: too much story setup, a calm narrator, too much product, jokes only every few scenes. From 2026-12-29:
- **A joke in EVERY scene, no exceptions.** Before rendering, read the script scene by scene and ask "would a 20-year-old laugh or send a 💀 here?" Rewrite every scene that is only setup or information.
- **Absurd escalation:** start with a tiny normal thing, blow it up into something ridiculous (Pfandautomat nimmt die Flasche nicht → persönliche Fehde → "der Automat hat mich blockiert"; WG-Joghurt weg → Tatort-Ermittlung mit Absperrband; Bahn "Verzögerungen im Betriebsablauf" → Leben neu planen, Kinder bekommen, immer noch am Gleis). Wrong-scale comparisons, fake-serious statistics framed as obvious jokes ("Studien zeigen: niemand"), random non-sequiturs, unhinged inner monologue, talking objects (der Pfandbon, der Kühlschrank, die Gruppenkasse spricht).
- **Relatable Germany ammo:** Pfandautomat, Sonntag alles zu, Bürgeramt-Termin, Hausflur-Zettel vom Nachbarn, Paket beim Nachbarn, Mülltrennung-Panik, Kassiererin im Speedrun-Modus beim Einpacken, "Nur Barzahlung" beim Döner, Ruhezeiten, WG-Kühlschrank-Diebe, Bahn, Spätzünder in der Gruppe, Mama ruft während der Party an, Vermieter-Mails, Geburtstagsgeschenk-Sammeln wo keiner antwortet.
- **Talk nonsense on purpose:** rambling, overconfident, wrong conclusions, fake life advice, "Ich hab mal nachgedacht und…" followed by something stupid. Slang dense but natural. Mild words like "Scheiße", "krass", "verdammt" are OK now and then; still no hard swear words, no insults, nobody's group/looks/origin/religion/gender as a punchline, no drugs/alcohol pressure, nothing sexual, nothing aimed at minors.
- **Product last, tiny, still funny:** EVENTUN only in the last 1-2 scenes (max 1 sentence spoken), ideally as part of the joke ("Sogar der Pfandautomat hat 'nen EVENTUN-Raum"). The rest is pure comedy. Captions: shitpost tone, first line is a joke on its own, product max one sentence.
- **Voice delivery:** fast, unhinged, big emotion swings within a sentence: [schreit fast] → [flüstert] → [lacht hysterisch] → [völlig ernst]. Prefer hyped/young/comedic character voices over calm narrators; one voice may play several characters ([piepsig], [tief und bedrohlich], [als Pfandautomat, roboterhaft]). Keep sentences very short so the cuts land.
- **Visual gags:** meme stickers on almost every scene, shake on every punchline, react emojis on reactions, a big "💀" / "???" / "NEIN." smash-cut scene, fake "BREAKING NEWS" or "TATORT" tags, zoomed-in reaction faces (emoji).
- Hooks in the first second must be weird enough to stop the scroll ("Der Pfandautomat hat mich heute emotional verletzt.").

## AI-animated reel from Hugging Face (owner, 2026-12-29)
The owner finds the code-rendered reels not attractive enough. From 2026-12-29 the 18:30 reel is an **AI-animated cartoon reel**: talking 3D-cartoon characters (Pixar-like, bright colours), lip-synced to the ElevenLabs voice, made with LTX-2.5 (`naicoi/ltx25-image-audio-to-video`) and images from Hugging Face, on the owner's Hugging Face PRO quota.
- **motzzeug first.** The PRO GPU quota (about 40 min a day) is shared with the account @motzzeug, which always has priority. The AI reel for EVENTUN is built in the motzzeug session's nightly step at 03:30, after motzzeug's own reel, with whatever quota is left. It never buys GPU time and never touches motzzeug's posts.
- **Split of work:** this routine (02:00) still writes the whole package and schedules photo, 3 stories and a code-rendered fallback reel at 18:30, and writes `ai_reel` into content/daily/DATE.json: per scene the spoken line, a short German caption, an image prompt and a motion prompt (one recurring main character described the same way in every scene, talking objects as extra characters), plus the voice's ElevenLabs flow_id/session_id. The 03:30 step makes one clip per scene, cuts in the same voice (never a second voice take), adds captions/meme stickers, and swaps the video of the 18:30 Buffer post (`edit_post` on `buffer_reel_post`). If the quota runs out or quality fails, the fallback reel stays. Then it sets `ai_reel.status` to done/fallback.
- **Product scenes stay rendered:** the EVENTUN mockup scene (`keep_rendered`) is cut from the fallback reel, never AI-generated, so numbers and UI stay exact.
- **Stories:** with quota left after the reel, the 03:30 step may also swap story 2 (16:00) and story 3 (20:00) for one short AI clip each (same joke, same caption). Order of priority: motzzeug > EVENTUN reel > EVENTUN stories.
- **Image rules:** no real people, no celebrity or politician likeness, no logos or brand marks, no text in generated images (captions are added afterwards), never dark/olive green, festive until 31.12.
- **Humour (owner, 2026-12-29):** besides everyday Germany: light satire about how Germany works (Bürokratie, Faxgerät, Digitalisierung, Bürgeramt, Bahn, Formulare, "das haben wir schon immer so gemacht"), and friendly generation jokes (Boomer vs Millennial vs Gen Z: WhatsApp-Sprachnachrichten, Daumen-hoch-Emoji, Facebook, "früher war alles besser"). Never name, show or imitate real politicians or parties, no party-political messages, no mocking of groups; generations are teased lovingly, nobody is insulted.
- **Voice budget (shared ElevenLabs account, Starter 40,000/month):** EVENTUN at most 400 credits a day (one take, ~800 characters), so that motzzeug keeps about 800 a episode. If remaining credits < days until reset × 1,200, EVENTUN drops to 250 a day and sends a push.

## Subscription alerts (owner, 2026-12-29)
Every run checks ElevenLabs (`account_get_usage`) and, when it fails, Hugging Face/Buffer. Send a push (in very simple Persian, first sentence = what is needed) when ElevenLabs remaining credits < days until reset × 1,200, when the tier is no longer paid, or when Buffer refuses the channel. Say: what is running out, how many days it still lasts for both accounts, which next plan or top-up would cover the month (look it up on https://elevenlabs.io/pricing at that moment, never from memory) and where to buy (subscription_url from `account_get_usage`, https://elevenlabs.io/app/subscription; Hugging Face https://huggingface.co/settings/billing; Buffer https://publish.buffer.com/settings/channels). Never buy anything yourself. The motzzeug 07:00 check already warns below 3,000 credits; do not send the same warning twice on one day.

## Daily volume and schedule (Europe/Berlin)

The daily routine runs at 02:00 Europe/Berlin and prepares and schedules all 5 posts for that same calendar day; Buffer publishes them automatically at the times below.
1 single photo post + 1 animated Reel with voice + 3 Stories (never more than 3 stories a day).
**No carousels any more (owner, 2026-12-24): the feed post is exactly ONE photo, nothing to swipe.** It must work alone: strong headline, one strong visual, payoff in the image, caption or reel (never "slide 7" or "swipe").
12:15 Story 1 (hook + question) · 14:00 Photo · 16:00 Story 2 (humour / UI mockup / reel teaser) · 18:30 Reel · 20:00 Story 3 (soft CTA + link https://eventun.de)

## Buffer limit
Free plan: at most 10 scheduled posts per channel (eventun.de has its own 10, motzzeug its own). Only ever schedule the current day, never ahead.

## Covers must never look alike
The photo and the first reel scene sit side by side in the profile grid. Every day they need: different background colour, different main visual, different headline. No cover look (background + visual) again within 14 days, no cover visual again within 3 days, and today's photo background differs from yesterday's reel cover. `glass.py check` enforces this.

## Stories are short videos with music (from 2026-12-24)
Stories are rendered as 7 s animated videos with our own music (`glass.py story DATE`). The Reel plus 3 stories are the videos of the day. Instagram library music can only go on Reels and needs the channel connected to Buffer through Facebook Login; try search_instagram_audio on each run and use it for the Reel once it works. Never bake commercial songs into a video file.

## Music: never alike (owner, 2026-12-24)
tools/music.py has 23 styles (see STYLES). Pick by hand what fits the mood of each video: reel and 3 stories use four different styles, and no style from the last 3 days (`check` enforces both; `log` stores them). Examples: heist = mystery/puzzle, epic = drama, chiptune/funk/disco = humour, musicbox/gospel/swing = Christmas warmth, dnb/phonk/edm = energy, lofi/dreampop = calm CTA. Tracks follow the story: sparse start, groove from the first cut, breakdown before the payoff, full finale. December adds soft sleigh bells automatically. Add new styles or instruments now and then.

## Voice: every reel, whenever possible (owner, 2026-12-24)
Always try a German ElevenLabs voice; no voice only if the tools are missing, credits are short or it fails twice (then publish with music only and say so in the summary).
1. Load the tools with ToolSearch (`mcp__Elevenlabs_MCP__...`; the server can take a minute to connect). `account_get_usage`: since 2026-12-24 the account has the Starter plan (commercial licence, 40,000 credits a month, eleven_v4 about 0.5 credit per character). Check `tier`: if it is `free` again, voices may not be used commercially, so publish with music only and tell the owner by push. The account is shared with @motzzeug: EVENTUN uses at most 400 credits a day (one take of up to ~800 characters, never a second take), see "AI-animated reel". Never buy credits or change the plan.
2. Script = the scene `voiceover` lines joined: hook in the first second, short spoken sentences, humour, suspense, a pause or whisper before the payoff, answer in the last 20 %, last line flows into the first. eleven_v4 tags such as [flüstert], [lacht], [begeistert], [dramatisch]. `creative_generate_speech` with generations_count 1, one take only.
3. A funny character voice that fits the joke (see "Tone"), never the same two days running (`metadata.voice` = "Name (id)"): search `creative_list_voices(languages=["de"])` for characters, comedy, animation, hyped creators, dramatic trailer voices. No imitation of real people.
4. If the voice is longer than the reel: one cut per phrase (drops the pauses between sentences), `reel.voice_speed` up to 1.25 (fast comedy pace is fine), and split long scenes so each spoken joke gets its own scene. Read the word times from `creative_get_flow_run_status`, set `reel.voice_cuts` = [[from, to, at second in reel], ...] per sentence so each one lands on its scene (the payoff exactly on its scene). Push the reel first.
5. `creative_attach_reference_file` (raw URL of the reel, flow_id) -> `creative_add_flow_node` type sandbox, model eleven_sandbox, model_parameters {script: output of `glass.py mix DATE`, assets: {clip: {kind: video}, voice: {kind: audio}}, output: {filename: out.mp4, content_schema: {type: video}}, size: normal, timeout_seconds: 60} -> `creative_connect_flow_nodes` with target_port clip / voice -> `creative_run_flow_nodes` -> poll -> `upload_asset` with its download_url. (Files from `creative_execute_sandbox` have no download link: do not use it for the final file.)
If ElevenLabs is busy: first schedule the reel with music only, so the day is safe, finish the rest, then `send_later` 15 minutes and try the mix again, then swap the video with `edit_post`.

## Season
Until 31 December everything is Christmas / festive winter: Weihnachtsmarkt, Glühwein, Wichteln, Weihnachtseinkäufe, Raclette, holidays with friends and family, year-end gatherings. tools/glass.py adds lights, snow and sparkles. From 1 January remove the festive layer.

## Colours (strict)
NO dark, olive, forest or muddy green, also not as a blend (no gold glow on navy, no green tint on dark). No dark-green emojis (tree, champagne bottle, banknotes).
#22C55E / #34D399 bright green · #6366F1 indigo · #FF4D6D coral · #FACC15 gold · #F8FAFC snow · #0F172A midnight. Glassmorphism, bold sans, max 7 words per headline.

## Variety first: avatars are the exception (owner feedback 2026-12-23)
Avatar stickers (assets/stickers/) are NOT on every post. At most one feed image (photo or reel scene) and one story per day, never on both covers; some days none at all. Everything else gets a different creative visual: "art" (receipt, bignum, checklist, notify, versus, gift; fields in art() in tools/glass.py), UI mockup, chat bubbles, big emoji. Avoid repeating yesterday's mix, and feel free to add new art types to glass.py. Example names show initials/no face unless an item sets "faces": true (that counts as its one avatar).

## Retention
- Reels motion-driven: kinetic words, animated UI, bouncy pop-ups, floating icons, falling snow. Meme layer in glass.py: `meme` (slam-in sticker caption, `meme_at` ms, `meme_y` 0-1), `react` (space-separated emojis rising like live reactions), `shake` (camera shake on the punchline, `shake_at` ms). Check that a meme sticker never covers text. Pattern interrupt every 2.5-3.5 s. 15-35 s.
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
content/daily/DATE.json = whole package (copy the structure of 2026-12-24.json: photo, reel, 3 stories, captions.photo, captions.reel). content/content_history.json = date, topic, angle, pillar, hooks, status: read first, never repeat topic, angle or hook.
    python3 tools/glass.py check DATE    # exit 0 required
    python3 tools/glass.py images DATE   # one photo; look at it
    python3 tools/glass.py reel DATE     # look at frames of every scene
    python3 tools/glass.py story DATE    # 3 story videos; look at a frame of each
    python3 tools/glass.py mix DATE      # script for the voice mix
    python3 tools/glass.py md DATE
    python3 tools/glass.py log DATE      # after scheduling (scheduled | partial | failed)
Public media URL: https://raw.githubusercontent.com/eventun-social/eventun-social/<commit>/<path>
