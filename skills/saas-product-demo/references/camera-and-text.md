# The 3D wall, the camera and the text layer

## Layers (compositions)
| Track | Composition | Holds |
|---|---|---|
| 1 | `bg` | backdrop: dark gradient, subtle grain or dots, brand glow |
| 2 | `world` | the camera rig and the screen wall |
| 3 | `type` | all kinetic text, scrims, CTA |
| 5+ | audio | music, one clip per voice line, one per SFX |

## The wall
Screens are real-size app frames (e.g. 1600x1100) placed on a 2x2 grid with gaps:
`A (0,0)  B (1800,0)  C (1800,1300)  D (0,1300)`. Each screen has the app shell (window chrome, sidebar) and its parts as separate absolutely positioned elements with ids, so the timeline can animate them.

## The camera rig
Three nested divs inside a viewport with `perspective: 1800px`:
```
#vp (perspective, transform-style: preserve-3d)
  #cam-dolly   -> translateZ (how close: z = P * (1 - frameWidth / W))
    #cam-pos   -> x, y (puts the target point at the anchor in frame)
      #cam-rot -> rotationX / rotationY / rotationZ (tilt around the anchor)
        #wall  -> the screens
```
Describe each shot as a key: a point on the wall, a frame width (how much of the wall fits across), and three angles. Keep a list of `(start, end, ease, key)` that is **contiguous** so the camera never stops:
```python
CAM = [(0.0, 1.75, "none",        K(WALL, 6400, 48, 4, -8)),        # far, tilted
       (1.75, 2.45, "expo.inOut", K(pt("A.url", .42), 1200, 16, -18, -3)),  # dive
       (2.45, 2.85, "power1.inOut", K(pt("A.url", .52), 1130, 14, -15, -2)), # glide
       (4.6, 5.05, "power3.inOut", K(pt("B.prog", .4), 1200, 8, 12, 2)),    # whip right
       ...]
```
Emit one `tl.fromTo` per rig div per key from the previous key to this one. Moves:
- **dive**: `expo.inOut`, big frame width to small, angle eases off
- **glide/truck**: `power1.inOut` or `none`, same width, point slides along a field
- **tilt down**: point moves down a list, rotationX changes a few degrees
- **whip**: `power3.inOut`, 0.4-0.5 s, to the next screen, add a short whoosh
- **pull back**: `expo.inOut` to the whole wall, then blur + darken it (rack focus) behind the end card
Vertical gets its own `CAM_V` list on the same times, framed for a tall frame (smaller frame widths, UI framed low).

Give the HyperFrames root `data-motion-blur="on"` for natural blur on whips.

## UI events (in the world timeline)
- typing: `clipPath: inset(0 100% 0 0)` → `inset(0 0% 0 0)` with `ease: "none"` or steps
- checkbox: scale 0.4 → 1 with `back.out(2.4)`, one per beat
- progress bar: `scaleX` from 0 with `transformOrigin: left`
- tab open: pop + content swap at the spoken file name
- cursor: move with `power2.inOut`, press = scale 0.82 yoyo for 0.07 s, button scale 0.965 at the same time
- spinners and pulses: deterministic `repeat` counts that fit the timeline, never infinite

## Text effects (type composition)
| Effect | How |
|---|---|
| Letter slam | split into chars; each from `scale: 2.2, opacity: 0, filter: blur(10px)` to 1 with `expo.out`, 0.03 s stagger; first char lands on the word |
| Word rise | each word in an `overflow:hidden` mask; from `yPercent: 110` to 0, `expo.out`, 0.06 s stagger |
| Underline sweep | an absolutely positioned bar under the key word, `scaleX` 0 → 1 from the left, brand accent color, starts on the word |
| Scramble-in | mono text; precompute 6-10 random strings in Python (seeded) and swap them on a fast stepped tween, ending on the real string at the spoken word |
| Counter | odometer: a vertical strip of digits per place, `y` steps to the final digit, ticks on beats |
| Strike-through | a line `scaleX` 0 → 1 across the old way ("Stop X.") |
Scrims (soft dark gradient behind text) keep it readable over the UI. In 16:9 keep text in a left column; in 9:16 a top band.

## Timing discipline
Everything lives in the build script as numbers: voice starts, word hits, beat grid, camera keys, UI events, SFX. Derive SFX times from the UI event times so they can't drift.
