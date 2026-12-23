# Worked example: 18 s, five scenes

Written by hand, to read for shapes and timings. The words are invented (a baker talking about rye bread). It has no
footage, so it does not render as it is: start your own with `tools/new_reel.py`.

How it differs from a scaffold:
- The cutout is `assets/v/cut_big.webm` here; a scaffold calls it `assets/v/cut.webm` (same size and framing).
- The helpers are written out in the script; a scaffold has the same ones from `engine/kit.js`, plus `openIn`,
  `pushInto`, `meet`, `drift`, `comet`, `cards`, `blocks`, `sparks`, `bubble` and `serif`, which wrap the lines
  this file writes by hand (for example `pushInto("#s1z", C1, [239, 730], [540, 920], { scale: 3 })` is the
  "whip-zoom into the check button" tween).
- The music is `music_f.wav`; a scaffold writes `music.wav`.

Scenes (changes at frames 58, 195, 302, 454):

| Scene | Time | Shape | What is said |
|---|---|---|---|
| S1 | 0.00 to 1.94 | Hook: studio + orange glass phone | "Before I bake rye on any weekday," |
| S2 | 1.94 to 6.51 | Glass tile: check to red cross | "I check these three things first, and the first one doesn't even have to do with kneading." |
| S3 | 6.51 to 10.08 | Studio word + stopwatch bubble | "Now, the first thing that I'll look at in a starter is its speed to rise." |
| S4 | 10.08 to 15.15 | Green world: clock orb, small cards | "A battered recipe notebook says that starters that double their own size within an hour" |
| S5 | 15.15 to 17.98 | Studio number + bread bubble | "are 7 times more likely to lift that loaf." |

Scene changes: S1 to S2 pushes into the check button, which becomes the tile. S2 to S3 is a defocus push with a
burn (burn-20). S3 to S4 pushes into the stopwatch bubble, which lands on the orb. S4 to S5 is a defocus push with
a burn (burn-02). The clip had jump cuts of its own at frames 194 and 302; a scene change sits on or beside each, so neither shows.
