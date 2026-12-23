# EVENTUN Social — rulebook (updated 2026-12-22)

Replaces all earlier routines (docs-old-routine.md, render.py, reel.py, plan.json are not used).

## Brand
Eventun (eventun.de): group event planning and expense splitting. Audience 18-35. Witty, sharp, relatable, punchy, zero fluff. Everything public in natural **German** (du).

## Daily volume and schedule (Europe/Berlin)

The daily routine runs at 02:00 Europe/Berlin and prepares and schedules all 5 posts for that same calendar day; Buffer publishes them automatically at the times below.
1 Carousel + 1 animated Reel + 3 Stories (never more than 3 stories a day).
12:15 Story 1 (hook + question) · 14:00 Carousel · 16:00 Story 2 (humour / UI mockup / reel teaser) · 18:30 Reel · 20:00 Story 3 (soft CTA + link https://eventun.de)

## Buffer limit
Free plan: at most 10 scheduled posts. Only ever schedule the current day, never ahead.

## Covers must never look alike
Carousel slide 1 and the first reel scene sit side by side in the profile grid. Every day they need: different background colour, different main visual, different headline. No cover look (background + visual) again within 14 days, no cover visual again within 3 days, and today's carousel background differs from yesterday's reel cover. `glass.py check` enforces this.

## Stories are short videos with music (from 2026-12-24)
Stories are rendered as 7 s animated videos with our own music (`glass.py story DATE`). The Reel plus 3 stories are the videos of the day. Instagram library music can only go on Reels and needs the channel connected to Buffer through Facebook Login; try search_instagram_audio on each run and use it for the Reel once it works. Never bake commercial songs into a video file.

## Season
Until 31 December everything is Christmas / festive winter: Weihnachtsmarkt, Glühwein, Wichteln, Weihnachtseinkäufe, Raclette, holidays with friends and family, year-end gatherings. tools/glass.py adds lights, snow and sparkles. From 1 January remove the festive layer.

## Colours (strict)
NO dark, olive, forest or muddy green, also not as a blend (no gold glow on navy, no green tint on dark). No dark-green emojis (tree, champagne bottle, banknotes).
#22C55E / #34D399 bright green · #6366F1 indigo · #FF4D6D coral · #FACC15 gold · #F8FAFC snow · #0F172A midnight. Glassmorphism, bold sans, max 7 words per headline.

## Variety first: avatars are the exception (owner feedback 2026-12-23)
Avatar stickers (assets/stickers/) are NOT on every post. At most one carousel slide, one story and one reel scene per day, never on both covers; some days none at all. Everything else gets a different creative visual: "art" (receipt, bignum, checklist, notify, versus, gift; fields in art() in tools/glass.py), UI mockup, chat bubbles, big emoji. Avoid repeating yesterday's mix, and feel free to add new art types to glass.py. Example names show initials/no face unless an item sets "faces": true (that counts as its one avatar).

## Retention
- Reels motion-driven: kinetic words, animated UI, bouncy pop-ups, floating icons, falling snow. Pattern interrupt every 2.5-3.5 s. 15-35 s.
- Double hook in the first 3 s, open loop in 0-3 s, answered only in the last 20% of the reel and on the last carousel slide. Seamless loop: last spoken line flows into the first.
- Carousel 5-7 slides: hook, 2-5 escalation, 6 product payoff (mockup), 7 answer.

## Captions
- NEVER "send this to a friend", "Schick das …", "Markier …" or similar.
- The text ENDS with a sharp, relatable, curiosity-driven question that invites a like and a comment. Nothing after it except hashtags (no signature).
- At most 5 high-impact German hashtags.

## Stories
Buffer cannot add tappable polls or sliders in automatic publishing: ask viewers to reply; never draw fake buttons.

## Compliance
Only true facts (rooms, expenses, fixed costs, who-owes-whom, chat, polls, PDF, CSV, 16 currencies/ECB, 2FA, invite link/QR, username-only sign-up, free, no ads/tracking, hosted in Germany). Never "1 tap". EVENTUN calculates the splits; users transfer the money themselves. Example names and amounts are labelled "Beispiel", arithmetic checked. Mockups are never passed off as screenshots. No invented statistics or community results. isAiGenerated: true on everything.

## Pillars (7-day cycle, 2026-12-27 = day 1)
1 & 4 group/bill humour · 2 & 5 problem -> solution demo · 3 etiquette debate · 6 feature spotlight · 7 recap / community question / behind the scenes.

## Files and steps
content/daily/DATE.json = whole package (copy the structure of 2026-12-22.json, but only 3 stories). content/content_history.json = date, topic, angle, pillar, hooks, status: read first, never repeat topic, angle or hook.
    python3 tools/glass.py check DATE    # exit 0 required
    python3 tools/glass.py images DATE   # look at every image
    python3 tools/glass.py reel DATE     # look at frames of every scene
    python3 tools/glass.py story DATE    # 3 story videos; look at a frame of each
    python3 tools/glass.py md DATE
    python3 tools/glass.py log DATE      # after scheduling (scheduled | partial | failed)
Voiceover (ElevenLabs): at most every second day, one take (~260 chars, free plan 10,000/month), sentences placed on scene starts in a sandbox node, music at 0.32.
Public media URL: https://raw.githubusercontent.com/eventun-social/eventun-social/<commit>/<path>
