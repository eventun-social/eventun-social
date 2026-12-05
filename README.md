# EVENTUN Social

Automated daily Instagram content for EVENTUN (eventun.de), scheduled via Buffer.

- `tools/render.py` renders feed posts (1080x1350, styles 0/1/2) and stories (1080x1920: ring, phone, ticket, arch, glass).
- `content/plan.json` is the content queue; `content/state.json` holds the index of the next unused entry and a log.
- Images go to `posts/YYYY-MM-DD-post.png` and `stories/YYYY-MM-DD-story.png` and are served publicly via
  `https://raw.githubusercontent.com/eventun-social/eventun-social/main/<path>`.

## Daily routine
1. Take entry `plan[state.next]`.
2. Render today's post and story, commit and push to `main`.
3. In Buffer (organization "My organization", Instagram channel "eventun.de"), schedule the story at 12:00 and the post at 18:00 Europe/Berlin
   (story: `metadata.instagram.type=story`, link sticker `https://eventun.de`; post: `type=post`, caption from the plan).
4. Increment `state.next`, append a log line, commit and push.

## Content rules
English only. Short, punchy, FOMO-style lines. Only true facts about EVENTUN: free, no ads, no tracking, sign-up with username only
(no email, no phone), group rooms, expenses, automatic debt calculation, polls, chat, currency conversion with ECB rates,
hosted in Germany with an encrypted database. Never invent user numbers, ratings, testimonials or prices.
When the plan runs out, append 30 new entries following these rules, rotating post styles 0,1,2 and story styles ring, phone, ticket, arch, glass.
