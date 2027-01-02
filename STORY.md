# How to write a story that people follow

Owner, 2026-12-31 (translated and shortened): "Forget the animation method and the avatars completely. A really good, chic version, hardly animated, for the German-speaking countries, above all Germany, and young people, with strong marketing. Everybody should be tempted to follow. Storytelling that catches the viewer. A very natural voice." Read this before every script.

## The form
A chic mini series about one group chat, told like true crime about something ridiculously small: "Der Käse-Fall". Real-looking cinematic pictures, big type, chat bubbles, one close natural narrator voice. The tone is completely serious, the crime is cheese. Everybody knows these people from their own group chat, that is why it works.
- People, what happened so far, open question and plan: [content/series.json](content/series.json). Never contradict an earlier part.
- One case has 3 to 5 parts, one part a day. Then a new case with the same friends. Never stretch: if a part has no new turn, the case is over and the next one begins.
- **Every part must work for somebody who sees only this one.** The first two lines say who and what without "letztes Mal" or "im letzten Teil".
- Humour: dry, concrete, everyday, **and it has to be really funny (owner, 2027-01-02: "much funnier still")**. Every part needs at least three laughs: one in the first two lines, one misunderstanding that flips, one reply in the chat that people screenshot. No clowning, no shouting, no cartoon, no avatars, no castle.
- **Light innuendo is welcome** (owner, 2027-01-02), within Instagram's rules: a double meaning between adults that turns out to be harmless ("Er lag im Bett. Mit NELE." Nele is his hot-water bottle). Never explicit, no nudity, no bodies, no act described, nobody is put under pressure, nobody is laughed at for how they look or love.

## Build of a part (30 to 62 spoken words, about 25 to 40 s)
1. **Line 1 is already the scandal**, at most 10 words, with a person and an object: "Jonas' Ex steht vor der Tür. Mit KASSENBON." No greeting, no scene setting.
2. **By the third line one question is open** that everybody wants answered (`episode.question`).
3. **Every 3 to 5 seconds something new**: message, photo, number, new suspect. Never two pictures with the same information.
4. **Something turns in the middle**: whoever seemed right was only half right.
5. **One line people quote in the comments**, short and mean in a friendly way (`metadata.quote`): "Gemeinsam war da nur die PIN."
6. **The question of the day is answered before the end.** Only teasing makes people angry. After the answer: "Fall gelöst.", a breath of silence.
7. **Then the cliffhanger** in the last one to three lines: one concrete object or movement that throws everything over (`episode.cliff`). Never "was dann passiert, glaubst du nicht". The last picture leads to the end card "Teil 3 kommt morgen."
The promise is kept: the next part really comes the next day and really answers it.

## Voice and language
- The narrator tells it to one friend, at 1 a.m., in the kitchen. Short main clauses, spoken German, present tense. Read it aloud: anything nobody would say goes out.
- At most one other voice, as a voice message of at most 20 words. Everybody else writes in the chat or is quoted.
- **The voice is expensive since 1 January 2027** (`credits` in series.json, tags count too), a day has 360 credits for it (320 from 7 January, about 300 characters of narration) (`budget` of a case in series.json allows more for single parts). With a voice of 1.0 that is about 55 words, with one of 2.25 only about 25, so then the second voice and the chat carry more. So the narrator says only what carries the story, and the chat tells the rest: a beat with speaker `Chat`, empty text, `items` and `seconds` (1 to 3) costs nothing and is often funnier. Use 2 to 5 of them, never two in a row. The narrator is Mila (1.0) from the case after the Käse-Fall on; the `voices` of a case win over the general ones.
- `tts` = the same words, with an English direction tag of ONE word like `[dry]` or `[whispers]` only where the joke needs it, at most three in a part. Numbers as words, times and digits only on the screen.
- At most one youth word per part, only in a chat bubble or from the person who would really say it. Better none than one that sounds like an ad.
- Current topics (season, weather, holidays, prices) are welcome as the setting: search once per script. No tragedies, no war.

## Pictures
- **No picture or film of an earlier day ever comes back** (owner, 2027-01-02). From 7 January a day has at most 8 new pictures (to stay within the credits): a picture may serve a second line of the same part with another `crop`, never two lines in a row. `library` in series.json is only the list of what was already used.
- They must cost nothing or nearly nothing: the 03:30 step makes them with a free or very cheap picture model, never with ElevenLabs (182 credits each).
- Each picture is a small joke or a surprise of its own, not an illustration of the sentence: the hot-water bottle tucked into bed, a pineapple in the spotlight, a phone with cobwebs because nobody answers. Vary place, distance, angle and light from line to line: wide, close-up, from above, through a peephole. Few objects, nothing that has to be counted.
- New pictures: one English prompt, "Photorealistic cinematic photo, 35mm film look" is added automatically. Night, warm lamps, candles, city, snow, real flats in Germany. People we know only from behind, as hands or as things, because the face would change. **Nobody speaks in the picture**, nobody under 25, no readable text, no brands.
- `cap` is the big type: parts of the spoken line, one word in *stars* becomes gold. `items` are things on the screen: `bubble`, `typing`, `pill`, `photo`, `voice`, `count`, `big`, `card`. They tell what the narrator does not say. A line whose bubble says it all needs no `cap`.
- **No extra writing on the videos (owner, 2027-01-01):** no series name, no part number in the corner, no "Fiktive Story · Beträge: Beispiel". Only the logo, very small, in one corner, and very tiny below it "Eventun.de". On the screen stands only what tells the story: captions of the voice, chat, card, cover title and the end card.
- Never a fake EVENTUN screen: only the neutral `card`.

## EVENTUN
Said exactly once, by the way, in the second half, because somebody needs it to solve the case ("Lena ändert in EVENTUN EINEN Namen."). Never explained, never praised. The card shows the sum. Only true facts (README, Compliance). Check the arithmetic, also who takes part and who does not.

## Why people follow (checked 2026-12-31)
Watch time, likes and sends to friends decide the reach; the first three seconds decide whether anybody stays. Series are pushed: Instagram lets creators link reels to a series, and Meta is testing a series feature. A follow has a reason when tomorrow's answer is worth it. So: one strong open end instead of three weak ones, one clear sentence "Teil 3 kommt morgen", a caption that ends in a question everybody has an opinion on.

## Steps
1. Read series.json and the last two day files. Write in one sentence what turns today and in one sentence what is open at the end. Find five versions, points for: "I have to know", surprise, "I know exactly this person", funny. Below 8: new ideas.
2. Write the answer, the quote line and the cliffhanger first. Then line 1. Then the shortest way between them.
3. Delete every line that brings nothing new. Replace the two weakest.
4. Read it as a 23-year-old in Leipzig who hates ads. Would they swipe? Would they send it to the group chat?
5. Story 1 (12:15) asks one teaser question and gives nothing away. Story 2 (20:00) is a small joke of its own, cut from lines of the reel.
6. Update series.json (`so_far`, `open`, `next`).

Limits: the caption under the reel always says that the story is invented and the amounts are examples; never sold as a real customer story. No real persons, brands or parties, no insults, no jokes about origin, looks, gender or religion, nothing explicit (light innuendo see above), no pressure to drink, nothing dangerous to copy.
