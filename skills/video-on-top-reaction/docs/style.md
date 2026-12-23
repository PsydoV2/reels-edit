# The look

Full-bleed footage, a plain split, real clips, small captions, one light. Calm and exact rather than busy.

## Shape of the worked example (53.9 s)

| Time | What is said | What shows |
|---|---|---|
| 0 | Sites don't **sell** | The speaker, wide, headline above the head, a comet round the big word. A small punch hides the first join. |
| 2 | to you, this looks like a great page | Split slides open: a recording of the page |
| 4.6 | it's a template | Burn, speaker full frame |
| 7 | careful handwork | Full screen: a hand icing a cake in one stroke (2.7 s) |
| 12.4 | only markup and scripts | Full screen: raw code scrolling (1.5 s) |
| 15 | | Punch in; 17.7 burn back |
| 20.7 | drop your menu photo into Claude | Split: the app screen, file dropped, prompt typed fast |
| 24.5 | a *taste* guide | Big line |
| 26.4 | packaging, lettering, mood | 17 flashes in 5.3 s: products, then type, then mood, each landing on its word |
| 32.7 | classic, rustic, fun | Split: one clip per word |
| 40 | reels my pages should feel like | A wall of 25 real reels, pulling back (3.8 s) |
| 45.8 | | Punch in, punch out |
| 53 | what you *bake* | Big line, then the loop burn |

Speaker full frame 55 %, split 20 %, full-screen pictures 25 %. Stay near that.

## Framing

- One crop per layout for the whole reel, taken from the same point of the 4K frame. `W` wide with room for the headline, `F` the
  normal frame (eyes at y 722), `P` the punch (about 1.18 of F), `S` the lower half (eyes at y 1322, the top of the head clear of the seam caption).
- Moves are one ramped 0.62 s curve with real shutter blur, long on punches, short on slides. No drift between them.
- The seam is a plain straight edge at y 960. No border, no gap, no rounded card.

## Type

- Headline: Inter Tight italic 500 lead, 74 to 112 px, then the key word at 212 to 340 px, weight 780, tracking -0.064 em, white to warm
  grey from top to bottom. Letters form out of a blur, 0.045 to 0.06 s apart. Lead and key overlap a little, like one lockup.
- Big lines: a 54 px italic lead over a 132 px key, one word at most in Fraunces Italic.
- Captions: Inter Tight 640, 58 px, white with a soft shadow, two to five words, centred, y 1236 on the chest or y 992 under the seam.
  Each word blurs in over 0.15 s on its onset. A phrase leaves before the split crosses the face.
- White captions need something darker behind them. Frame a pale clip so its lower third isn't white.

## Light

The comet: it comes from beside the speaker, passes behind the head (that is what the cutout is for), runs under the word as it forms, up its
right side and over the top, then leaves. Thin, warm white, a real glow on the wall, a few embers. About 1.6 s. Once per reel.
The first split's edge carries a short glint as it opens. Its colours are the light values at the end of `engine/light.py`.

## Cuts

- Burns: `burn-02 20 33 37 40 43 44`, screened at full strength, peak on the first frame of the new shot, the last 0.25 s faded. Captions stay above.
- `LOOP`: one burn split at its peak. The front half ends the reel, the back half opens it.
- A head jump may also sit at the fastest frame of a punch, blended over a few frames by optical flow, or under a full-screen clip that
  runs from before it until after it. A bare jump looks sharp and glitchy.
- The montage: 7 to 17 frames a picture, quickening inside each group. Avoid more than three big light/dark swings in a second.

## Grade

A small lift and a little contrast on the speaker; skin, clothes and wall stay as filmed. Clips keep their own colour. Heavy grading reads as a filter.

## Sound

Voice -14 LUFS. The bed 19.5 dB under it, no fade: the bar after the last frame is the first bar. One soft whoosh under the
comet, one on each burn. Nothing else.
