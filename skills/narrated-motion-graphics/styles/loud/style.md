# Loud style

Energetic, dense, neon on black. What the style is made of, and why each part is there. Read this before
storyboarding a loud film; the reasons let you invent new scenes instead of repeating the example's.
`reference/craft.md` holds the rules that apply to every style.

Contents: the test · the world · type · the caption · the comet · UI · scene changes · impacts ·
composition · pace · colour · what makes it fail · scene recipes

## The test

Cut a strip of your draft at 7.5 frames a second (`tools/strips.py`). Each row is about a second.

- If two neighbouring rows look the same, that second is dead.
- If a row is mostly black, that second is empty.
- If you can't tell which scene a frame belongs to from its shapes alone, the scenes are too alike.

Everything below is a way of passing that test. `tools/deadair.py` measures the first two.

## The world

- **Pure black**, not dark grey. Neon only reads as neon against true black.
- **A dot field** fills the frame (drawn by the engine). Dots swell and brighten near the comet and near
  big moments (`lens.push`). It gives the eye a surface, so black never looks like nothing, and it shows
  where the energy is.
- **Corner read-outs**: tiny mono labels in all four corners (scene name bottom-left via `label()`, a
  running time and frame counter bottom-right). Texture, and a quiet claim that this is a rendered thing.
  They are meant to be too small to read on a phone.
- No backgrounds, gradients, glass or drop-shadows on the world itself. Depth comes from 3D tilt on
  windows and from glow.

## Type

- **Big type is Anton, upper case**, used at a size that fills most of the frame width: `hero()` fits it
  for you. Two lines is the house slam: first line white, second line in the accent (or the second colour
  when the line is a refusal).
- **Letters arrive one at a time**, each stretched tall and thin and blurred, snapping to shape with a
  little overshoot (`stretchIn`, 22 ms apart). This is the single most recognisable move. A word that
  simply fades or scales in as a block looks like a slide.
- **Accent words are solid, extruded and glowing** (class `a`): a hard darker shadow stepping down-right,
  then a wide glow. White words (`w`) have a soft white bloom.
- **One line of mixed colour** for constructions like "NO / TIMELINE.": `line()`, with the constant part
  staying put while the changing part is replaced.
- Words *do* what they say when they can: the letters of a word about stretching keep stretching; a word
  about cutting gets cut; a number rolls in like an odometer.
- Small type: Inter 700 for captions, JetBrains Mono caps for labels, Instrument Serif only inside
  chat-style UI (the greeting, the assistant's name).
- After a big word lands, underline it with the comet (`bar` + two `cometTo`s). It keeps the hold alive.

## The caption

Top-left, small, white. The spoken word sits in an accent highlighter box with dark text; words already
spoken go white; words not yet spoken are not there. One clause per row (`caption()` in `00_setup.js`).
It is there for sound-off viewing and it doubles as a metronome: the box hops on every word, so even a
quiet scene has motion in step with the voice. Hide it under a flood, where the flood's own words say the line.

## The comet

One glowing point with a tapered tail. It is the only character in the film.

- It **enters** from off-screen in the first third of a second and is never without a job after that.
- It **draws**: frames, wires, arcs, underlines, strike-throughs. The line appears behind its head.
- It **cuts**: `slash()` sends it straight through something, leaving a bright line that fades, and the
  thing falls apart (`sliceable`).
- It **presses** buttons, drags sliders, taps play, carries a request from a chat bubble to the setting it
  changes.
- It **arrives early**: it reaches the place just before the word lands (0.15-0.25 s), so the impact has
  a cause.
- Every arrival that matters gets a `splat()`; the three or four biggest also get `ring()`.
- Its exit from a scene is its entrance to the next. That is what makes cuts feel like one take.
- A scene still waits for its last word: time exits from `WE[last]`, as in every style.

A scene without a job for the comet is a scene that has not been designed yet.

## UI

The UI looks like a real product, not wireframes.

- **Windows** (`win`): dark glass, 22 px corners, title bar with three dots and a file name, a faint top
  highlight. Tilt them in 3D and fly them in from below (`flyIn`).
- **Chat-style cards** (class `cream`): warm off-white, big radius, dark text, a small mark (`assets/mark.svg`,
  swap in your own), an orange round send button. Use for a composer, a chat, a text box. A light card on black is the
  brightest thing on screen, so use one at a time and make it earn the space.
- **Wire panels** (`win(..., "wire")`): black with a white outline, for small demo tiles and diagram boxes.
- **Pills and rows**: `pill` (accent, filled, black Anton text) for the things you are for; `row` (second
  colour, outlined) for the things being replaced.
- Real details sell it: a model picker, a "+" button, tab names, line numbers, syntax colours, a time
  code, a progress bar with a number that counts. Text inside UI stays at 28 px or larger.
- **UI must change while it is on screen.** Text types as it is spoken; a value flips; a bar fills; a
  button is pressed. A window that only appears is a picture of a window.

## Scene changes

Never a plain cut and never a fade. Use at least four of these across a film, and not the same one twice
running:

| Change | How | Good for |
|---|---|---|
| Smear | `smearOut` / `smearIn`: slide fast with stretch and blur | most changes; the default |
| Rush the lens | scale to 1.5-1.7, blur, opacity 0 in 0.17 s, then `glitch()` | leaving a big word |
| Glitch | `glitch(t, 0.1)`: three frames of blocks | covering a hard change of layout |
| Cut and fall | `slash` + `sliceable.cut` + `.fall` | getting rid of the old way |
| Drop | `dropOut`: things fall with a tilt | lists, windows, losing arguments |
| Flood | `flood.open` from a button or a point | "here's the thing" turns |
| Flood shrinks into an object | `flood.closeTo(...)` onto the first element of the next scene | the best morph in the kit |
| Through a letter | scale a word ×20 with the origin on a letter's hole | leaving a one-word slam |
| Carry-over | an element stays and moves to its place in the next scene | editor → split view, composer → full request |

A carry-over is worth more than any effect: when the same window stays and something new arrives beside
it, the film feels designed.

## Impacts

Reserve the full treatment for three or four words: `splat` (60-90 pieces) + `ring` (two, the second
white) + `flash` (three frames) + `shake` + a `lens` patch, with the comet diving in just before. Put the
biggest words on the music's hits (see `reference/audio.md`). Smaller landings get a small `splat` and a 10 px
shake, or nothing.

A flash that fades over a third of a second looks like fog. Keep it to three frames.

## Composition

- One hero per scene, filling 60-80 % of the frame width. If a diagram is small, scale the diagram up
  rather than adding things around it.
- Captions top-left; the hero centred or left-weighted; supporting pieces to the right or below. Leave
  the bottom 60 px and the top 70 px to the read-outs.
- Stack accumulations rather than replacing: a render scene can keep its job card, add a strip of frames
  under it, then a "30 frames a second" row under that, and only then sweep it all away. The frame gets
  fuller as the sentence goes on.
- Nothing may open empty. If a scene's hero arrives on the fourth word, start with its container large and
  centred, or bring the first piece in on the first word.
- 3D is a slow tilt on windows (5-15°) and one "camera" move per film where the whole set glides.

## Pace

- 2.4-2.7 words a second in the voice; the picture changes two or three times a second.
- Tie every change to a word (`W[i] - 0.03`). Things landing between words feel random.
- Holds after big words are 0.5-1.0 s, made in the voice timing (anchors), and kept alive with an
  underline, a slow 5 % push-in, and the caption.
- Type-on durations are short: a word types in under 0.22 s.

## Colour

- **Accent** = what is true, new, or the point. **Second colour** = what is refused or left behind
  (the old workflow, "NO", a "NOPE" stamp). **White** = neutral statements. Black on accent = floods.
- The roles matter more than the hues. Lime with magenta, orange with blue, both work.
- Syntax colours inside code windows are tints of the accent plus one cool colour.

## What makes it fail

- Clean flat motion with fades: tidy, and nobody is impressed. Letters stretch in, things get cut.
- Sparks and light leaks on top of flat motion: more effects don't fix still pictures.
- UI mock-ups, counters and read-outs everywhere: too many elements, no hero.
- Kinetic type alone, one line at a time: nothing for the words to act on.
- Diagrams laid out like slides, joined by wipes.

The common fault is never the amount of stuff. It is that things appear and then sit still, small, in a
mostly empty frame, and that nothing connects one scene to the next.

## Scene recipes

Patterns that worked, to adapt (code for each is in `examples/loud-film/`):

- **Two-line slam** (01, 03, 12, 13): comet in → white line → accent line with the comet diving in →
  splat, ring, shake → underline → rush the lens.
- **The constant and the variable** (02): a giant word stays ("NO") and pulses on each repeat; what
  follows it is replaced; each replaced thing is struck through first.
- **Destroy the old thing** (02, 10): show it as a real window or a stack, let it build for a beat, cut it,
  let the pieces fall.
- **The composer** (04): a cream input card flies in under a serif greeting; the words are typed as
  spoken; it then grows into the full request with key phrases in highlighter boxes, and small tiles under
  it demonstrate each phrase as it is typed.
- **Flood** (06): the send button's colour takes the screen; black words one at a time, the important one
  huge and elastic; the flood then shrinks into the first node of the next diagram.
- **Node → wire → thing** (07): a pill, a wire the comet draws, a target that gets a stamp or a window.
- **Editor beside preview** (07-08): code on the left with a highlighted line per phrase; the thing it
  describes moving on the right; a formula and a time slider underneath for "over time".
- **Job, strip, number** (09): a progress card, a film strip stepping under a fixed gate, a rolling number
  with thirty ticks filling in exactly one second, then all of it becomes a player the comet presses play on.
- **Tower versus pills** (10): the old steps drop in and stack, slightly crooked, with a count that climbs;
  one cut; three accent pills joined by arrows; one word.
- **Chat changes the preview** (11): each request types into a bubble, the comet carries it to a setting,
  the setting flips and the looping preview changes how it moves, its colour, its speed.
- **The honest dial** (12): a question, a slider between NO and YES, and the knob settling where the
  answer is.
- **Arc** (13): a dot, a dotted arc to an empty box, the comet travels it, the box fills with the result.
- **End card** (13): the last slam shrinks upward; the ask is a text box with its words typed in and
  the comet pressing send.
