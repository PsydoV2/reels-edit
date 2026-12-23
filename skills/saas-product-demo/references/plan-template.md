# Plan templates

Fill one in and get approval before building anything. Teaser first (the default), motion ad below.

## Teaser: STORY.md + PLAN.md

```markdown
# [Product] teaser: "[the pain in one line]"

Length: [~49] s · 1920x1080, 30 fps, motion blur · Music: [track], [128] BPM (bar [1.875] s), lift at track [15.94] s
Voice: [recording or text-to-speech voice] narrator · [second voice] for the hook's stumble · CTA (from the site): "[Join the beta at x.com]"

## Story
Pain: [the moment, as heard and seen: what the user hears/counts when it goes wrong]
Reveal: hero output = [the product's main card]; reel kinds = [5-8 real output kinds with example lines from the product]
Claims (each from the site, source line noted):
1. [claim] (source: [file/page])
2. ...
Payoff: [the hook's moment going right]

## Script (one read; second voice separate)
| Line | Voice | Text | Film start |
|---|---|---|---|
| C1 | creator | So the main thing I learned baking was… um… the… | 0.1 |
| H | narrator | Ever go blank halfway through? | 5.15 |
| S1 | narrator | Meet [Product]. | on the name's downbeat |
| S2 | narrator | [What it is, one plain line.] | |
| F1… | narrator | [one claim per camera hop] | |
| E1 | narrator | [the promise] | |
| E2 | narrator | [CTA as spoken] | |

## Scenes
| Film (s) | Scene | Camera | UI | Claim | Sound |
|---|---|---|---|---|---|
| 0-7.0 | hook | drift, push into caret | transcript writes, stalls, dead air counts | – | creator voice, ticks, music silent |
| 7.0-14.5 | reveal | – | hero lands, reel steps x5, run, world sweeps, name | S1, S2 | lift, pop, clunks, ticks, whoosh |
| ... | feature N | rest → push → hop → pull, whip out | [the screen's real parts] | F1, F2 | clicks |
| ... | payoff | | the hook's moment, in flow | E1 | |
| ...-end | end card | | name, tagline (one gradient word), CTA | E2 | song's ending, soft pop |

## Open questions
- [CTA wording, which features, any number to verify]
```

Rules: every scene start on a bar; claims and CTA traceable to the site; 0.6-1 s with no voice after the reveal line and before the CTA.

## Motion ad: PLAN.md

```markdown
# [Product] motion ad: "[one-sentence story]"

Length: [22] s · Sizes: 1920x1080 and 1080x1920 · Music: [track], [120] BPM (beat every [0.5] s)
Voice: [voice name] · Screens: A [input], B [working], C [result], D [integrations]

## Script (one file per line)
| # | Line | Starts at |
|---|---|---|
| L1 | One link. | 0.25 |
| L2 | It reads the whole page. | 2.25 |
| L3 | Sorts every single item. | 5.45 |
| L4 | And writes the list your team needs. | 7.6 |
| L5 | [file names, spoken one by one] | 10.95 |
| L6 | Send it to any team. | 15.4 |
| L7 | [Product]. Stop X. Start Y. | 20.9 |

## Beat table
| t (s) | Camera | UI | Text |
|---|---|---|---|
| 0–1.75 | whole wall, far, tilted, blurred | – | "One" slams on the word, URL pill scrambles in |
| 1.75–4.6 | dive into A's input, glide along it, down to the button | paste, result card, 5 checks tick on beats, click | 01 / PASTE + headline word-rise |
| 4.6–7.45 | whip right to B, along the progress bar, tilt down the list | stages flip, list items snap on | 02 / MAP + counter 0 → 5 |
| 7.45–14.95 | whip down to C, truck along tabs, into the panel, tab to tab | tabs pop, content streams, tab switches on each spoken name | 03 / WRITE + file names scramble on each name |
| 14.95–20.15 | whip left to D, along setup, onto a floating terminal | command types, teams check, terminal runs | 04 / SHIP + chips |
| 20.15–end | pull back to the whole wall, rack focus | – | logo slam, tagline (strike-through on the old way), CTA |

## Vertical (9:16)
Same beats and audio. Text in a top band (y 270–700), UI framed low. Own camera keys per shot.

## Open questions
- [anything to confirm: CTA text, URL, which features to show]
```

Rules for the plan:
- 5-8 voice lines, each under ~5 s, so each can be redone alone.
- Every row names what the camera, the UI and the text do. Empty cells are fine; vague ones aren't.
- Times snap to the beat grid where possible (0.035 + 0.5n for a 120 BPM track starting 35 ms in).
- End with a clear CTA (product name, URL, button) on screen for at least 2 s.
