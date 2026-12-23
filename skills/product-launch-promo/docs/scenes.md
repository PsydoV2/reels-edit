# Writing scenes

A scene file is plain JavaScript in `src/scenes/NN_name.js`. `build` pastes every file, in name order, into one
function in the engine (`src/film.src.html`), after the kit (`00_kit.js`). Everything in `docs/kit.md` is in
scope. Wrap each scene in `{ ... }` so its `const`s stay local. `examples/corner-app/scenes/` is a whole
reel to copy from.

## The pattern

```js
/* 04 hub: Open Shop Desk in the sidebar and claim your business. */
{
  const s = scene("hub", W[45] - 0.12, null, { g: "dark" }), g = grp(s);   // a new ground: the tiles sweep it in, the card stands up
  say([[45, 46, 47], [48, 49, 50, 51, [52, "H"], 53, 54]]);                // the headline: two lines, one hero word
  const L = listCard(g, CX, 920, 900, [ ... ], { rowH: 100 });
  L.enter(W[45] - 0.1, 0.06);                                               // rows slide in from alternate sides
  L.focus(3, W[46] - 0.05);                                                 // the outline steps down on the word
  const cu = cursor(g, 760, 790, W[45]); cu.to(640, 1072, W[46] - 0.15); cu.click(W[47] + 0.12);   // a click burst
  const cl = card(g, CX, 1390, 900, 230);
  link(g, [[540, 1138], [540, 1275]], W[48] - 0.1);                         // wired to the row that opened it
  fly(cl, W[48] - 0.05, { dy: 300, rot: 4 });                               // flies up, lands on the spring, motion blur
  const b = button(cl, 590, 70, 260, 90, "Claim");
  cu.to(820, 1395, W[51] - 0.32); cu.click(W[52] + 0.04); b.press(W[52] + 0.04, "Claimed");
  bits(g, 810, 1390, W[52] + 0.08);                                         // a puff of tiles off the press
  cam(W[48] - 0.15, { y: -170, rx: 3 });                                    // the camera follows down to the new card
}
```

## Scenes and transitions

`scene(id, t0, t1, o)` starts a full-frame layer at `t0`. Leave `t1` as `null`: the scene runs until the next
one takes over. The transition is picked for you:

| | when | what it does |
|---|---|---|
| sweep | `o.g` differs from the scene before (`"light"` / `"dark"`) | the new ground sweeps the whole frame top to bottom on a jagged front of rounded tiles (0.55 s, a whoosh). It waits for the last word of the phrase before it to finish, so a late `t0` is fine |
| dissolve | same ground | the card zone (y 560-1640) fills with rounded tiles in the ground colour in a quick random order (0.2 s), the scene changes under them, the tiles shrink away and a few fly out (a swish) |

- `t0`: `W[first] - 0.12` for a sweep, `W[first] - 0.06` for a dissolve, where `first` is the first word the new
  card belongs to.
- `o.tr: "none"` cuts instead (rarely), `o.dir: "up"` sweeps from the bottom, `o.zone: [y0, y1]` moves the
  dissolve zone when a card sits higher or lower.
- A ground flip every 1-2 sentences, on a sentence turn. Two dissolves in a row are fine; two sweeps within 3 s
  are not.
- Everything you build after `scene()` takes that scene's colours (`TH()`): cards, ink, lines, icons. Build each
  scene's pieces after its `scene()` call.

## The camera

Every scene is a stage in perspective, and the camera is always moving. You get this without writing anything:

| | what the card does |
|---|---|
| arriving on a sweep | lies back and low, far away, then stands up and settles on the soft spring (1 s) |
| arriving on a dissolve | turned 15° to one side and set back, then swings to face you (0.8 s) |
| holding | a slow turn (about 5° over the scene, alternating sides), a slight tilt and a 3.5 % push in |
| leaving on a sweep | lies back and drops away as the front passes; on a dissolve it sinks back a little |

Add your own moves with `cam(t, pose, d)` on the words: push in on what's named (`{ z: 150, x: 160 }` brings the
left of the card forward), tip down to a card that arrives below (`{ y: -170, rx: 3 }`), turn toward each piece
as it lands (`{ ry: 5, x: 30 }`), or track across a card wider than the frame (`cam(t0, { x: 370 }, 0.01)` then
`cam(W[i], { x: -370 })`, as in `06_insights.js`). One move every 1-2 s, each with time to settle. The headline
and the mark never move with it.

## Density: what makes the style

It never shows one thing at a time. Each scene is a small assembly, and several things move at once:

- **Build, don't place.** Pieces fly in and dock (`fly`), rows slide in (`.enter`), a header types while its logo
  tile flies in, content resolves out of pixels (`pixelIn`).
- **Wire things together.** A hub in the middle with the pieces around it, a source tile wired down into the card,
  details wired into the logo they feed (`link`, with its runner).
- **Numbers spin** (`roll`), dials swing (`gauge`), rows reorder (`.order`), the named thing gets an outline
  (`ring`) and a puff of tiles (`bits`).
- **Two or three layers in every scene**: the card, something on the stage in front of it (a flown-in tile, a
  badge, a cursor), and the camera moving behind it all.
- Keep it restrained: one orange, no glows, crisp lines, the rounded tile as the particle.

## The headline: `say(lines, o)`

`lines` is one array per line; each item is a word index, `[index, classes]`, or `[index, classes, "text"]` to
show other text than the script word (a number as digits). The headline sits at the top (`o.top`, 268), centred,
Inter 700 at 80 px (shrinks itself to fit 940 px). Words rise out of a blur on their own time, grey to ink.

| class | look | use |
|---|---|---|
| `k` | orange, Inter Tight 800 | the keyword of a line: the thing to remember |
| `H` | the hero: punches up about 210 px in orange over the dimmed phrase, holds, then shrinks home into its slot and stays orange | one a sentence at most. The name, the number, the verb |
| `bar` | a tilted bar (ink on light, white on dark) | a short punchline word ("free.", "ID") |
| `s` | 0.82x | small connective words when a line is too long |

Rules for the hero:
- **Early in its phrase.** The hero needs about 0.7 s of phrase after it to hold and settle. On the phrase's
  last word it fades with the phrase before it lands: use `k` or `bar` there instead.
- **One orange thing in view.** A hero or keyword in the headline means the card stays ink and grey.
- `o.hold` (0.62) keeps it big longer; `o.home: time` sets when it goes back.
- Two phrases in one scene: call `say()` twice. A phrase leaves on its own as the next starts, never before its
  last word ends.

## Cards

- One card (900 wide, centred on `CX`) or two side by side (about 420 each), between y 640 and 1540.
- **Something always moves.** Plan a state change every 1-2 s inside the card: an outline steps down a list, a
  counter rolls, a chart draws, a field types, a button presses, ticks land, a piece flies in. A card that sits
  still for more than about 0.6 s shows up as STILL in the review.
- **A piece that docks into a card** goes on the `grp` (the stage), placed where it lands in the card, so it can
  fly in from in front of the card without the card's edge cutting it.
- **Arrive on the word.** A change a word names lands 0.05 s before that word: `W[i] - 0.05`.
- **Fill the card when it arrives.** A card that rebuilds from the dissolve should already show its header and
  first content; the rest arrives on the words.
- **The hook is instant.** The first card is on screen by 0.1 s and starts moving within 0.3 s.
- **The end holds.** The last scene runs to the end with its final state; `tail` (1.6 s) holds it after the last
  word. 

## Facts on cards

- Recreate the product's real screens: real menu names, button labels, plan names, steps.
- A real number shows its source on the card (`Source: <the page it came from>`). Made-up numbers get
  `tag(c, x, y, "Example", ...)` in the card's corner.
- Product colours are fine inside product UI (a verified badge's blue, a logo's colours), like a logo.
