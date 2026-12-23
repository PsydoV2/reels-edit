# The dreamy landscape look, in numbers

All sizes are for 1080 x 1920 at 60 fps.

## Shape of a reel

| Part | Seconds | What happens |
|---|---|---|
| Hook | 0 - 2 | Lime pill, headline, app icon, four cards fly up into a hand. One grows to the full frame |
| Proof or name | 2 - 5 | The full-frame card, or two or three fast full-frame clips |
| Overview | 2 - 4 | Optional: numbered pills, one per step |
| Steps | 4 - 9 each | One world, one headline, one or two cards that act it out |
| Working | 4 - 6 | Progress card: spinner, then lime dot, row by row |
| Before and after | 3 - 4 | Two cards from left and right, glass pill and lime pill on top |
| A choice | 3 | Optional: the wheel on silk |
| End | 2 - 4 | Cream card |

Scenes run 3.5 to 9 s. Worlds alternate, so two scenes in a row never share a place unless the second continues the first. The silk room appears once.

## World

- Soft focus, one clear horizon at 45-65% of the height, sky deep at the top so white type reads, foot darker. Big clouds, rounded hills, small flowers, some blurred ones near the lens. One small odd object at most.
- Camera: scale 1.107 at the cut, 0.994 after 0.58 s (sine in-out), then a slowing push to 1.05 over 6.3 s, from the middle.
- 0s and 1s: mono, about 27 px apart both ways, white at 0.16 or less, patchy. Two versions swap every 0.2 s. They move with the world. None on silk or cream.
- Bright skies fight the white text. If `check` lists contrast on a card title, lower `dim` in the recipe and `--regrade`.

## Type

| | Font | Size | Place | Colour |
|---|---|---|---|---|
| Line 1 | Inter 700, -0.04 em | 96 | baseline y 350 | #d6d8d8 |
| Line 2 | Lora Italic with a 0.9 px stroke | 103 | baseline y 454 | #ffa382 |
| Card text | Inter 450-650 | 34-42 | | white |
| Small | Inter 500 | 28-34 | | white .86, or #8b8780 on cream |

With a pill above the headline (hook) use y=438 and the pill at y 307. Long lines shrink to 880 px by themselves; better to cut words. A soft dark oval sits behind the headline.
Words come in one by one, 0.08 s apart, 0.3 s each, from 22 px to the right and 16 px of blur. They leave together in 0.24 s, blurred, 26 px to the left.

## Parts (`s` is a scene)

| Call | What it is |
|---|---|
| `s.headline(a, b, t, y, out)` | the two lines. Give `out` to change the headline inside a scene |
| `s.pill(text, x, y, t, kind)` | glass = a thing, lime = done or best, white = named tools. Grows from a small bar |
| `s.prompt(app, icon, y, placeholder, tag)` | glass card you type into; then `s.typing(card, text, t)`, `s.send(card, t)`. `@Name word` shows in peach |
| `s.glass(html, y)` | empty glass card for a rebuilt product screen |
| `s.terminal(title, lines, y, t)` | dark card, lines type, lime dot when done, last line lime |
| `s.progress(title, icon, rows, y, t)` | spinner to lime dot, with a filling bar |
| `s.icon(src, x, y, t, label)` | app tile rises, white ring, flash |
| `s.folder(label, x, y, t)`, `s.chip(text, x, y, icon)` | folder and a file that comes out of it |
| `s.cursor(x, y, t)`, `s.goto`, `s.click`, `s.drag(cur, part, x, y, t)` | the hand that does it |
| `s.button(text, x, y)`, `s.pressb(b, t)` | black button, turns orange |
| `s.fan(cards, y, t)`, `s.fill(card, t)` | hand of cards; one grows to the whole frame. Open the next scene on the same world |
| `s.phones(a, b, la, lb, y, ta, tb)` | before and after. `s.mark(id, t)` sweeps a highlighter bar |
| `s.wheel(items, times, y, t)`, `s.curve(tag, y, t)` | a choice between brackets; a drawn curve |
| `s.iris(prev, x, y, t)` | this scene opens as a circle from the button just clicked |
| any part: `.rise .drop .slide .lift .popin .to .fall .out` | moves. State is tracked, so moves follow on from each other |

Sizes: glass card 880 wide, 320-510 tall, radius 44, 2 px white edge at .55, 18 px blur. When a card has done its job it shrinks to 0.82 and moves up to y 712 while the next rises from below, both in about 0.6 s.
Speed: fast in, long settle (power4 out), 0.45-0.6 s. Things that travel far blur along their path, by their real speed; at 60 fps that replaces camera blur. Pills and dots spring a little, nothing else does.
Stay inside x 100-980, y 270-1590. `build` warns. Only cards flying in or out may cross it.

## Timing to the voice

Take every time from the narration: `R.w("word", line)`, `R.line(i)`. A part should arrive 0.05-0.1 s before its word. Finish typing before the line ends, or the exit eats it. Leave 0.3 s after the last thing lands before the scene closes. Lines joined with a 0.15-0.5 s gap.

## Sound

- Voice at -15 LUFS before the final level, slightly crisp (+3 dB shelf at 3.8 kHz). Final -14 LUFS, peak under -1 dBFS.
- Music: a steady electronic bed with real bass, about 85 to 92 bpm, no drops, under the whole reel at -26 LUFS, starting on a full bar. Only the last 0.7 s fades. The default is `bed-steady.wav` from `reels-shared`.
- Effects go on by themselves with the parts, on their exact frame: a low hit and an airy whoosh on every cut, a swish for flying cards, soft key ticks under typing, a click and a pop for presses, a pop per lime dot, one small ding when a list is finished, a faint breath of air as a headline forms. One sound about every 0.3-0.6 s.
- Levels live in the `SFX` table in `tools/dream.py`. They were set by measurement, so listen once and change what bothers you.

## Gotchas

- Let `dream voice` listen to the voice file you will really use. Word times from another take of the same script clip a word or let part of the next line in, and only listening back (`verify` does it) shows it.
- White hook cards look empty. Give them a landscape at the top and the page below.
- Hazy skies look cheap. Keep contrast, a darker top and strong colour (the defaults in `tools/world.py`).
- A scene that starts a hair late leaves one black frame at a cut, and only the finished video shows it. Scenes start just before their frame, `build` refuses a gap, and `verify` fails on any single-frame flash. Still look at `qa/final_cuts.jpg`.
- Never judge one still from the snapshot tool alone. `check` proves that a frame is the same however it is reached, and `verify` shows the real render.
- Parts still landing at the end of a scene leave with the rest, but it looks rushed. Give the scene 0.3 s more.
