# uikit: the board, the camera and the demo pieces

`scripts/uikit.py`. Everything is html strings positioned in px, animated on the reel's GSAP timeline `tl` at reel seconds. Motion goes through `UIK` (curves from motion-toolkit): things travel in on `kit.land`, opacity snaps on in about 3 frames, springs only for payoffs.

## Setup

```python
r = PaperReel(RD, P, pop=False, keywords=[...])   # pop=True for the head breakout
ui = UI(r)                                        # CSS, the Inter font, the UIK js helpers
fl = Flow(r, ui)                                  # the board, its camera, the three states
bd = Board(fl)                                    # scenes along a path, a line and a camera flight between each
...
fl.build()                                        # before r.build()
r.build()
```

## Flow (states and camera)

| Call | What it does |
|---|---|
| `fl.state(t, "full" / "split" / "canvas")` | a 0.5 s move starting at t. full and split are the engine's camera morph; canvas slides the band 900 px down with motion blur |
| `fl.cut(c, state)` | the same, centred on jump cut c |
| `fl.look(t, (x, y, w, h), d)` | the board camera frames that board rect, from t to t + d, in the view of the state it arrives in |
| `fl.link(pts, t, dur)` | an accent line drawn across the board (`Board` does this for you) |
| `fl.add(html, x, y)`, `fl.card(...)` | a raw scene or card at board px |
| `fl.state_at(t)` | the state at t |
| `fl.VIEW` | where framed rects land on screen: split (100, 280, 880, 540), canvas (100, 280, 880, 955), split with the breakout (100, 270, 880, 370) |
| `fl.drift = 0.025` | the camera keeps pushing in slowly while it holds |
| `fl.build()` | layouts, band and camera keys, serif captions in canvas, the cut check and the on-screen share |

Captions: split uses black grotesk at the seam (y 878), full uses white two-tier lines on the chest, canvas uses serif caps at y 1380.

### Head breakout

`Flow(r, ui, breakout=dict(crop=(x, y, w, h)))` with `PaperReel(pop=True, face=(eyes x, eyes y))`.

| Key | Default | Meaning |
|---|---|---|
| `seam` | 1060 | the band's top edge, with the eyes on it |
| `zoom` | 0.8 | band video scale for a 4K source (smaller sources are scaled to the same size) |
| `crop` | none | a box round the head in `base.mp4` px, with room for leans. Gives the crisp cut-out and is much faster than the full frame |
| `cap` | 705 | the caption line in split. The build prints where the head tops out: if there is a lot of room under the line, raise this number and the board gets that room |
| `cap_full` | 340 | the caption line on the full shot, above the head |
| `pop` | 390 | how far over the seam the cut-out reaches |
| `kind` | `lift` | `lift` is a crisp subject mask (needs the crop); `person` is a soft matte |

In canvas the band slides further so the head leaves too, and no cut-out is made there. A mic arm or chair that touches the speaker can come along with `lift`: tighten the crop.

## Board (scenes)

Call scenes in time order. Each one flies the camera at `t0 - 0.3` over 0.75 s. A scene's html uses its own 1080 x 1200 px box.

| Call | Use |
|---|---|
| `bd.card(t0, inner)` | the rounded 864x486 card (a stat, a list) |
| `bd.image(t0, r._asset(path))` | a 960x540 capture card (a headline, a page) |
| `bd.scene(t0, html, rect=None)` | any html. Framing is picked for you: a phone over the band shows its top, a phone in canvas shows whole, a window frames the window |
| `bd.zoom(t, i, (x, y, w, h), d=.55)` | push in on part of scene i: a menu, a sidebar, a chart |
| `bd.card(..., bg="plasma", until=t)`, `ui.fs(..., stage="plasma")`, `ui.plasma(at, until)` | a moving plasma ground behind white type. `until` stops it drawing (default t0 + 12) |
| `bd.stack(t0, inner, bg=...)` | the next card rides up over the last `card()` or `image()` while that one sinks back. For the next step of the same thing: a list, then its number |
| `bd.deck(t0, cards, beats, size=(860, 400), end=None)` | cards in 3D depth. Opens on the tilted deck, then flies to each card on its beat (at least 0.75 s apart); passed cards fade. `end` pulls back to the whole deck. Use it in canvas |
| `bd.pos(i)`, `bd.rect(i, ...)` | board coordinates, for something that flies between two scenes |

- **A recurring element:** build it again as a new scene with its earlier state already shown, and reveal the next part on its word (`order_list()` in `examples/board_order_page.py`).
- **A scene that stays through a state change** needs a new framing: add `bd.zoom(C[k] - 0.25, i, rect)`, or it sits too low, behind the captions.
- **Canvas is for tall things.** A single card in canvas leaves half the screen empty. Use phones, tall windows and decks.

## The pieces

| Piece | Html | Animate |
|---|---|---|
| macOS window | `ui.win(x, y, w, h, title, body, wid=)` | `UIK.show(sel, t, {y, x, s})` |
| Claude app | `ui.claude(p, active, recents, chat, panel)`, `ui.claude_panel(p, name, body, code=)` | ids `{p}_nav_artifacts`, `{p}_share`, `{p}_code` (`ui.code_typing`) |
| share menu | `ui.share_menu(p, x, y, items=[(label, icon)])` | `{p}_menu`, rows `{p}_mi<k>` |
| cursor | `ui.cursor(p)` in the same box as its targets | `ui.move(p, [(t, x, y), (t, "#target", "click"), (t, "#target", [dx, dy])])` |
| typing, counting | an empty span with an id | `UIK.type(sel, text, t0, t1)`, `UIK.count(sel, 0, 90, t0, t1, {pre: "$"})` |
| state change | | `UIK.setAt(sel, t, {to}, {from})` seeks cleanly both ways |
| desktop and dock | `<div class="desk">` + `ui.dock(p, icons)` | items `{p}_d<k>`, dots `{p}_dd<k>`, tooltip `.dktip` |
| app icon | `app_icon("calc", size, colour)` | `UIK.pop(sel, t)` (the one spring) |
| mock apps | `quote_calc(p)`, `planner(p, logo)`, `agents(p)`, `dashboard(p)` | their ids are in uikit.py. The data is a made-up bakery: change it to suit |
| phone | `phone(x, y, w, h, inner)`, `lock(inner)`, `ios(id, icon, app, title, body)` | notifications: `UIK.show` on each word |
| text thread | `chat(cid, name, [("l", text), ("r", text), ("att", html)])` | bubbles `{cid}_b<k>` |
| website | `site(sid, name=, title=, text=, form=, fields=, button=)` | call button `{sid}_call`, form `{sid}_form`, rings `{sid}_callr`, `{sid}_formr` |
| lines and charts | an svg path with `pathLength="1"` | `UIK.draw(sel, t, d)`, `UIK.grow(sel, t)` |
| a dot along a line | `<div class="hubpk">` | `UIK.packet(sel, t, x0, y0, x1, y1)` |
| follow card | `bd.card(t0, ui.ig_follow("s9"), bg="#0F1115")` | `ui.ig_follow_tap("s9", t0, at("follow"))`. The profile is `ui.IG_PROFILE` |
| logos | `r.logo_svg("gmail", 66)` | fetch new ones with `long-video-to-reels/scripts/fetch_logo.py` |
| icons | `ico(name, size, colour, stroke)` | the names are the keys of `IC` in uikit.py |

Text sizes: a scene framed at about 0.8 scale still reads on a phone. Anything smaller needs a `bd.zoom`. Wide shots of a whole app are too small: frame tight and follow the action.

## fxkit: entrances and the comment CTA

```python
from fxkit import FXKit
K = FXKit(r, ui, bd)
K.fx("deal", "#s1_card", t, x=260, y=120, rot=12)      # also flip, drop, stamp, iris, wipe, bloom, draw, bump, dim, away
K.turn("#front", "#back", t)                           # a card turns over
K.cta(t0, "ORDER", "example.com/guide", t_word=..., t_word_end=..., t_send=...)   # comment typed, then the DM with the link
```
`K.repo_hook(...)` is a hook card for a free GitHub repo.

## floatkit: floating mode, burns and punches

```python
from floatkit import Float, punches, transitions, bookends
fx = Float(r, ui)
fx.scene("s2", html, a, b); fx.ins(["#s2_a", "#s2_b"], a); fx.outs(["#s2_a", "#s2_b"], b - 0.18)
BURNS = [(C[3], "burn-44"), (C[7], "burn-37")]
punches(r, C, skip=[t for t, _ in BURNS])              # every other cut: an 8% move over 0.5 s, alternating in and out
transitions(r, ui, burns=BURNS)                        # a burn and a whoosh, both peaking on the cut
bookends(r, ui)                                        # a burn into frame one and out of the last frame
fl.build(check=False); fx.build(); r.build()
```
Burn clips: `burn-02`, `-20`, `-33`, `-37`, `-40`, `-43`, `-44`. `ui.burn_clip(t, name)` places one alone. `transitions` and `punches` work on board reels too.
