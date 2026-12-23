# Paper pop-out: the rules

## What makes the style

| Part | How it's built |
|---|---|
| speaker band with the head popping out | `layout "split"` with `BAND = (0, 1092, 1080, 900, 64)`, plus a cut-out on the same camera (`POP = 330` px of headroom) |
| paper with a leaf shadow | `scripts/paper.py`; `paper="plain"` drops the shadow |
| card on the paper | `r.card()`, `r.number()`, or `r.panel()` with an engine figure in `zone="card"` |
| full-screen b-roll card | `r.broll()` |
| FIRST / SECOND chapter card | `r.chapter()` |
| logo, counter and a grid of tiles | `r.lockup()` |
| black serif caps title at the seam | `r.serif()` |
| two-tier captions on the full shot | automatic in `full`, from `keywords=` |

## A rhythm that works

A 45 s reel that names several tools usually runs like this:

| Time | Beat | Screen |
|---|---|---|
| 0-3 s | the hook | paper split: the line builds in black serif caps while a figure fills the card; or a `lockup` if the line names a count |
| 3-5 s | the promise or the pain | full shot, two-tier captions |
| 5-35 s | one thing after another | b-roll cards for the named tools, paper splits with a figure between them, back to the full shot every 6-8 s |
| last 5 s | the payoff or the ask | full shot, plain white captions, a slow push |

Rough share of the runtime: the full shot 40-50%, cards and b-roll 40-50%, the paper split in short, frequent visits. Put the seam at about 57% of the frame height.

## Rules

- The structure comes from the speaker's own lines, in their order. Don't add counted chapters to a talk that doesn't count.
- One set of words at a time. `lockup` and `broll` captions are the spoken words in another look, chapter cards stop the captions, and nothing else repeats the line.
- Words land on their onset, never ahead. No slams and no letter-spacing animation.
- Use real logos on chapter tiles and grid tiles (`fetch_logo.py` in long-video-to-reels).
- A chapter card lasts 1.2-2 s and covers only the naming words.
- Never hold one shot past about 3.5 s. Cut to the speaker, the paper or b-roll in the middle.
- Full shot: captions and subtle camera motion only.
- Only use footage, audio and graphics you have the rights to.

## Colours and type

- Paper #F2F1ED, cream #E3DBCB, ink #111111, plus the brand's accent.
- Serif caps: DM Serif Display italic, 96 px. Two-tier: serif 56 px over grotesk 100 px. Seam captions: Inter Tight 700, 68 px. Counters and labels: JetBrains Mono.
- No glows, no emoji.
