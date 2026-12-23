# Designing a look

A look is the world one film lives in. It comes from the subject, not from a library. A clip about knowing your
numbers could live on an accountant's ledger. A clip about construction could live on a blueprint, one about a news story
on newsprint, one about teaching on a chalkboard, one about cooking on butcher paper, one about travel on a map.
Name it in one sentence in `look.json` "idea" before choosing a single colour.

A look has six parts:

1. **Two grounds, one light and one dark** (`look.json` "grounds", painted by `python3 clip.py grounds`). They are
   textures, not flat colour: paper weave, grain, scratches, a vignette, repainted every three frames so they breathe.
   The recipe keys are listed at the top of `tools/textures.py` (color, center, vignette, grid, dots, patches, weave,
   grain, scratches, ink, glow). Rulings, margins and other structure are drawn in CSS on top (see `.rules` in the example).
2. **One accent colour** (`--accent`), used for the thing that matters in each scene and nothing else. Plus an ink for
   light grounds and a pale for dark ones. Three colours, not six.
3. **Two type voices**: a plain one for the lead words and a display face for the hero words (a serif italic, a heavy
   grotesk, a condensed caps face, a mono for figures). Sometimes a third for one hand-made mark. See the font list
   and the naming rule in SKILL.md.
4. **One hand-made mark**: the pencil underline and ring in the example (`pencil()`, which wobbles every three frames).
   It could be a highlighter swipe, a rubber stamp, a strip of tape, a chalk tick. It is what keeps a look from feeling
   like software.
5. **The footage grade** (`look.json` "footage", baked by `python3 clip.py grade`): saturation, contrast, brightness,
   gamma, warmth, `"mono": true`, `"tint": ["#hex", amount]`, and `"shade": ["right", 0.55, 0.6]`, which darkens the
   picture toward one side from that fraction of the frame, so type has somewhere to sit. Leave colour, contrast,
   warmth, mono and tint off by default: a filter over the speaker looks cheap. A soft `shade` behind the words is the
   most a look should do to the footage.
6. **Reel colours** (`"reel"`: bg, ink, sub, accent) for the before/after reel.

## Type: pick the pair for the subject, and do not repeat the last film's

The typeface changes a film more than any colour does. `examples/bakery` and `looks-built/warm-serif` are the same words
and the same timing in two looks: build both and compare. Pairs that work, all from fonts the
renderer has by name (or the skill bundles):

| feel | lead (small) | hero (big) | size the hero at |
|---|---|---|---|
| ledger, literary, luxury | Inter Tight 500 | Helvetica Neue italic (`"Helvetica Neue", Helvetica, Arial, sans-serif`; the renderer maps it to Inter italic) | 1.0 (the sizes in docs/METHOD.md) |
| poster, sport, hype, street | IBM Plex Mono caps | League Gothic caps (or Bebas Neue, Oswald 700) | 1.05 |
| tech, data, spec sheet, code | Inter 500 | JetBrains Mono 800, lowercase, tracked -.06em | 0.64 |
| magazine, fashion, lifestyle | Poppins 500 | Playfair Display 800, tracked -.035em | 0.74 |
| friendly, creator, how-to | Nunito 600 | Archivo Black | 0.7 |
| news, documentary | Space Mono | EB Garamond 500 | 0.95 |
| hand-made, personal | Inter Tight 500 | Caveat 700 (or Dekko) | 1.0 |

Rules:
- Two families, three at most with a mark face. One of them plain.
- Wide faces (monos, heavy grotesks) need smaller sizes, condensed ones can go bigger: set the hero so the longest
  hero word of the film fills 40 to 55% of the frame's width, then keep that scale for every scene.
- Caps for condensed faces, lowercase for monos, sentence case for serifs. Do not mix cases inside one voice.
- The hand-made mark follows the type: a fat flat swipe with caps, a thin ruled line with a mono, a wobbling pencil
  with a serif.
- Each saved look's `look.json` has its type and a `"css"` block to paste into `f.css()`. A different subject, or
  the film after one that used the same pair, gets a different pair.

Taste rules:
- Restraint reads as expensive. If in doubt, remove a colour, a font or an effect.
- The grounds and the footage should feel like one place: pull the grounds toward the footage's own colour, not the other way.
- Do not reuse a look for an unrelated subject because it is already there. `python3 clip.py looks` lists saved ones;
  they are starting points for grounds and palette when the subject fits.
- Judge a look on two stills (one on the speaker, one ground scene) before building the film.
