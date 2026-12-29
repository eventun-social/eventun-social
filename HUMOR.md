# How to write a reel that is really funny (owner, 2026-12-29: "the scenarios must be really funny and silly")

Read this before every script. It wins over the README where the two differ on jokes. Public text is German, spoken the way people really talk.

## What went wrong so far
- 28 and 29 December had 94 and 112 spoken words in 34 seconds. The voice had to run at 1.25x: no pause before a punchline, no time to laugh, and lips that look wrong on a realistic face.
- One person **told** a story about something funny ("Ich hab sie gedreht, gestreichelt ..."). Nothing happened in front of the camera, nobody answered.
- Shouting and "[lacht hysterisch]" instead of a joke. Who laughs at their own line kills it.
- Ready-made phrases ("Studien zeigen", "Quelle: ich", "emotional verletzt") and slang in every line. That sounds like an ad pretending to be young.
- Too much set-up. Viewers leave early, so the first joke must be the first sentence.

## The recipe
**A normal person says absurd things completely seriously, and somebody or something answers even more dryly.** The calmer, the funnier. It is also what the video model does best: calm speech gives natural lips.

1. **It happens now.** The person stands in the middle of the disaster (at the door, at the machine, in the hallway). Never retell something that happened earlier.
2. **An opponent that is only heard:** intercom, machine, hotline, navigation, loudspeaker, notice on the wall, the neighbour behind the door. Same voice take with a tag such as [trocken, blechern]. It has the shorter sentences and it wins. It sounds clearly different (loudspeaker, phone), so nobody expects a mouth: while it talks we see the object or silent people.
3. **The picture tells the other half of the joke.** He says "Ich bin komplett ruhig", we see barrier tape around the fridge. If a joke works as a picture, delete the line. At least 5 scenes show one simple action or object that gets more absurd each time.
4. **Three steps up:** small problem, bigger, ridiculous. Each step follows logically from the one before, that is why it is funny.
5. **One turn in the middle** (second 14 to 18) that nobody saw coming, best as a picture.
6. **Concrete beats general:** "elf Baguettes", "dritter Stock", "Dienstag" are funny, "viele", "irgendwo", "neulich" are not.
7. **The funny word is the last word of the sentence.** Nothing after it.
8. **Nonsense is welcome** (owner: "einfach Scheiße labern"), but it has its own strict logic and the person believes every word.
9. **Never explain a joke**, never announce it, never laugh about it.

## Numbers (`glass.py check` enforces them)
- **60 to 80 spoken words**, 11 to 15 scenes, 30 to 35 s, voice speed at most 1.1, never more than 11 words in a scene. A silent look is a scene too.
- **At most 5 scenes with a talking face** (`"talking": true` in ai_reel), each 2.5 to 3.5 s long with one complete calm sentence of 4 to 10 words, no snippets. No whispering, shouting, laughing, crying, singing and no sounds like "äh" or "boah" while the mouth is visible. The framing changes from one talking scene to the next. The main person may also talk while seen from behind.
- First line: at most 9 words, about 2 seconds, dry face, already inside the disaster, with a question in the viewer's head ("Why?"). The second joke comes before second 5.
- EVENTUN is said once, in the last 4 scenes, in at most 10 words, and it **is** a joke or sets up the punchline ("Laut EVENTUN schuldest du Mia sechzehn Euro." "Nehmt ihr auch Baguette?"). Never an explanation of the app.
- Slang: 0 to 3 words in the whole reel, where it is funny because it does not fit (a caretaker says "Digga"). Check the words of the year with one search now and then, they age fast.

## Joke engines: pick two, another pair than yesterday (`metadata.engines`)
- `todernst`: a tiny thing is treated like a state affair (crisis meeting about a Tupperdose lid).
- `gegner`: argument with a machine, hotline or notice that stays polite and wins.
- `status`: the smallest or quietest one destroys everything with one word or one look.
- `falsche-logik`: step by step perfectly logical to a completely stupid conclusion.
- `bild-luege`: the picture shows the opposite of what is said.
- `falscher-rahmen`: border control, therapy, break-up talk, Tatort questioning, wildlife film, job interview, but about something from the kitchen.
- `gestaendnis`: somebody confesses something ridiculous like a crime.
- `ragebait`: one harmless, outrageous everyday opinion with full confidence ("Nudelwasser gehört in den Kaffee").
- `antiklimax`: everybody waits for the big reveal, it is stupidly nothing.
- `vier-toene`: the same sentence politely, passive-aggressively, broken, resigned.

## Material
Pfand, Stoßlüften, Ruhezeit am Sonntag, the wrong bin, Kehrwoche, "Nur Barzahlung", the race at the discounter checkout, Kasse zwei, Tupperdose without a lid, bag full of bags, the drawer with everything, Bahn announcements, labels in the WG fridge, the parents' WhatsApp group, the parcel at the neighbour's, Döner price, Tatort on Sunday, Steuererklärung, Gelber Sack, Bürgeramt appointment in seven months, the one who only brings Baguette. Light satire about forms, fax machines and "haben wir schon immer so gemacht"; loving generation jokes. For the group and money theme: "Ich zahl dich morgen zurück", the one who only had a salad, the fifty euro note, the birthday present nobody answers about.

## Steps
1. Five really different ideas, one sentence each. Points 1 to 10 for: laugh, surprise, "this is exactly Tobi, I send it to him", picture without sound, new against content_history.json. Laugh below 8: new ideas.
2. Write the **punchline and the last picture first**, then the way there. The last line leads back into the first one, so a second viewing feels natural.
3. Write the dialogue. Then delete every line that is neither a joke nor needed for the next one.
4. Read it aloud as a stranger who hates ads. Mark every line: laugh, smile, nothing. Two "nothing" in a row: rewrite. Then replace the two weakest lines in any case.
5. Test: can the joke be retold in one sentence (`metadata.joke`)? Which line will people write in the comments (`metadata.quote`)? Would a 19-year-old in Cologne send it to the group chat, and to whom? One "no": back to step 1.
6. Caption: first line funny even without the video. Each story is a joke of its own, not an advertisement for the reel.

Limits: no real people, brands, parties, no jokes about origin, gender, looks, religion or body, nothing sexual, no pressure to drink, nothing for minors. "Scheiße" or "verdammt" at most once.

## Example of the level (30 December 2026, never use it again)
Engines `gegner` + `falscher-rahmen`: the door intercom as border control. T = talking face, everything else is only heard.
- T „Die lassen mich nicht rein. Wegen Baguette."
- Sprechanlage: „Name. Und was bringst du mit?"
- T „Tobi. Ich hab ein Baguette dabei."
- Sprechanlage: „Davon haben wir elf." *(picture: a woman sits silently in a kitchen between eleven baguettes)*
- T „Ja, aber meins ist mit Körnern."
- Sprechanlage: „Elf. Und eins mit Körnern."
- T „Letztes Jahr hab ich sogar Eiswürfel gebracht."
- Sprechanlage: „Auf den Balkon. Bei minus acht Grad."
- Tobi, seen from behind: „Und wer hat Stimmung gemacht?"
- Sprechanlage: „Der Raclettegrill."
- Sprechanlage: „Und die hinter dir?" *(picture: three silent people in the snow, each with a baguette)*
- Sprechanlage: „Laut EVENTUN schuldest du Mia sechzehn Euro."
- T „Nehmt ihr auch Baguette?"
- Sprechanlage: „Ja. Guten Rutsch." *(picture: the baguette slides slowly through the letter slot into the house, the door stays shut, and it starts again)*

Why it works: it happens now, the opponent has the shorter lines, two jokes exist only as pictures, the app is the set-up of the punchline, everybody knows a Tobi.
