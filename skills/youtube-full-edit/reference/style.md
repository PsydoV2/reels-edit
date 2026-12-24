# The liquid glass figure look

Calm glass cards and animated figures beside the speaker, over full-frame footage. The working version of everything here is
`scripts/figures_template.py`. Coordinates are CSS px in a 1920x1080 composition, rendered at 4K (`--resolution 4k`).
For the default flow look, read `flow.md`; its rules on when a visual is allowed apply here too.

## Layout

- **Face keep-out** at 1.0 zoom, for a person sitting in the middle: x 840 to 1250, y 200 to 640. Measure it on your own footage and grow it with the zoom (1.12 is about 12% more, around the face anchor at 51% across, 40% down).
- **Left column:** x 80 to 760.
- **Right column:** x 1180 to 1860. If one side of the room is bright (a window, a white wall), give figures there a soft dark shade or the darker glass tint.
- **Chest band:** y 840 to 980, centred. Use it for one-line points and the waveform pill. Hands will pass behind it, which is fine.
- **One figure per column at a time.** A new figure replaces the old one; it doesn't stack.
- **Picture-in-picture:** only while a real structure is explained (a workflow, tools wired together), about once a minute at most. The speaker sits top left at x 40, y 40, 560×315, radius 26, with a 1px light rim. Behind it, the same footage at blur 46px, brightness .48 ("frost"). The diagram fills x 640 to 1880.

## Type

```css
.tx{font-family:"Montserrat";font-weight:600;letter-spacing:-.015em;
    text-shadow:0 2px 18px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.45)}
.sf{font-family:"Helvetica Neue", Helvetica, Arial, sans-serif;font-style:italic;font-weight:400;color:#FF8A3D;
    text-shadow:0 2px 18px rgba(0,0,0,.5)}
.hd > span + span{margin-left:.24em}   /* the italic serif crowds the sans without this */
```

- **Pairings:** Montserrat 40 to 46 px with Helvetica Neue 58 to 72 px for the accent phrase. Labels are Montserrat 500, 19 to 21px, 72% white. Code is JetBrains Mono 21px.
- **Font loading:** load from Google Fonts with `display=block`. HyperFrames embeds fonts only from `font-family` declarations, not the `font:` shorthand.
- **Never use:** all-caps slam headlines, chrome gradient text, stamps or rotated tags.

## Calm liquid glass (windows and cards only)

```css
.lg{position:absolute;isolation:isolate;overflow:hidden;--tint:.32;
  background:linear-gradient(165deg,rgba(255,255,255,.09),rgba(255,255,255,.025) 45%,rgba(255,255,255,.045)),rgba(16,16,20,var(--tint));
  backdrop-filter:blur(14px) saturate(150%);
  box-shadow:0 16px 40px rgba(0,0,0,.28),0 2px 6px rgba(0,0,0,.18),inset 0 1px 0 rgba(255,255,255,.22)}
.lg::before{ /* 1px rim, brighter top-left */ padding:1px;
  background:linear-gradient(140deg,rgba(255,255,255,.42),rgba(255,255,255,.06) 35%,rgba(255,255,255,0) 60%,rgba(255,255,255,.12)); /* mask-composite exclude */ }
.lg.dk{--tint:.45}   /* over a bright background, and for code and browser windows */
```

- **Edge refraction:** a per-element lens map (canvas → `feImage` → `feDisplacementMap`), applied as `backdrop-filter: url(#lgfN) blur(14px) saturate(150%)`. Settings: bezel `min(18, h*.22)`, scale `min(30, h*.22)`. The `lens()` block in the template builds it.
- **No sheen sweeps, no glow pulses on glass.** They pull the eye off the content.
- **Text over footage without a container:** use a soft dark shade behind it, a radial black blob blurred 18px: `.shade` in the template.

## Motion vocabulary

- **Enter:** `inUp` animates opacity 0→1, y 24→0, scale .97→1, blur 12→0. Duration .6s, `power3.out`. Start it 0.1 to 0.3 s before the anchor word.
- **Leave:** `outUp` animates opacity→0, y −12, blur 10. Duration .4s, `power2.in`.
- **Objects that land** (logos, pins, cores): `pop` with `back.out(1.7)`. Use bounce only for a map pin.
- **Lines and charts:** draw them with `strokeDashoffset`.
- **Living details** keep a figure alive while it's on screen: orbiting satellites, packets running along connector lines, a logo that turns while an assistant is working, a blinking caret, radar pulses, a gauge needle with an elastic settle.
- **Per-frame figures** (globe meridians, waveform bars, orbits, points along a path) use `driver(t0, t1, fn)`, so they render correctly at any seek time.
- **Density:** visuals only for sources and systems (see `flow.md`). Leave plain footage on the sentence that is the point, with a slow push-in instead of a graphic.

## Turning a sentence into a figure (see `figures.md`)

- "The tech advanced": a chat bubble turns into an agent core with orbiting tools.
- "Coding agents": a code window, a logo spinning, task lines appearing.
- "Browser agents": a browser window, URL typing, a cursor clicking a product.
- "Agents connect to tools": a hub and spokes to real logos, with packets and micro-actions per app (unread badge, cells filling, file drop, hearts, progress bar).
- "What's working": a live line chart. "Best sellers": ranked bars with product icons. "Near you": a map, pin and radar.
- "Same tech, different way": a chip routing to Chat, then switching to Agent.
- "Capabilities / faster": a capability grid lights up and a gauge sweeps.
- "Jargon": a word cloud collapses to a dot. "Everything online": a globe with orbiting apps.
- "Voice": a waveform driven by the speaker's real loudness.

## Camera (compositor zoom events)

`{t, s, dur, x}` in edited seconds. `x` is a sideways reframe as a fraction of the width, clamped to the zoom margin.

| Move | Event | When |
|---|---|---|
| Punch-in | `s 1.12, dur 0` at a cut | the cut shows a visible head jump (cutdiff ≥ 5.5) |
| Punch-out | `s 1.0, dur 0` at the next cut | alternate with punch-ins |
| Push-in | `s 1.08 to 1.10, dur 1.2 to 1.4` | the sentence that is the point |
| Reframe | `x ±0.04 to 0.05` with `s ≥ 1.08`, `dur 1.0 to 1.2` | a figure arrives on the opposite side |
| Reset | `x 0` | a centered element (chest-band text, waveform) |

The ease is `bezier(.72,0,.22,1.10)`: slow-fast-slow with a small overshoot.

## Sound (dBFS gain on the SFX bus)

Sounds come from the effects library, picked by kind. See `sound.md`.

| Sound | Gain | Use |
|---|---|---|
| Pop | −29 to −31 | figure in |
| Pop (soft) | −33 to −34 | text in |
| Ding | −29 to −30 | logo connects, "top seller", gauge settles |
| Tick | −36 to −40 | typing, bars, small lights |
| Swish | −31 to −32 | lines drawing, a collapse |
| Whoosh | −28 to −29 | into or out of the picture-in-picture |

Mix voice to −14 LUFS with a lookahead limiter at −1.5 dBFS.
