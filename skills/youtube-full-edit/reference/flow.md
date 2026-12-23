# Flow: one floating board over the video (flowkit)

The default look. `scripts/flowkit.py` is the engine; it imports the recreated app windows from demo-board-shorts's `uikit.py`. Worked
examples: `scripts/flow_template.py` (a 51 s section) and youtube-hook-intro for openings.

## When to use a visual

- **Default: cut.** Most of the video is the speaker full frame, cut tight. Hard jump cuts get a move-through
  (`fl.through(c)`); soft cuts stay plain (`Flow(c, cuts=HARD)` checks only the hard ones); a slow push on the point.
- **A source** they reference (an article, a study, a site, a post, their own screen) gets a receipt: the real capture,
  shown floating in split.
- **A system or concept** they describe (how an assistant browses, a request turning into data and results, a workflow,
  how two things connect) gets one connected visual for as long as they explain it, then back to the speaker.
- **Never** for lists, examples, opinions, stories, jokes, or claims with no source. Aim for the speaker on 80 % or more of
  the frames.

## What it looks like

- **One board, floating in the video.** Every graphic in a section is a scene on one board: recreated product UI
  (uikit windows, the Claude app, phones, chats, stores, dashboards), real captures, diagrams, and lines of the spoken words.
  The board has no background. Cards float over the footage with drop shadows; text has a soft shadow.
- **The camera flies scene to scene along an orange line.** The line draws from the last scene to the next at
  t-0.45, the board camera leaves at t-0.3 and lands at t+0.45 on an S-curve with motion blur. Nothing pops in from
  nowhere. Scenes sit 2600 px apart, so a neighbour never shows until the camera flies to it.
- **Three states.**
  - `full`: the speaker full frame, nothing floating. Claims, stories, the point (slow push-in).
  - `split`: the speaker slides left 470 px and the scenes float on the right. Most graphics.
  - `canvas`: a scene takes the middle. The video behind it blurs and dims (a focus pull, not a background), and the
    words run under it as blur lines. Keep it short: tall demos, a list filling up, and hiding cuts that fall close
    together.
- **A thread.** One scene comes back near the end (`bd.back`). It still holds the state it was left in (the chat
  window gets its reply and the Approve click).
- **Every jump cut hides inside a move.** Plan the states from the cut list first: `fl.cut(c, state)` centres a 0.5 s
  move on the cut. Cuts while the speaker is full frame use `fl.through(c)`, a 0.5 s camera move (wide ↔ 1.09) centred on the cut.
  No hard punch-ins. `build()` prints `flow: every jump cut is inside a move` or the cuts that still show.
- **Smooth, never snappy.** Even S-curves over 12-20 frames with smear motion blur (motion-toolkit) on the footage, the
  board panel and the board camera. No whips.
- **Type**: Montserrat (or Helvetica) for main text, Instrument Serif italic for the one highlight word; the
  recreated UI uses the same (flowkit overrides uikit's Inter; add `class="serif"` for an italic serif word in a scene).
- **Words rise out of a blur.** Captions under a canvas scene and lines on the board are `fx/blur_line` (each word on its
  spoken time, one orange serif accent). One set of words on screen at a time: no board label
  that repeats the caption.
- **Sound**: quiet UI sounds. A tick for each click and keystroke, a pop when something lands, a ding when a number or
  a result lands. No whooshes in long-form. Intros keep their music bed.
- **Grade**: `scripts/grade.py base.mp4` before building (lift look: shadows and mids up a little, black point kept,
  no added saturation or warmth). The ungraded file stays as `base_ungraded.mp4`.

## Code

```python
sys.path.insert(0, os.path.expanduser("~/.claude/skills/youtube-full-edit/scripts"))
from ytkit import Comp
from flowkit import Flow, Board, Words, ico, phone, lock, ios
w = Words(RD, fix={"2nd": "second"})      # reel_cut's words.json / cuts.json; fix = on-screen spellings
c = Comp(P, w.D); c.base("base.mp4")
fl = Flow(c, cuts=w.cuts); ui, J = fl.ui, fl.js          # ui: uikit pieces; J: timeline js (UIK.show/type/count/setAt...)
bd = Board(fl)
fl.state(0, "full"); fl.state(w.at("shop page") - .3, "split"); fl.cut(w.cuts[0], "canvas"); fl.through(w.cuts[3])
fl.push(w.at("bold") - .2, 1.08, 1.3)                    # the point: slow push-in
i = bd.scene(t0, ui.win(110, 120, 980, 620, "Shop", body), rect=(110, 120, 980, 620))
bd.card(t0, inner_html, w=860, h=600)                    # a white card; bd.image(t0, path) for a capture
bd.text(t0, w.words(a, b), accent=["data"])              # the spoken words on the board, blur-in
bd.fxscene(t0, "kinetic_type", words=..., accent=[...])  # any fx effect as a scene
bd.zoom(t, i, (x, y, w, h))                              # push in on part of a scene
bd.back(t, i)                                            # the thread: fly back to an earlier scene
fl.captions(w.words(), accent=[...])                     # blur captions while a scene fills the frame
fl.build(); c.write()
```

| Call | What it does |
|---|---|
| `fl.state(t, s)` / `fl.cut(c, s)` | a 0.5 s move into `full`, `split` or `canvas` starting at t / centred on cut c |
| `fl.through(c)` | a cut while the speaker is full frame, hidden in a 0.5 s camera move |
| `fl.push(t, s, d, x)` | slow push-in (house curve), x slides the speaker (fraction of the width) |
| `fl.hide(c)` | mark a cut hidden by something else (a hard scene change in an intro) |
| `fl.look(t, rect, d)` | point the board camera at any board rect |
| `fl.fx(name, t0, t1, box, **o)` | an fx effect as html to put inside a scene (scene-local box) |
| `bd.scene / card / image / text / fxscene` | place the next scene: line from the last, camera flight to it |
| `bd.zoom(t, i, rect)` / `bd.back(t, i, rect)` | push in on part of scene i / return to scene i |
| `Words(rd, fix).at(phrase, after=)` / `.words(t0, t1)` | word times on the edit (phrases match the fixed spellings) |

Scene html is positioned in a 1200 x 900 box; `rect` is the part the camera frames. In split that rect fills an
770 x 900 view on the right (a 980-wide window shows at 0.79, text 29 px reads at 23 px). In canvas it fills 1540 x 800
in the middle (capped at 1.6x).

## Gotchas

- **Balanced html.** One unclosed `<div>` nests every later scene inside it, and they land off camera. `fl.add`
  refuses a scene whose `<div>` and `</div>` counts differ.
- **Checking in a browser:** `tl.seek(t)` suppresses callbacks, so typing, counters and drivers look empty. Use
  `tl.seek(t, false)`. HyperFrames renders them fine.
- **Python 3.9:** no backslashes inside f-string expressions; build any html with quotes in a variable first.
- **Do not give the board a patterned background.** A dot grid painted across a 9000 px layer made 4K renders about 8x slower. If
  you want one, make it a screen-sized layer.
- **Render with `-w 3`** (three workers). A 100 s 4K section renders in about 8 minutes.
- **Long videos:** the whole edit isn't one HyperFrames comp. Render it in
  chunks of 2-4 min, each its own comp with its own Flow; worked example `scripts/flow_full_template.py`. One global
  pre-pass plans the states and the camera (move-through on every hard cut while the speaker is full frame, pushes that never
  overlap a cut, warnings for a hard cut that would show in split), then each chunk applies its slice with
  `Flow(c, cuts=..., start=(x, scale))` so it opens on the framing the last chunk ended on. Chunk bounds sit on a
  keyframe of the graded base (grade.py writes one every 12 frames) where the speaker is full frame and nothing moves for 1 s,
  so each chunk's footage is a stream copy that starts at media offset 0 (an offset like 0.267 s rounds to the wrong
  frame). Scenes don't cross a bound. SFX go in one global plan.json; `render_reel ... audio` mixes them with the
  voice, and `--join` concats the chunk renders (stream copy) under that track.
- **Split windows can't hold a hard cut** (a move-through would pull the speaker back to the middle). Start or end the split
  on the cut, switch to canvas over it, or leave the visual out.
- **Facts**: everything in a mock app window is illustration. Never put a number or claim on screen that the speaker did not say. A
  shopping prompt can show "Fits me / Two brakes / Under my budget", not invented prices.
