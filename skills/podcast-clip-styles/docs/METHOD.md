# The method: from a transcript to a film

The films that work were composed by hand, one scene per sentence. The ones that fail turn every sentence into
"small caption plus big keyword". So the method is about deciding
what each scene IS before you place a single word.

## 1. Read the words with their times

`python3 clip.py words` prints every word with its start time, in sayable groups, and the times where the source cuts
to another camera. From it, mark:

- **The sentences.** Each becomes a scene (a very short one can share a scene with its neighbour; a long list sentence
  can be one scene that changes three times).
- **The breaths**: gaps of 0.15 s or more between sentences. Camera moves go here, centred in the gap.
- **The turn**: the one place the thought changes direction (the "but", the threat, the answer). The film's one burn,
  its biggest word and its change of music belong here.
- **The source's camera cuts.** Each must fall under a ground scene or inside a move.

## 2. Give every sentence a picture idea

Ask of each sentence: what is it about, as a thing you could draw with lines, shapes, type and numbers? Then: what does
that thing DO on the word that carries the sentence?

| the line | weak (do not) | the scene |
|---|---|---|
| "You have to weigh your starter." | caption + STARTER in a box | "starter." arrives as red digits that settle into the word; a pencil underlines it |
| "How big is the batch? How fast is it rising? What's the water weight?" | three captions in a row | three rows on a ledger sheet, each with its own drawn glyph (pie, rising line, split bar) and a red "?"; the sheet steps up a row per question |
| "I've baked this a million times" | "A MILLION TIMES" huge | a counter runs 1 to 1,000,000 as it is said; the wall behind fills with tally marks |
| "How many croissants are there?" | an icon of a croissant | 25 identical cards pile in; one turns red and gets circled |
| "When are you going to bake bread? What hour?" | a clock emoji | a line climbs out of the red, crosses a dashed line; the hour under the crossing gets circled |
| "you will only burn the loaf" | all of it at once | one word at a time in the same spot, a film burn on "burn", then "loaf" at four times the size |

Rules for picture ideas:
- **Draw the thing, simply.** A few strokes that draw themselves, a shape that fills, a number that counts, cards that
  arrive. Not clip art, not emoji, not stock icons, not decoration that would fit any sentence.
- **One idea per scene, one action per key word.** The action lands on the frame the word is said.
- **No layout twice in a row.** If the last scene was "lead line over a big word, left", this one is not.
- **Some sentences are just the speaker.** A personal or emphatic line ("I bake this every day") is the speaker with a few
  words beside them. About half the film should be the speaker; open on their face and end on them saying the last line.
- **Escalate.** The biggest word of the film appears once, near the end.

Write the plan as a table before any code: time range, words, footage or which ground, picture idea, what happens on
which word, and the move out. Read it as a viewer would see it. If a row reads "caption", it is not done.

## 3. Rhythm

- Scenes run 1.5 to 4 s. Two moves closer than 1.1 s leave a scene nobody can read (`check` flags it).
- Alternate footage and grounds, and alternate the grounds (light, dark, light). Never two footage scenes in a row:
  hold one scene and tighten the shot instead (`K.shot`).
- Camera moves alternate right and down, so the film travels across a board and never doubles back.
- The first 1.5 s is the speaker's face and first words. No title card, no logo.
- Music, if any: its drop on the first move or on the turn. Consider taking it out before the punchline, so the line
  lands in silence (`f.music(until=T)`).
- End: the last word gets at least 0.4 s to sit, then the frame closes (`f.close(t)`).

## 4. Type

Two voices. The **lead** is small and plain, and writes itself in letter by letter while the run-up words are said
(`ink`). The **hero** is the one word or two that carry the sentence, large, in the look's display face, arriving on
its frame (`rise`, `decode`, `heroline`, or a move of your own). On 1920x1080: lead 52 to 62 px, hero 190 to 270 px,
the single biggest word up to about 450 px. Left edges line up inside a scene. Keep 100 px clear at every edge.
On the speaker: type sits on the side they are not on, between eye and chest height, on a shaded part of the picture.

## 5. Build one scene at a time

For each scene: write its markup in `film.py`, its timing in `film.js`, then `python3 clip.py snap --at` three times
inside it (just after the first word, on the key word, at its end). Look at the still. Check: is anything cut off or
overlapping, does the hero read in one glance, is the face clear, is this different from the last scene? Fix, then
move on. Do not write all scenes and look once at the end.

Then a draft render for timing, the final, and `python3 clip.py moves` to see every move frame by frame.

## 6. When a human is waiting

Show two stills of a new look (one on the speaker, one ground scene) before building the whole film. When you
deliver, send the film and a sheet of stills, and say what you did not check.
