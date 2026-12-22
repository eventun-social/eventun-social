# EVENTUN Social — rulebook (since 2026-12-22)

This replaces the old daily routine completely (old rules: docs-old-routine.md, no longer valid; old tools render.py/reel.py/plan.json are not used).

## Brand
Eventun (eventun.de): group event planning and expense splitting. Audience 18-35. Tone: witty, sharp, relatable, slightly cheeky, no jargon. Everything public in **German** (du). Signature: "— EVENTUN · Tune your events, balance your life."
Design (built into tools/glass.py): dark glassmorphism; obsidian #0B0E14, off-white #F8FAFC, indigo #6366F1, mint #10B981 (settled), coral #F43F5E (hooks, interrupts). Bold sans, max 5-7 words per screen, 1-2 accent words per line.

## Daily package (Europe/Berlin)
1 Reel, 1 Carousel (5-7 slides), 4 Stories.
Story1 10:00 · Story2 12:30 · Carousel 15:00 · Story3 16:30 · Reel 18:00 · Story4 20:00

## Retention rules
- Double hook (visual + spoken) in the first 3 s. No intros.
- Open loop in 0-3 s; answer only in the final 20% of the reel and on the last carousel slide.
- Reel 15-35 s, visual/audio change every 3.5 s or less (zoom punch, pop-up, flash, SFX, B-roll cut).
- Last spoken line flows grammatically into the first one (seamless loop).
- Every piece gives a reason to send it to a specific friend or group chat.
- Carousel: 1 hook, 2-5 escalation, 6 product payoff with clean UI mockup, 7 answer + share/save CTA.
- Stories: 1 hook + poll/slider question, 2 humour, 3 product visual, 4 soft CTA with link to eventun.de. Buffer cannot add tappable polls/sliders in automatic publishing: ask viewers to reply instead, never draw fake buttons.
- Caption: hook line, 2-3 short lines, one CTA (comment keyword or tag), 3-5 SEO keywords woven in, exactly 5-7 niche hashtags.

## Pillars (7-day cycle, anchor 2026-12-27 = day 1)
1 & 4 group-chat/bill humour (shares) · 2 & 5 problem -> solution demo (saves, signups) · 3 polarizing etiquette debate (comments) · 6 UI showcase/feature spotlight (conversion) · 7 weekly recap/community poll/behind the scenes.
Pillars recur by cycle; topics and hooks never do.

## Compliance (always)
- Only true facts: group rooms, expenses, fixed costs, who-owes-whom settlement, group chat, polls, PDF report, CSV export, 16 currencies (ECB rates), 2FA, invite by link/QR, username-only sign-up, free, no ads, no tracking, hosted in Germany.
- Never claim "1 tap" or that EVENTUN pays or moves money. Say users transfer the money themselves. No push notifications, invented numbers, ratings or testimonials.
- All example names and amounts are labelled "Beispiel"; check the arithmetic. Never present a mockup as a real screenshot.
- Recap/behind-the-scenes: no invented community results.
- Buffer: isAiGenerated true on everything.

## Files and steps
content/daily/DATE.json holds the whole package (metadata, reel table + scenes, cover, carousel, stories, caption); copy the structure of 2026-12-28.json. Also write content/daily/DATE.md (human readable).
content/content_history.json records date, topic, pillar, hooks, status. Read it first; never repeat a topic or hook.
    python3 tools/glass.py check DATE   # must exit 0
    python3 tools/glass.py images DATE  # view every image
    python3 tools/glass.py reel DATE    # view frames of every scene
    python3 tools/glass.py log DATE     # after scheduling (status: scheduled | partial | failed)
Voiceover (ElevenLabs, when available): check usage first (free plan 10,000 chars/month, about 250 per day is too much for daily use: use it at most every second day, one take), place sentences on scene starts in an ElevenLabs sandbox node with music at 0.32, upload the result's download_url to Buffer.
Public media URL: https://raw.githubusercontent.com/eventun-social/eventun-social/<commit>/<path>
