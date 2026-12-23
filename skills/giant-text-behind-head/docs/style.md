# Giant text behind the head: the look in numbers

## Layers, back to front
Room footage, darkening behind the speaker, headline rows, the speaker's cutout, bottom shade, things in front (small line, chips, stickers), full-screen scenes, flashes.

## Type

| Part | Font | Size and place |
|---|---|---|
| Headline row | Drawn capitals (`engine/tall.py`) | x 113-968. First row y 311-605, second about 14 px lower, a little taller. Usual: `y=372, heights=(290,330)` |
| Three rows | same | about 176, 289 and 301 high, starting at y 270 or lower |
| Small line above | EchoLead (an Archivo cut, deep slits in N K M W A Y V), capitals | `y=288..296, size=70..74`, as wide as the headline when it fits |
| Blue hook line, chips, numbers | EchoHeavy (same, heavier) | gradient #2bb4f1, #63e3f5, #3cc3f1 |
| Labels, card text | EchoText (Archivo) | 32-44 px |
| Flicker twin | Tinos bold italic, random capitals | about 1.3x the row, runs off both sides |

The letters carry this style. What makes them look right:
- **Tall**: straight sides, counters as thin slits, letters nearly touching, clear gaps between words, thin crossbars. `tall.line()` draws every letter for the exact box, so crossbars stay thin at any height. Never stretch a normal font instead: its crossbars go fat and it looks wrong. It has A-Z, 0-9 and . , ! ? ' - + $ %.
- **Small line**: medium width, tight letters, wide word gaps, one deep narrow slit where strokes meet. To change it, edit `notch()` and `fonts()` in `tools/make_assets.py` and run it on Archivo's variable font.
The drawn letters are free to use. One to three short words a row.
White #fff, cyan #45dcf6 with glow #19e3e0, red #e23a4e, label blue #13b8f6, bar blue #2bb4f1, green dots #1ee07a, white pages fading to #c5c5c5, phone page #030303.

## Rhythm
About one scene every 2 s, each 1.0 to 4.7 s long. The speaker and a graphic take turns. The camera creeps in 4-5% in every shot of the speaker, and cuts between a wide and a closer crop.

## Parts (`scenes.py`, all times in seconds)

| Call | What it does |
|---|---|
| `f.cam(t0, t1, 1.0, 1.05)` | slow push on the speaker. Wide shots start at 1.0, close ones at 1.10 |
| `f.lead(text, times, end, y, size)` | small line; each word drops from 34 px above, dips 12 px under, settles in 0.5 s. `times` is a list from `f.run("first", n, count)`, or one time with `flicker=True`. `style="heavy", color="blue"` is the hook line; `color="ink"` for white pages |
| `f.headline("Go with them", t, end, y, heights, enter, flicker)` | one string = said twice; a list = that many lines |
| `f.tall(text, t, end, y, h, w)` | one line of the tall type in front, above the head |
| `f.label(kind, text, x, y, t, end)` | `sticker` white and tilted, `corner` blue with green dots (bursts in overexposed), `finder` navy with camera brackets, `glass` dark and dragged in from its own side by a hand |
| `f.sticker("👋", x, y, w, t, end)` | an emoji. Over a full-screen scene, call it after that scene |
| `f.card(title, note, values, x, y, w, t, end)` | white card, number changes on every frame |
| `f.orbit(t, end, nodes, lit, lit_at)` | white page: the speaker shrinks to a circle in 0.6 s, tagged round icons circle them, one can ring |
| `f.phone(html, t, end)` | phone on black rises tilted and squares up |
| `f.panels(items, t, end, dim_at, bar, bar_label)` | white page, three titled cards; greys and blurs, then a blue bar with a running number wipes across |
| `f.call(t, end, top_html, name, who)` | video call: the speaker shrinks into the lower tile, controls pop in one by one |
| `f.blur_cut(t)` | two frames of blur out, three in |
| `f.line_cut(t, "v" or "h")` | line screen over the old shot; peaks on the cut frame at about 0.64, gone in 3 more |
| `f.flash_cut(t)` | one blocky frame, then negative, cyan, blown out. Once per reel |
| `f.tint(t, "rd" or "gn")` | one hit of red or green over everything |
| `f.do("...")`, `f.sound(name, t, vol)` | raw GSAP, one extra sound |

Entrances for `enter=`:
- `slide`: rows come from opposite sides, 130 px, slowing over 0.85 s. With `flicker=True`: two blurred frames, two of the giant cyan serif, one empty, then the type.
- `glow`: cyan and glowing, white in about 10 frames.
- `wipe`: red edge. One line goes left to right in about 14 frames, a stack goes top to bottom in about 6.
- `cells`: 40 px blocks drop in columns, about 10 frames.
- `goo`: blobs swell and join, about 5 frames.

## Sound
Bed low (about -31 LUFS under the voice), and lower still in the phone scene: `music.quiet` in `reel.json` is `[from, to, volume]`.
Every arrival and change has one short sound, on its frame or one after. Parts add their own. Low hits only on the big ones: a headline landing, a tint, the flash. Ticks under typing, one tick per chip, soft whoosh into blur cuts and shrinks.
Final mix -14 LUFS, peak under -1 dBFS.
Nothing is cut to a beat: the words set every time.

## What breaks
- `f.at("door")` finds the first "door" in the whole reel. A sticker on the wrong one sits there for ten seconds. Look at the sheet.
- The clip may already have jump cuts. `cut` reports them; split the take there or the cutout and crop jump mid-headline.
- Zoomed in, the hair rises and hides the top row. For a stack of three use `f.cam(..., 1.0, 1.04)`.
- End the hook's text on the frame the speaker starts to shrink, or it hangs over the white page.
- In kit.js keep template strings out of `querySelectorAll`; the renderer refuses them.
- Bottom of the last row at y 1020 or higher up, or it runs into a desk microphone.
- The sheet shows half-second steps. Entrances last 5 to 14 frames, so use `strip` to see them.
