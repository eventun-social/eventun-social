# How to write a cartoon that people watch to the last second

Owner, 2026-12-30 (translated and shortened): "The videos must be cartoons with exactly these avatars, fully animated, extremely funny and silly, with trends, catchphrases, digga, Gen Z words and politics as far as allowed, inside the frame of EVENTUN, and they must keep the viewer thirsty until the end." Read this before every script. It wins over the README where the two differ on jokes. Public text is German, spoken the way people really talk.

## The world: Schloss EVENTUN, the craziest shared flat in Germany
All avatars of eventun.de live together in one lilac castle. They party, plan, forget, argue about who paid, and Heike at the ticket window knows it all. [content/cast.json](content/cast.json) holds the fixed cast (name, body, voice, character, running joke) and the places. That gives every episode what EVENTUN is for (invite people, plan together, who owes whom) without one sentence of advertising.
- **Only these characters.** Same body, name, voice and running joke every time, so that people recognise them. No new characters, no real people, no realistic look. They are grown-ups.
- 3 to 7 appear, **2 to 4 speak**, the others are funny without words. Yesterday's opener does not open again, and the place changes every day.
- An outsider must understand every episode without knowing the others. A callback to an earlier one (the cheese under Viktor's cape) is a bonus of one picture.

## What makes it funny
1. **The disaster is already happening in second 0.** Never a greeting, never a story about something that happened earlier. First line at most 9 words, the character is in the middle of a movement.
2. **Everybody is dead serious.** The sillier the situation, the more important they take it. Nobody laughs about their own line, nobody explains the joke.
3. **Somebody answers more dryly and wins**, usually with fewer words: "Ich zieh die SCHULDENBREMSE!" (lever breaks off) "Die war nur DEKO."
4. **The picture tells the other half.** He says "Das war so GEPLANT", we see him upside down in the snow. If a joke works as a picture, delete the line. 5 to 9 silent shots per reel are pure slapstick, funny without sound.
5. **Three steps up:** small problem, bigger, ridiculous, each one logical. One turn in the middle that nobody saw coming.
6. **Concrete beats general:** "zwölf Baguettes", "drei Euro achtzig", "seit März". The funny word is the last word of the sentence.
7. **Wrong mouth:** the youth word comes from the 400-year-old vampire or the king, the official sentence from the cowboy.
8. Pure nonsense is welcome, but it has its own strict logic.

## Everything moves (owner: "completely animated")
Every clip has four movements at once, write them all into `motion`: **body** (jumps, swings, slides, hangs), **face** (eyes, cheeks, eyebrows), **clothes or things** (cape, crown, crumbs, confetti), **place or camera** (snow, lanterns, push-in, whip). Cartoon physics: squash, stretch, hang in the air for a moment, be blown over, come back. A character who only stands and talks is not allowed. The one exception is the calm line right before the punchline (`"hold": true`): there the stillness is the joke. In talking clips nothing falls or drips over the face, no crumbs, snow or cloth in front of the mouth: that spoils the lips. Put such things into the silent shots.

## Thirsty until the last second (researched 2026-12-30)
What Instagram rewards is watch time, likes and sends to friends; the first three seconds decide, and people leave in the middle when no question is open.
1. **Second 0 to 1:** movement and the disaster. Second joke before second 4.
2. **Second 3 to 8: one clear question** that everybody wants answered, spoken and as a sticker or cover title: "WER HAT DEN KÄSE?", "WER HAT NICHT BEZAHLT?" (`ending.question`, `question_line`).
3. **Every 4 to 6 seconds something new**: a new suspect, a wrong track, a bigger problem. Never two shots with the same information. Wrong answers in between are better than waiting.
4. **The answer comes only in the last two lines** (`answer_line`), never in story 1, the cover or the caption.
5. **Dead silence of at least half a second before it** (`pause_after`), music off, calm face. Then the loudest moment of the reel.
6. **A detail for the second viewing** that was visible from the first picture (`ending.rewatch`): the bulge in the cape, the paper strip on Heike's shoe. People watch again to check.
7. **Loop:** the last picture leads back into the first (`ending.loop`). No goodbye, no black, no "folgt uns".
Kinds of ending (`ending.type`, change them): `answer` (the culprit was there all the time), `wrong-victim` (the calmest one did it), `door` (solved, and then somebody new stands in the door), `too-late` (they get it right one second too late), `camera` (they notice that somebody is filming: the viewer).

## Words and trends of the German-speaking countries (checked 2026-12-30, search again every week, they age fast)
1 to 3 youth words per reel, each once, best where it does not fit. More than that sounds like an ad pretending to be young.
- **Germany, youth words 2026:** Ragebait (winner), Peak, Crashout, Digga, "Gute Käse" (= really good; only as an exclamation of its own, inside a sentence it sounds like a mistake), Schere (= mein Fehler), Macker, Süper.
- **Austria 2026:** "Bist du deppat!", Schlapfenradius (= as far as you get in slippers). Hetti is Viennese and may say such things.
- **Switzerland 2026:** "Würd mi" (= das würde mich nerven), "Nöd so deep".
- **Formats that run now, borrow the mechanism, never the clip, song or person:** ragebait opinion about something harmless, "POV", nature documentary, crime questioning, apology video, unboxing, yearly review, one sentence in four tones, heist trailer about nothing, press conference about a crumb.
- **Everyday Germany:** late trains and announcements, prices, Pfand, Stoßlüften, Kehrwoche, "Nur Barzahlung", form in triplicate, fax, appointment in seven months, Kartoffelsalat with mayo or vinegar, four-minute voice messages, Tupperdose without lid, "Ich zahl dich morgen zurück", the fifty euro note, birthday present in the group chat nobody answers.
- Search once per script for what people talk about **today** (season, weather, football, holidays, new rule) and use at most one such topic (`metadata.trend`). No tragedies, no accidents, no war.

## Politics: yes, but only like this
The joke is always about **how politics talks and works**, never about a person, a party, a vote or a group: Sondervermögen for cheese, crisis summit about a sock, Schuldenbremse that is only decoration, "Das prüft eine Arbeitsgruppe", result in 2038, coalition of cook and baker, press conference, reform of the washing-up plan, commission, roadmap. König Karl-Heinz is every politician and nobody in particular; he never looks, talks or dresses like a real one.
Not allowed: real names, parties, party colours as a hint, election advice, migration, religion, war, jokes about origin, gender, looks or body. A reel with a political joke is **never boosted as an ad** (Meta stopped ads about political and social topics in the EU in October 2025).

## EVENTUN in the story
EVENTUN is said **once**, in the last 6 lines, as the set-up of a punchline ("Laut EVENTUN fehlt nur noch EINE Person."), never as an explanation. Only true facts (README, Compliance). Amounts are examples: one sticker or the caption says "Beispiel". What the site can do is shown by the plot: the invite link that Viktor ignored, the list of who owes whom, the vote about the menu.

## Numbers (`tools/episode.py check` enforces them)
58 to 76 spoken words (the character voices are slow: 81 words became 40 seconds), 28 to 38 s, 10 to 16 lines of 3 to 9 words (a single word is spoken twice by the voice), last line at most 7, at most 500 letters. Talking clips plus silent shots at most 23, at most 24 pictures. 3 to 8 stickers, at most 30 letters each. No digits in spoken text.

## Joke engines: pick two, another pair than yesterday (`metadata.engines`)
`todernst` tiny thing as state affair · `gegner` argument with something that stays polite and wins · `status` the smallest one destroys everybody with one line · `falsche-logik` step by step logical to a stupid result · `bild-luege` picture shows the opposite of the words · `falscher-rahmen` border control, therapy, Tatort, wildlife film, but about cheese · `gestaendnis` confession of something ridiculous · `ragebait` one harmless outrageous opinion · `antiklimax` big reveal, stupidly nothing · `vier-toene` the same sentence in four moods.

## Steps
1. Five really different ideas, one sentence each, each with its open question. Points 1 to 10 for: laugh, surprise, "I have to know how it ends", "this is exactly my flatmate", works without sound, new against content_history.json. Laugh or curiosity below 8: new ideas.
2. Write the **answer, the last line and the last picture first**, then the question, then the wrong tracks.
3. Dialogue. Delete every line that is neither a joke nor needed for the next one. Replace the two weakest lines in any case.
4. Pictures: write `{Viktor}` for a character and `{clock}` for a place; body, style and castle are filled in automatically. One clear action per picture, at most 3 characters, no readable text.
5. Read it as a stranger who hates ads. Would a 19-year-old in Cologne send it to the group chat? Can the joke be retold in one sentence (`metadata.joke`)? Which line will stand in the comments (`metadata.quote`)?
6. Each story is a joke of its own. Story 1 ends on the open question. Caption: first line funny without the video, last line a question.

Limits: no insults, nothing sexual, no pressure to drink or smoke, no weapons, nothing dangerous to copy, no brands, "Scheiße" or "verdammt" at most once.

## Model
[content/drafts/2026-12-31.json](content/drafts/2026-12-31.json), "Das neue Jahr ist gesperrt": Heike brakes the clock hand because somebody still owes 3,80 Euro. Question at second 6, four wrong tracks (everybody points at everybody, cowboy's holster, Schuldenbremse, the vampire's cheese), a radio message from the wrong holiday, silence, the calmest one did it, "Und zack: VERJÄHRT." Copy the build, never the jokes.
