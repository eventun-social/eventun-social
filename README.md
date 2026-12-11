# EVENTUN Social

Automated daily Instagram content for EVENTUN (eventun.de), scheduled via Buffer every day: story at 10:00, feed post at 15:00, second story at 20:00 (Europe/Berlin), in English.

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
- `nutrition`: `serving`, `rows` [[label, value] x4–5]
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

## Story templates (`story.template`)
`lines` is a list of short lines (max ~14 characters each); wrap the highlighted line in *stars*.
- `ring` (+ `badge`, e.g. "50/50", "1:1", "€ ÷ 4"), `phone`, `ticket`, `arch`, `glass`
- `choice`: `lines` (question) + `options` [old way, "EVENTUN"]
- `excuses`: `excuses` [3 funny excuses, crossed out] + `lines`

## Marketing rules
- Tone: funny, cheeky, surprising and relatable. Use memes, fake news, wanted posters, receipts, POVs and everyday group situations (trips, flatshares, birthdays, festivals, dinners, family). Make people laugh, tag friends and get curious about EVENTUN. Humour is always friendly: never mean, offensive or about real people.
- Every post and story is labelled as AI-generated in Instagram (Buffer `metadata.instagram.isAiGenerated: true`).
- Every caption: hook line (scroll-stopper, 1 emoji max) → 1–2 sentences of value → one call to action (rotate: link in bio, save, tag a friend, follow @eventun.de, comment) → signature "— EVENTUN · Tune your events, balance your life." → 12 hashtags from the theme set (travel, flat, party, privacy, general).
- Maximum variety: never reuse a post template within 7 days or a story template within 4 days, never the same palette two days in a row, and stories also use all palettes and scene templates.
- At least once a week, invent a completely NEW scene layout (a new function in `tools/scenes.py`, registered in `SCENES`, documented here) based on a fresh, funny idea (e.g. a parking ticket, a weather forecast, a menu, a tier list, a lab report, a movie poster, a chat with a lock screen, a museum label, a job ad), render it, check it visually and use it.
- English only. Only true facts: free, no ads, no tracking, sign-up with username only (no email, no phone), group rooms, expenses, automatic who-owes-whom, polls, chat, currency conversion with ECB rates, hosted in Germany with an encrypted database. Never invent user numbers, ratings, testimonials, prices or features (e.g. no push notifications, no payments inside the app).
- When the plan runs out, append 30 new entries in exactly this format and quality, each with post, story and story2. Never reuse a headline, story line or caption hook that already exists anywhere in plan.json.

## Daily routine
1. Take `plan[state.next]`, render it for today's date, check all three images visually, commit and push to `main`.
2. In Buffer (organization "My organization", Instagram channel "eventun.de") schedule: story at 10:00 (`stories/<date>-story.png`), post at 15:00 (caption from the plan), story at 20:00 (`stories/<date>-story2.png`). Stories: `type=story`, link sticker https://eventun.de. All items: `isAiGenerated: true`.
3. Increment `state.next`, add a log line, commit and push.
