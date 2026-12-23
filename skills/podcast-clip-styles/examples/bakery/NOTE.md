# Bakery (the worked example)

16:9, 25 fps, 16.4 s. Seven scenes, six camera moves, one burn, on the kit as it is meant to be used. The words are an
invented baker. Build it: `python3 clip.py template bakery [--src your.mp4 --from S]`.

| time | the line | on | picture idea | move out |
|---|---|---|---|---|
| 0 to 1.7 | You have to weigh your starter. | footage | "starter." arrives as red digits that settle into the word, then a pencil underline | right, 1.72 |
| 1.7 to 4.1 | How big is the batch? How fast is it rising? What's the water weight? | ledger | three ledger rows, each a drawn glyph and a red "?"; the sheet steps up a row per question | down, 4.07 |
| 4.1 to 5.6 | I mean, I've baked this a million times for people. | night | a counter runs to 1,000,000 while the wall fills with tally marks | right, 5.63 |
| 5.6 to 7.5 | I bake this every day. | footage (second angle) | a few words beside the speaker, underlined | down, 7.46 |
| 7.5 to 9.1 | How many croissants are there? | ledger | 25 cards pile in, one turns red and is circled | right, 9.12 |
| 9.1 to 11.3 | When are you going to bake bread? What hour? | night | a line climbs out of the red and crosses; the hour is circled | down, 11.34 |
| 11.3 to 16.4 | If you do the first two well and you don't weigh your starter, you will only burn the loaf and you'll be eating it yourself. | footage | lines, then one word at a time; a burn and a red wash on "burn"; "loaf" at 452 px; the frame closes | |

Things to notice:
- The source changes camera at 5.00 and 11.44 s (`cuts` in project.json). The first hides under the night scene. The second
  lands at the end of a move, so a still of the next angle (`assets/img/still_f.jpg`) covers the footage until 11.48 s.
- Speaker, ground, ground, speaker, ground, ground, speaker. The grounds alternate light and dark.
- Every move sits in a breath between sentences, alternating right and down.
- The music stops at 13.1 s, so the last line lands in silence.
- Red is only ever on the thing that matters.
