# Hook intro: the style in detail

A 1920x1080 composition over 4K footage, rendered at 4K.

## Choosing the lines

Read the whole transcript and shortlist:

- **Stakes or a bold claim.** "If you don't call people back, they're going to call someone else."
- **A question the viewer is already asking**, answered or promised soon after.
- **Proof:** a real number the speaker says.
- **A reframe or a method only someone who does this work would know.**
- **The promise:** what the viewer will understand or have by the end.
- **What will be shown:** the exact screen, list or tool.

Then:

- **Open on a complete thought.** The first line has to stand alone as a sentence. Don't open on a question or on a clause from the middle of a
  sentence. Those can come second, once the opener has set the stakes.
- Skip stories and setups that need context.
- Drop trailing phrases that add nothing, and long pauses inside a line (split the range and pin both sides of the silence).
- **Listen for "uh" and "um" inside kept lines.** The transcript can fold a filler into the word before it. For any gap over about 0.4 s inside a line, run
  `cuts/hear.py a-b` on it and move the cut past the filler.

## Pace

- 15 to 20 s for a quick hook, up to 40 s when the lines earn it.
- With `long-video-to-reels/scripts/reel_cut.py` as the cutter instead of `safecut.py`, use `"pace": {"pad_tail": 0.14, "pad_lead": 0.05, "min_sil": 0.18}`.
- No silence over 1.5 s. Aim for under 1.2 s.
- A new visual every 1 to 3 s: a word block, a number, a card, or a new framing.

## Measurements

| Element | Values |
|---|---|
| Word column | left 1040, top 180, 860 x 580 px, lines centred vertically, left aligned |
| Shade behind it | a soft dark ellipse, 70 % at the centre, gone at the edges |
| Lines | Inter Tight 500 / 800, 88 px, line height 1.1, tracking -0.045em |
| Barred word | white bar, ink text, tilted -2 degrees, corner radius 0.2em |
| Word entrance | 16 px up, blur 8 to 0, 0.3 s, power3.out (0.34 s for the bar) |
| Number | 170 to 250 px at 800, lead-in 58 px, label 30 px uppercase with a 44 x 4 px rule |
| Framing | scale 1.10 to 1.20, slide 5 to 10 % of the width, never past the frame edge |
| Camera moves | 0.5 s S-curve with the cut inside it |
| B-roll card | 1120 x 630 at 400, 70, radius 30, line under it at 84 px |
| Card slide | in 0.5 s, out 0.46 s, 0.56 s when two cards push, with motion smear |
| Trace round a card | 5 px, drawn over 0.9 s, starting 0.42 s after the card |
| Image drift in a card | scale 1.00 to 1.04 over the card's life |

- **A long line: show its punchline.** Twelve words wrap into a small block. Put up only the words from the turn onward, as they are said.
- **Never an empty container.** A card's content arrives with the card.
- **Nothing moves before its cut.** A block or card that belongs to a line never appears during the line before it.
- **Frames per shot:** two neighbouring shots should differ a little in scale, so the move across the cut reads as intended.
- **Grade gently.** A small lift in brightness is enough. Too warm looks orange, too neutral looks washed out.

## The HOOK list

```python
("t", ["If you *don't*", "call people [back,]"])                      # words beside the speaker
("n", "We answer about", dict(word="40", to=40, frm=0, size=250, label="orders a day", land=.3))
("c", "orders", ["So what happens when", "a new [order] comes in,"])   # words under the card called "orders"
```

`*word*` is bold, `[word]` is the barred word, `shown|spoken` shows one spelling and listens for another, and `~` is a space inside one token
(`[home~made|homemade]`). For a number: `word` is the spoken token as the transcript has it, `to` and `frm` the count, `land` the seconds until it
lands, `pre` / `suf` / `dec` the prefix, suffix and decimals. The label has to be said too: it appears when its first words are.

## Sound

| Sound | Level | Where |
|---|---|---|
| Music | -29 LUFS under a -16 voice | the whole hook, fading at the end. `bed-steady` or `bed-upbeat` |
| Pop | -40 | each barred word |
| Tick | -36 | a card arriving |
| Ding | -33 | a number landing |

Choose music that feels confident, not sweet, and not a club track. If the body follows straight on, let the music run about 2.8 s into it and fade under
its first line: render the hook and that first line as one part, and put the music on that part. The final mix is about -14 LUFS with the voice on both
channels.

## Mixing with other looks

This style is the hook. For the body of the same video, keep the speaker full frame and sharp, and use graphics sparingly: youtube-simple-cuts,
youtube-broll-edit or youtube-full-edit. A list or a source can float as a small card in the clear side of the frame. Don't blur or move the speaker for it.
