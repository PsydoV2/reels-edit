# Soft style

Calm, warm, tasteful: simple, soft type and fluid movement, for when the loud style would be too much. The
feel is a light product-launch film: soft gradients, type that blurs in, floating cards, open skies.

## The world

- **Warm paper**: a cream-to-lilac gradient with two large blurred pools of colour (peach, sky blue) that
  wander slowly for the whole film. Fine monochrome grain over everything.
- **Footage plates**: a few generated or supplied clips in the same palette (a dawn sky, a quiet desk, a
  paper plane over clouds, flowing silk). They appear full-bleed behind type, blurred behind a card, or as
  cards themselves. See `reference/footage.md`.
- No dot field, no corner read-outs, no glow.

## Type

- **One sans family** (the preset is Montserrat; use your brand font). Sentences at 60-72 px,
  weight 400, tight tracking, warm charcoal on paper or white with a soft shadow on footage.
- **Emphasis is weight and colour**: class `em` (600) and `ac` (accent) on the one or two words that matter,
  sometimes on their own line at 130-190 px. No italic, no serif, no caps.
- **Words blur in as they are spoken**: 0.7 s out of 12-18 px of blur with a small rise, `power2.out`.
  The narration is the type; there is no separate caption, so every sentence must be on screen.
- A muted grey (`mu`) for the repeated word in a list ("No camera. No studio."), a thin accent line for a
  strike or an underline, drawn in under half a second.
- A phrase can do what it says, gently: "fade" fades more slowly than its neighbours; "slow glide" drifts.

## Objects

- **Glass cards**: white at 80 % with a hairline border and a wide, soft, warm shadow. A composer, a code
  card, a request chip, a comment field. Monospace inside for code, the text family for messages.
- **Image cards**: rounded 26-30 px, the same shadow, a slight Y-tilt when there are several in a row.
- **Line icons**: thin (3 px) charcoal strokes that draw themselves in about a second.
- Small caps mono labels in grey for provenance ("scene.html", "footage · one still").

## Movement

Five moves, nothing else:

| | |
|---|---|
| `blurIn` / `blurOut` | everything arrives out of blur and leaves back into it |
| `rise` | a card comes up 40-70 px out of blur, `power3.out`, about a second |
| `drift` | a slow scale or slide across a whole scene, linear, 3-8 % |
| `bloom` | a soft white veil that peaks for a moment: the change between footage and paper |
| carry-over | a card moves to its place in the next arrangement, or opens to fill the screen |

No overshoot, no shake, no flashes, no cuts. Eases are `power2`/`power3` in and out or linear.

## Scene changes

- Blur dissolve between two scenes on paper.
- Bloom when going between footage and paper.
- Cross-fade of plates under continuing type.
- A card grows to full-bleed (1.1 s, `power3.inOut`) and the next lines arrive over it.
- A small point of footage opens into a frame.

## Pace

- About 2.1 words a second with 0.5 s after each full stop (`project.json` → `pace`). Much under 2 a second
  drags.
- A change every 0.7-1.5 s. Holds are fine while something drifts.
- A scene leaves from the end of its last word (`WE[last] + 0.1`), with exits of 0.35-0.4 s.

## Colour

Paper, charcoal, one accent (orange by default) used on a few words and the send button, and whatever the
footage brings (sky blue, peach). The accent is rare on purpose.

## Sound

An even ambient track held at one level (`music_bed`), a calm voice, and about a dozen very quiet sounds:
air on the blooms, soft keys under typing, a small tone when something is sent or a picture arrives.

## Scene recipes (code in `examples/soft-film/`)

- **Title on footage** (01): sky full-bleed, a small line, then the emphasised line large; slow push; bloom out.
- **Three refusals** (02): three columns, each a line icon that draws, "No" in grey and the noun, a thin
  accent strike; earlier columns dim as later ones arrive.
- **The composer** (03): a glass card over blurred footage, the note typed in, the send button
  pressed on the last word.
- **Claim beside its evidence** (04): a large emphasised claim on the left, a glass code card on the right
  whose lines blur in; then three phrases stack, each lighting the code line that produces it.
- **Ask, and the picture develops** (05): a typed request chip; an image card arriving out of heavy blur
  like a photograph developing; then three stills in a row, which begin to move on the word that says so;
  one opens to fill the screen.
- **Lines over footage** (06): right-aligned white lines above and below the moving subject, a hairline
  rule, the summing-up line emphasised.
- **The honest line** (07): one centred sentence on paper, the last word in the accent with a line under it.
- **Point to frame, then the ask** (07): a small circle of footage opens into a player frame; it shrinks to
  sit above the text field with its word typed in.
