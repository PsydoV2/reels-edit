# Split-screen whiteboard: the look and how it is built

## Layout (1080x1920)
- Board y 0-960: #f9f9f8 with a faint 60 px grid. The top 260 px stay empty for the app's header. Content y 276-850. Captions y 872-940.
- The speaker is below. The plate is 1388 px wide (wider than the phone) so the split view can sit at 0.8 and show shoulders and hands, with 130 px or more above the head.
  A tighter crop feels zoomed in on the face, and a head close to the board's edge feels cramped.
- Full frame: the board lifts off the top while the speaker grows to fill the phone (0.7 s, one move). Big words at y 404, just above the head.
- Type: Geist. Captions 50 px semibold. Big words 112 px bold, white with the key word orange. File names in Geist Mono.
- Colours: ink #202020, orange #e8501f (what is being named now), green check (done), each brand's colour only on its own logo. White cards, thin grey lines, soft shadow.
- The footage keeps its natural colour with a gentle exposure lift (`grade` in reel.json changes it).

## Motion
- Parts rise 46 px while fading in over 0.5 s, then hold still. Nothing overshoots, nothing loops.
- The tool being named: an orange line runs to it, it gets an orange outline, then a green check when that step is done.
- Clear a scene 0.22 s before the next take starts (`clear`), or the two ghost over each other.
- Hard jumps in the footage hide in a small eased push with a little defocus. `finish()` adds these by itself, and skips any that fall under a layout move.
- Numbers count with `count()`: they change only on whole finished frames, or motion blur smears the digits.
- One picture per sentence, 2-4 s each. A long sentence keeps the same picture and adds to it.
- Pace: takes are trimmed to the voice and run at 1.08x, so there is little space between sentences and no word is cut.

## Writing scenes
`scenes.py` gives `scenes(v, at)` (board markup for version v), `big(v)` (full-frame lines) and `CSS`. `from parts import *` for `node`, `logo`, `TICK`, `tile`, `wires`.
`scenes.js` runs after the kit. Times are `at("take", seconds)`, in the seconds `board cut` prints; `at("take", -.22)` is just before the take. Trimming and speed are worked out for you,
so all hook versions share one body. Guard hook-only scenes with `if(V==="A")`.

| helper | does |
|---|---|
| `rise(q,t,{y,g,s,r,d})` | part comes in; `g` staggers a group |
| `clear(q,t)` / `leave(q,t)` | scene goes / one part goes |
| `draw(q,t,d,g)` | a line draws itself (path needs `pathLength="1"`) |
| `light(i,t)` then `calm(i,t)` | orange line and outline to chip i, then its green check |
| `ringOn`, `tickOn`, `fade` | outline, check, plain fade |
| `type(q,t,d)` | types the element's `data-text` |
| `count(q,to,t)` | a number counts up |
| `lift(t,scene)` / `lower(t,scene)` | board leaves and the speaker fills the frame / board returns |
| `word(q,t)` / `wordsOff(q,t)` | a big word lands / the line goes |

`sfx.json` rows are [take, seconds, sound, volume]: `pop1`/`pop2` for a card landing, `tick1`/`tick2` for checks and typing. About one every 1-2 s, volume 0.1-0.3. Burn whooshes are added for you.

## reel.json settings
`speed` 1.08 · `burns` [[take, clip], ...] · `loop` true · `music` {file, bar, from, lufs -32} or false · `down` {y, scale} (worked out from the face) ·
`crop_x` {take or clip: source px} if the face finder is wrong · `head` {take: seconds} to force a take's first sound · `names_said` spellings for the transcriber, such as "HyperFrames, FFmpeg." ·
`grade` an ffmpeg filter in place of the exposure lift.

## Burns and the loop
- The burn peaks on the cut: `burn-44` from hook to body, `burn-40` from body to call to action. A burn that peaks beside the cut looks like a mistake.
- The loop: `burn-02` is split over the ends. The reel ends on its white frame and opens on the frame after, so a replay has no seam. Screen blend cannot be seen on a white board,
  so a plain copy covers its brightest frames.
- To use your own burn, keep the file name and match the peak frame and length in the `peak` table in `tools/board.py`.
- The music is a whole number of bars, its last second crossfaded into the second before its first. The whoosh is split over the loop too.
- Another track needs its bar length in seconds (240 / BPM for 4/4) as `bar` and a start on a bar line, at least 1 s in, as `from`. The bundled bed is 96 BPM: bar 2.5, from 2.5.

## What breaks
- Anything placed before 0 shifts every graphic off the voice. The kit throws an error instead.
- An element with a CSS `transform` that GSAP also moves jumps. Wrap it.
- A shape that is filled in before its cue shows as a white box over the hook. Start it at opacity 0 with `rise` or `fade`.
- Render at 240000/1001, never 240, or captions land between frames and two groups blend.
- Never run several `npx hyperframes` at once: they collide while updating. The tool calls one pinned copy.
