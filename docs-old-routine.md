# EVENTUN Social

Automated daily Instagram content for EVENTUN (eventun.de), scheduled via Buffer every day: story at 10:00, feed post at 15:00, second story at 20:00 (Europe/Berlin), in German.

## Files
- `tools/render.py` renders images. `python3 tools/render.py --entry N --date YYYY-MM-DD` writes `posts/<date>-post.png` (1080x1350), `stories/<date>-story.png` and `stories/<date>-story2.png` (1080x1920).
- `assets/logo.png` is the EVENTUN logo used as the brand signature on every image.
- `content/plan.json` is the content queue. Each entry has `post`, `story` (10:00) and `story2` (20:00); the two stories of a day use different templates and completely different texts. `content/state.json` holds `next` (index of the next unused entry) and a `log`.
- Public image URL: `https://raw.githubusercontent.com/eventun-social/eventun-social/main/<path>`.

## Post templates (`post.template`) and fields
All posts also take `palette` (neon, night, sunset, cream, violet, mint) and `caption`. In text fields, wrap the highlighted words in `<i>...</i>`.
- `text`: `kicker` (optional), `text`, `sub` (optional)
- `bigword`: `kicker`, `word` (max 7 chars, e.g. "FAIR."), `sub`
- `pov`: `text` (shown after a "POV:" label)
- `chat`: `group`, `bubbles` [[name, message, "l"|"r"], ...] (3 bubbles, the last "r" is "You" mentioning EVENTUN), `text`
- `versus`: `text`, `bad` [3 short items], `good` [3 short items]
- `notify`: `kicker`, `text`, `notes` [[title, body, time], 2 items] (in-room updates; never claim push notifications)
- `checklist`: `kicker`, `text`, `items` [3 items]
- `wanted` (funny WANTED poster): `name`, `crime`, `seen`, `reward`, optional `charge` (default "FOR NOT PAYING BACK")
- `breaking` (fake news style): `headline`, `ticker`
- `receipt` (funny receipt): `title`, `items` [[label, value], 4 rows], `total`, `text`
- `meme` ("Nobody: / Me:" format): `setup` [2–3 short lines], `punch`

## Scene templates (work as post AND story, any palette) — `tools/scenes.py`
Every scene takes `palette`, `text` (headline with `<i>` highlight), optional `kicker`, plus:
- `nutrition`: `serving`, `rows` [[label, value] x4–5], optional `foot` (footnote line)
- `boarding`: `from`, `to`, `fields` [[key, value] x3]
- `player`: `song`, `artist`
- `search`: `query`, `suggestions` [3, last one highlighted]
- `pizza`: `names` [4–6 short names]
- `scoreboard`: `left`, `right`, `ls`, `rs`, `status`
- `sticky`: `notes` [4, last one is the EVENTUN answer]
- `horoscope`: `title` (optional), `signs` [[name, text] x2–3]
- `quiz`: `options` [4, last one is the EVENTUN answer]
- `tripmap`: `stops` [3–4 short labels], `tag`
- `week`: `days` [7 short notes, last is the EVENTUN fix]
- `slider`: `question`, `left`, `right`
- `thought`: `name`, `handle` (fictional), `quote`
- `countdown`: `steps` [3]
- `forecast` (weather app widget): `place`, `now` [icon, condition], `days` [[day, icon, text] x3, last one is the EVENTUN fix, highlighted]; icons: sun, cloud, rain, storm, snow
- `advent` (Adventskalender): `day` (the open door, e.g. today's date), `surprise` (text behind the open door = the EVENTUN fix, `<i>` = yellow marker), optional `rows` (3 for posts, 4 for stories), optional `label` (default "TÜRCHEN <day>")

## Story templates (`story.template`)
`lines` is a list of short lines (max ~14 characters each); wrap the highlighted line in *stars*.
- `ring` (+ `badge`, e.g. "50/50", "1:1", "€ ÷ 4"), `phone`, `ticket`, `arch`, `glass`
- `choice`: `lines` (question) + `options` [old way, "EVENTUN"]
- `excuses`: `excuses` [3 funny excuses, crossed out] + `lines`

## IMAGE QUALITY — NEVER BLURRY OR PIXELATED (user rule 2026-12-19)
- Emojis are rendered as VECTOR graphics: tools/emojifont.py links assets/emoji/NotoColorEmoji-vector.woff2 (family 'EVEmoji') into every page and the renderers wait for the font. Never bypass render.py/reel.py, never use the system 'Noto Color Emoji' bitmap font, emoji PNGs or any small raster image scaled up.
- Raster images (logo etc.) may only be shown at or below their native size (assets/logo.png is 512 px).
- Before publishing, zoom into the biggest emoji/motif of every image and reel scene (crop ~700 px and view it): edges must be sharp. If anything looks soft, pixelated or blocky, fix it before scheduling.

## HERO TEMPLATES — DEFAULT FOR EVERY POST AND STORY (tools/hero.py)
The user found small motifs on big empty backgrounds weak. Since 2026-12-18 every post, story and story2 uses a HERO template, and every reel has at least 2 HERO scenes. HERO = one big idea that FILLS the canvas: the motif covers about two thirds of the image, the words are huge and auto-fitted to the full width, strong colour, logo + EVENTUN wordmark on top, eventun.de at the bottom (stories: big pill). All looks work (glow, paper, poster, pop, magazine, split), Christmas decoration is added automatically in December.
- `hero` {emoji, text, sticker?} — giant emoji on a colour disc + 1–4 huge words below ("|" = line break), optional sticker ≤ 2 words. Example: 🧾 + "Kassensturz|<i>gelöst.</i>", sticker "Wer zahlt?"
- `heroword` {text, emoji?} — pure typography poster: 1–3 lines split with "|", each line fills the width (1–2 words per line). Example: "Wer|<i>zahlt?</i>" + 🎁
- `heromath` {parts:[3 emojis], result, fix:["EVENTUN", emoji], word?} — stacked emoji equation: 🍷 + 🌭 + 🎠 = 😵‍💫 / [EVENTUN = 😌 Fair.]
- `herosplit` {before:[emoji, word], after:[emoji, word], labels?} — two-tone before/after (story: top/bottom, post: left/right), word of the "before" side crossed out. Words ≤ 2 each.
Reel scenes with the same names and fields (`"type":"hero"` etc.) animate the same designs. Recommended reel: cover → beats → heromath or herosplit → hero → cta.
Emoji choice: only emojis that clearly match feasts, food, money, groups, travel or feelings (🍷🎁🍕🧾💸🎄🌭🎠😵‍💫😌🤯📱). No people-in-costume or ambiguous emojis (e.g. no 👯).
Rotate the 4 HERO templates so neighbouring pieces differ; the old scene/post templates may still be used occasionally for variety (max 1 per day, and only with ≤ 6 words).
Check every rendered image: motif big, no overlap of text with emoji/badge/brand, nothing cut off.

## MINIMAL TEXT — MARKETING RULES (most important design rule)
People decide in under 3 seconds. Every image and every reel scene carries ONE message, told mainly by a picture (emoji, symbol, object, app logo, contrast), with very few words. All explanations go into the caption, never onto the image.
- Word limits (visible words, enforced by `tools/textcheck.py` → exit 1): post ≤ 10, story ≤ 12, reel scene ≤ 8 (cover lines + bar ≤ 10, app mock ≤ 12, chat ≤ 3 bubbles / 14 words). Aim lower: the best pieces have 3–6 words.
- Headline ≤ 6 words, ideally a twist/curiosity gap or a punchline ("Weihnachtsmarkt, gelöst.", "Sammelgeschenk? Easy.").
- One focal point, big and centred; strong contrast; lots of empty space; no paragraphs, no lists of more than 3 items, no small print.
- Prefer the visual templates: `equation` (emoji math: 🍷 + 🥞 + 👯 = 🤯 / EVENTUN = 😌), `emoji` (one giant emoji + tiny sticker label), `beforeafter` (😵‍💫 Zettel → 😌 Alles klar), `bigword`, `boarding`, `slider`, `countdown`, `advent`. Text-heavy templates (receipt, horoscope, nutrition, checklist, quiz, sticky, week, scoreboard, excuses, steps, features, chat, app) only with ≤ 3 items of ≤ 3 words each — and at most twice a week.
- Reels: kinetic, word-light storytelling. Use the scene types `beats` (one big word per beat, ≤ 5 words, the last one highlighted), `equation`, `emoji`, `beforeafter`, `bigword`, `hook` (≤ 3 lines of ≤ 3 words); use `chat`/`app`/`features`/`quiz`/`excuses`/`steps` sparingly and short. A good reel: cover → beats (problem) → equation/beforeafter (twist) → emoji or app (solution) → cta.
- Marketing methods to rotate: problem → twist → solution; curiosity gap; pattern interrupt (unexpected emoji math); before/after; relatable everyday situation; social cue ("Markier…") in the caption; one clear CTA (eventun.de / Link in Bio).

New templates (posts + stories, all looks): `equation` {parts, result, fix?, text}, `emoji` {emoji, label?, text}, `beforeafter` {before:[emoji,word], after:[emoji,word], labels?, text}.
New reel scenes: `beats` {words, beat?}, `equation` {parts, result, fix?, text?}, `emoji` {emoji, text?, label?}, `beforeafter` {before, after, labels?}.
Big text is auto-fitted: images shrink any headline/word that would overflow its box; reel `beats` words are fitted one by one.

## TEXT VARIETY — MANDATORY
- Every text (headlines, story lines, scene texts, chat bubbles, quiz options, cover lines + bar, CTA lines, caption hooks AND caption CTAs) is written fresh every day. No phrase of 3+ words may repeat from the last 21 days, and avoid recurring buzzwords (e.g. "fair geteilt", "Drama", "Kevin", "quitt", "ohne Streit") — find new images, jokes and words.
- Captions: the CTA line is newly written each day (same intent allowed: link in bio / tag a friend / save / follow / comment a keyword), never copied from a previous day. Only the signature "— EVENTUN · Tune your events, balance your life." stays fixed.
- Fixed UI elements rotate automatically (CTA sub-lines, magazine taglines and cover lines use rotating TRUE facts: kostenlos, ohne Werbung, ohne E-Mail, ohne Tracking, gehostet in Deutschland, 16 Währungen/EZB-Kurse, PDF-Bericht, CSV-Export, Einladen per Link/QR-Code, Gruppenchat, Umfragen, Fixkosten, 2FA). Don't set reel cta "sub" unless it is a fresh line.
- Run `python3 tools/textcheck.py N` before rendering. REPEATED PHRASES must be rewritten (exit code 1 = not allowed to publish); OVERUSED WORDS should be replaced.

## LOOKS — art directions (tools/looks.py) — MANDATORY VARIETY
Every post, story, story2 and reel gets a `"look"`. In December EVERY look automatically carries clear Christmas decoration in its own style (glow/split: glowing fairy lights + baubles + snow; paper: twine with paper-cut fir trees, stars and baubles; poster: flat graphic light garland + baubles + big snowflakes; pop: comic outlined lights + baubles + snowflakes; magazine: golden lights + baubles + sparkles + snow) — Christmas must be visible on every piece until 30 Dec, New Year on 31 Dec/1 Jan. The look changes the whole visual language (background, typography, highlight style, brand placement, CTA, seasonal decoration), the `"palette"` picks the colour family (xmas, pine, frost, midnight, neon, violet, night, sunset, cream, mint).
- `glow` — dark neon gradients + light orbs, Inter (original style; fairy-light garland in December)
- `paper` — warm paper with grain, washi tape, doodle stars, Lora serif with marker highlights, rubber-stamp logo, handwritten-style "→ eventun.de"
- `poster` — Swiss poster: flat bold colour + grid, huge condensed UPPERCASE type, meta bar "EVENTUN · Nº <day> · <month>", black full-width CTA bar
- `pop` — comic / neo-brutalism: halftone dots, starbursts, black outlines, hard offset shadows, sticker logo
- `magazine` — magazine cover: big serif masthead EVENTUN, dateline, cover lines (KOSTENLOS / OHNE WERBUNG / OHNE E-MAIL), barcode, cinematic light
- `split` — two-tone colour split, Poppins, vertical brand line (only posts/stories with a SCENE template; not for reels or text-only post templates — falls back automatically)
Rules:
- The 4 pieces of one day use at least 3 different looks; `glow` at most once per day.
- The same slot (10:00 story, post, reel, 20:00 story) never has the same look two days in a row; rotate through all looks over the week.
- Old story templates (ring, phone, ticket, arch, glass, choice, notify, excuses) are glow-only; prefer scene templates with a non-glow look for stories.
- Within one look, still vary palette, template and composition; the feed grid must look like a varied, high-end magazine, never like the same template again.
- Reels: EVERY SCENE automatically gets its own look AND palette (tools/reel.py vary_scenes: neighbouring scenes never share look or palette, seeded per day); the reel `"look"` sets the cover's look; a scene may set its own look/palette; `"look_mode":"single"` only if a one-style reel is really intended; transitions between scenes are automatic and varied (xfade: slide, wipe, circle, zoom, radial ... seeded per day). Vary the scene ORDER and scene types every day (not always cover → X → app → cta): use hooks, chat, breaking, quiz, excuses, steps, features, bigword, app in changing combinations; the app mock at most every second reel.
- After rendering, LOOK at every image/frame: text must be fully readable on its background (especially highlights), nothing cut off or overlapping. If a look/palette combination is weak, switch palette or look and render again.
- Marketing criteria for every piece: one clear message, scroll-stopping hook in the first glance (big type, emotion, curiosity or humour), a relatable everyday situation, one true EVENTUN benefit, visible brand, clear CTA (eventun.de / Link in Bio), strong contrast and hierarchy.

## Marketing rules
- SEASON (automatic): `tools/season.py` adds a festive layer to every post, story and reel based on `--date`: 1–30 December = Christmas (fairy lights, baubles, snow, sparkles; snow falls and lights twinkle in reels), 31 Dec – 1 Jan = New Year (gold lights, fireworks, confetti). Nothing to do for it. A spec can set `"season": "none"` to switch it off.
- DECEMBER CONTENT (until 31 Dec): make every post, story and reel Christmas / winter / New Year themed and still funny: Wichteln, Weihnachtsmarkt & Glühwein, Geschenke für die Familie, Weihnachtsfeier, Weihnachtsessen, Skiurlaub, Silvesterparty, gute Vorsätze. Prefer the winter palettes `xmas` (deep red + gold), `pine` (fir green + gold), `frost` (icy blue), `midnight` (night blue + gold), mixed with the brand palettes `neon` and `violet`; avoid `sunset`, `cream`, `mint`, `night` in December. Never the same palette two days in a row. Reel app items may take a 4th field = category (e.g. ["Lea","Glühwein","36 €","Getränke"]).
- LANGUAGE: since 2026-12-12 everything is in GERMAN: image texts, story lines, reel texts and captions. Before rendering, check plan[N]: any field still in English must be rewritten into natural, funny German (adapt jokes and wordplay, don't translate literally). Captions use German CTAs (e.g. „👉 Link in der Bio. Dein Geldbeutel sagt danke.“, „👯 Markier die Person, um die es geht.“, „💾 Speicher dir das für den nächsten Gruppentrip.“, „➕ Folg @eventun.de für tägliche Geld-Drama-Vorbeugung.“, „💬 Schreib „RAUM“, wenn deine Gruppe das braucht.“, „🔗 Kostenlos auf eventun.de – Link in der Bio.“), keep the signature „— EVENTUN · Tune your events, balance your life.“ (brand motto stays English) and use 12 German hashtags per theme (e.g. #eventun #kostenteilen #gruppenreise #reisenmitfreunden #wg #wgleben #mitbewohner #studentenleben #freunde #geldsparen #datenschutz #madeingermany #lifehacks #humor; reels add #reels). Template labels are already German.
- Tone: funny, cheeky, surprising and relatable. Use memes, fake news, wanted posters, receipts, POVs and everyday group situations (trips, flatshares, birthdays, festivals, dinners, family). Make people laugh, tag friends and get curious about EVENTUN. Humour is always friendly: never mean, offensive or about real people.
- Every post, story and reel is labelled as AI-generated in Instagram (Buffer `metadata.instagram.isAiGenerated: true`).
- Every caption: hook line (scroll-stopper, 1 emoji max) → 1–2 sentences of value → one call to action (rotate: link in bio, save, tag a friend, follow @eventun.de, comment) → signature "— EVENTUN · Tune your events, balance your life." → 12 hashtags from the theme set (travel, flat, party, privacy, general).
- Maximum variety: never reuse a post template within 7 days or a story template within 4 days, never the same palette two days in a row, and stories also use all palettes and scene templates.
- At least once a week, invent a completely NEW scene layout (a new function in `tools/scenes.py`, registered in `SCENES`, documented here) based on a fresh, funny idea (e.g. a parking ticket, a weather forecast, a menu, a tier list, a lab report, a movie poster, a chat with a lock screen, a museum label, a job ad), render it, check it visually and use it.
- German only (natural, witty, colloquial du-form; correct umlauts and German quotation marks „…“). Only true facts: free, no ads, no tracking, sign-up with username only (no email, no phone), group rooms, expenses, automatic who-owes-whom, polls, chat, currency conversion with ECB rates, hosted in Germany with an encrypted database. Never invent user numbers, ratings, testimonials, prices or features (e.g. no push notifications, no payments inside the app).
- When the plan runs out, append 30 new entries in exactly this format and quality, each with post, story and story2. Never reuse a headline, story line or caption hook that already exists anywhere in plan.json.

## VIDEO METHODS — MANDATORY FOR EVERY REEL (user rule since 2026-12-19)
Every reel uses all three methods. `tools/reel.py` refuses to render a reel without them (check_methods).
- OPEN LOOP: scene 2 (or 3) is `{"type":"loop", "text":"<question ≤ 6 words, <i> highlight>", "emoji":"…", "tag":optional pill (default "AUFLÖSUNG AM ENDE")}` — it opens a question that is ONLY answered at the end. The reel spec sets `"payoff": <index of the scene that closes the loop>` (usually the cta, e.g. "Auflösung: <i>…</i>"). A yellow progress bar runs along the top edge from the end of the cover to the last frame (automatic) so viewers see the answer coming.
- PATTERN INTERRUPT: at least one `{"type":"interrupt", "word":"<1–2 words, e.g. HALT!, MOMENT., STOPP.>", "emoji":"…"}` in the middle (never first after the cover, never last): ~1 s hard break with yellow colour flip, strobe and glitch shake, joined by hard white flash cuts. Vary word + emoji daily (textcheck).
- RETENTION EDITING (automatic): every animated scene has a punch-in at the cut + slow push (no static frame except the cover), fast cuts (0.2 s transitions, 0.08 s flash around interrupts), snappier reading window (2.6–4.8 s per scene), a new visual every scene. Keep each scene to ONE beat; the total reel ≈ 15–22 s.
Recommended order: cover → loop → beats → interrupt → heromath/herosplit → hero → cta (payoff). Vary order of the middle scenes daily.

## VOICEOVER (ElevenLabs) — user wish since 2026-12-19
About every second reel (not all) gets a German voiceover from ElevenLabs; creative and different every time (voice, mood, script). Only possible when the ElevenLabs connector tools (mcp__Elevenlabs_MCP__*) are in the session; otherwise skip and note it in the log.
- Budget: free plan, 10,000 characters per month. Keep the script ≤ 200 characters (1 take, `generations_count: 1`), check `account_get_usage` first; skip when < 600 left.
- Script: speaks the reel's story in the scene order and closes the open loop at the end ("Auflösung: …"). eleven_v4 with German audio tags like [amüsiert], [flüsternd], [laut], [ruhig]. Only true facts.
- Voices: pick a German voice with `creative_list_voices(languages=["de"])` and rotate (e.g. Fiete Waterkant – witty, Silke – soft understatement, Leon – upbeat creator, Julian – energetic, Christian – calm explainer, Alexandro – warm). Never the same voice two reels in a row; log the voice.
- Mixing (the workspace cannot download ElevenLabs/Buffer files, so mixing happens in ElevenLabs): attach the pushed reel (raw GitHub URL with commit hash) with `creative_attach_reference_file` to the speech flow, add a `sandbox` node (eleven_sandbox, inputs clip=video, voice=audio, output out.mp4) whose ffmpeg script cuts the voiceover into sentences using the returned word timestamps and places each sentence on its scene with `atrim` + `adelay` (scene starts = cumulative scene durations minus the xfade overlaps printed by reel.py: 0.2 s after the cover, 0.22 s normally, 0.08 s around interrupts), music at volume ≈ 0.32, voice ≈ 1.5, `alimiter`, `-c:v copy`. Run it, then `upload_asset` the sandbox output's download_url straight into Buffer and use that asset for the reel. Log the voice, the script and the flow id.

## Reels (daily at 18:00)
`python3 tools/reel.py --entry N --date <date>` renders `plan[N].reel` to `reels/<date>-reel.mp4` (1080x1920, 30 fps, H.264 + generated music, ~10–18 s).
`--frames <dir>` writes two still frames per scene for a quick visual check before the full render.
A reel: `{"palette", "music": "<style>", "caption", "scenes": [...]}`. Music comes from `tools/music.py`: an original track generated for every reel (new key, chords, melody and groove every day, risers and impacts synced to the scene cuts). Styles: house, edm, trap, funk, synthwave, lofi, dreampop, afro, jingle (festive, bells + sleigh bells), sleigh (festive dance), nye (New Year). Use a different style every day and never one of the last 3 reels' styles; in December use jingle or sleigh about every other day; on 31 Dec use nye. Every scene can take its own `palette` and `dur` (seconds). Scene types:
- `hook`: `lines` [1–3, `<i>` highlight], optional `label` (e.g. "POV:")
- `chat`: `group`, `bubbles` [[name, text, "l"|"r"] x3]
- `app`: animated phone with an example EVENTUN room: `text`, `room`, `items` [[who, what, amount] x3], `balance` [text, amount]. With `screen: "assets/screens/<file>.png"` it shows a real screenshot of eventun.de instead (only use screenshots that exist in `assets/screens/`).
- `features`: `title`, `items` [3]
- `bigword`: `word`, `sub`
- `breaking`: `headline`, `ticker`
- `quiz`: `question`, `options` [4, last is the EVENTUN answer]
- `excuses`: `excuses` [3], optional `title`, `text`
- `steps`: `title`, `steps` [3]
- `cta`: `text`, `sub` — always the last scene.
Cover: when scheduling a reel in Buffer always set the video asset `metadata.thumbnailOffset: 1000` (ms) = the middle of the 2-second cover scene.

READING TIME (automatic): tools/reel.py measures every scene in the browser (when its last element appears + number of words; small UI text counts less) and sets the scene length so everything can be read comfortably: 1.6 s + 0.17 s per word (+ a little for late-appearing elements), every scene between 3.2 s and 5.8 s — never flashing away, never dragging (the cover is 2 s). Repeated ticker text counts once; "dur" in the plan is ignored. Keep scene texts minimal (see MINIMAL TEXT: ≤ 8 words per scene, chats ≤ 3 bubbles) so the reel stays snappy (≈ 15–25 s total).

COVER SCENE (mandatory, the banner people see on the profile grid): the FIRST scene of every reel is `{"type":"cover", "lines":[2-3 very short lines, one part in <i>..</i> = yellow marker], "emoji":"one big emoji", "bar":"red teaser bar", "tag":optional pill text next to the logo (default: EVENTUN; never write "Weihnachts-Edition" or similar labels)}`, 2.0 s and completely static (no animation): long enough to read, short enough not to bore; it is the cover on the profile.
Cover rules: like a YouTube thumbnail — max ~9 words total, a curiosity gap or provocation that makes people NEED to tap (e.g. "Jede Feier hat einen <i>Kevin.</i>" / bar "Ist es deiner? 👀"; "Wer schuldet hier wem <i>noch Geld?</i>" / "Die Antwort tut weh 😬"). Never reuse a cover line, emoji or bar text from the last 7 reels; vary the palette from the previous reel's cover. Only true claims, no fake numbers or stats. Keep each line ≤ 14 characters where possible (bigger text). Check the 1.0 s frame visually before publishing.
Rules: 3–4 scenes, hook in the first second, funny and surprising, show at least one real feature of eventun.de, vary scene order, palettes and music style every day, never reuse a hook or headline. Real features you may show: group rooms, expenses, recurring fixed costs, settlement (who owes whom), group chat, polls, PDF report, CSV export, currency conversion with ECB rates, two-factor authentication, invite via link or QR code, sign-up with username only (no email), free, no ads, no tracking, hosted in Germany with an encrypted database. Amounts and names in the app scene are examples (the scene is labelled "EXAMPLE"). No brand names of other apps.

## Daily routine
1. Take `plan[state.next]`, render it for today's date, check all three images visually, commit and push to `main`.
2. In Buffer (organization "My organization", Instagram channel "eventun.de") schedule: story at 10:00 (`stories/<date>-story.png`), post at 15:00 (caption from the plan), reel at 18:00 (`reels/<date>-reel.mp4`, `type=reel`, `shouldShareToFeed: true`, caption from `reel.caption`), story at 20:00 (`stories/<date>-story2.png`). Stories: `type=story`, link sticker https://eventun.de. All items: `isAiGenerated: true`, reel video asset `metadata.thumbnailOffset: 1000`.
3. Increment `state.next`, add a log line, commit and push.
