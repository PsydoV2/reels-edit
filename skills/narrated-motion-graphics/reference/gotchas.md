# Gotchas

Each of these has cost someone time.

## Picture

- **Show and hide with `display`, never `visibility`.** The player hides things while loading and GSAP
  records "hidden" as the start value. `scene()` already does this.
- **`fromTo` renders its "from" immediately.** On an element another tween also moves, add
  `immediateRender: false`, or it will sit in the wrong state from frame 0.
- **`onUpdate` does not fire when the renderer seeks.** Per-frame work goes in `ticks.push`.
- **A `filter` tween replaces a CSS `filter`.** Blur a word that has a `drop-shadow` glow and the glow is
  gone afterwards. The kit's glows are `text-shadow` / `box-shadow` for this reason; keep yours there too.
- **Gradient text (`background-clip: text`) must be one text node.** Letters wrapped in their own animated
  spans don't paint. The kit uses flat colours with glow instead.
- **Parked off-screen is not hidden.** An element at `x: 2000` with `scaleX: 2` reaches back into frame.
  Hide waiting elements with `opacity: 0` and reveal them with `tl.set`.
- **A white flash that fades slowly is fog.** Three frames (`flash(t, .2, .1)`).
- **`clip-path` wipes cut off glow.** Give the inset negative margins (`inset(2px -140px 2px -140px)`).
- **Don't tween CSS-variable colours.** GSAP can't interpolate `rgba(var(--a-rgb), .5)`. Use `ACC`,
  `A(0.5)`, `BLUE`, `B(0.5)` in tweens.
- **`cometTo` calls must be in time order** across the whole film. A late-added early move makes the comet
  jump. If a scene needs the comet before the previous scene's last move ends, shorten that last move.
- **`sliceable`'s builder runs twice.** No `rnd()` inside it, or the halves differ along the cut.
- **Long lines run off the frame.** `hero()` fits itself; give `line()` a `maxW`.
- **A scene that opens empty.** If the hero arrives on the fourth word, the first second is black with a
  dot. Start with its container, large, or bring something in on word one. `tools/deadair.py` finds these.

## Checks

- `npx --yes hyperframes@0.10.41 check` reports things that are fine here: `font_family_without_font_face` for Anton
  (only if a style's `fonts/` folder was not copied into the project), `content_overlap` at moments when letters are mid-stretch
  or things are falling, `text_below_floor` for the corner read-outs (small on purpose),
  `composition_file_too_large`, and `line_unread` for a caption row that is up for under about two seconds
  because its sentence is short. Look at a frame at the reported time before changing anything.
- `tools/deadair.py` only sees bright shapes on a dark ground. A 2 px line drawing itself, a light ground,
  grain or footage all defeat it (its header says how to adjust it). The strips are the check then.
- Stills (`tools/snap.py`) answer "is it laid out right". Only strips (`tools/strips.py`) and
  `tools/deadair.py` answer "does it move". Don't sign off on stills.
- `fps=1/N` contact sheets from ffmpeg don't land on the times you expect; use the tools.

## Audio

- A "hit" found by `music.py` can be a swell rather than a sharp attack; its time is where the level
  crosses, and the peak may be a tenth of a second later. Nothing to fix, but don't chase a frame.
- `N script words; M heard` with N ≠ M: read the "heard differently" lines printed above it. The
  recogniser splitting or respelling a word ("YouTube" heard as "you two", "colours" as "colors") is
  harmless, because the script's words keep their places. A word missing or added is a bad take.
- A text-to-speech voice may spell out a word written in capitals ("SKILL" read as letters). Give the voice
  a copy of the script with that word in lower case; keep `script.txt` as it should appear on screen.
- The Python scripts stay compatible with the macOS system Python (3.9): no backslashes inside f-string braces,
  no `match`.

## Files and delivery

- Keep the project on an ordinary local disk. External drives formatted exFAT can't hold `node_modules` or
  symlinks; copy finished renders there, nothing else.
- A high-quality render with footage or grain is about 100 MB a minute; a plain loud film about 30 MB.
  Many chat and phone paths stop at 25-30 MB, so make a bitrate-limited copy (SKILL.md, step 10).
- zsh does not split `$var` into words. Use the Python tools, or `eval`, rather than shell loops over
  space-separated lists.
- The Write tool refuses to overwrite a file a script changed since you read it. Use Edit, or patch with
  a small Python script that asserts each anchor string exists.
- Only touch files this work made. Reference reels and scratch renders go in a scratch folder, not among
  the user's own files.

## Pace, exits and overlaps

- **Tightening the pauses breaks exits timed from the next sentence.** With `W[next] - 1.0` and 0.5 s between
  sentences, an exit begins before the last word is said. Time exits from
  `WE[last] + 0.1` and run `tools/lastwords.py` after any change of pace or voice.
- **Two tweens on one element at once.** If a label's `blurIn` is still running when its `blurOut` begins, the
  label can stay on screen for good. Shorten the entrance or delay the exit so they never overlap.
- **A scene hidden before its exit finished.** `scene(id, t0, t1)` hides at `t1`; when exits move later, move
  `t1` too (`W[next] + 0.3`).
- **Text over the subject.** If the subject of a clip stays left of centre, lines laid on the left run
  through it. Look at six frames of a clip before choosing where words go.
- **Slowed 24 fps footage stutters.** Interpolate to 48 fps first (`reference/footage.md`).
- **The wrong download.** Music sites offer a preview MP3 and a full WAV; it is easy to save the preview under a
  .wav name. `ffprobe` what you fetched.
- **`deadair.py` goes blind with grain.** Film grain changes every pixel every frame, so nothing is ever
  "still". For soft films read the strips and the last-word sheet instead.

## When building a new style

- **`tl.set(el, { textContent: "02" })` shows "2".** GSAP reads a numeric string as a number. Change
  counters and numbered labels inside a `ticks` function, or keep a non-digit in the string.
- **Scaling line art thins its lines.** A drawing carried into the next scene at half size has half the
  stroke. Set `vector-effect: non-scaling-stroke` on its paths just before the move.
- **Typing shifts centred text.** `typeInto` reveals characters by `display`, so a centred or right-aligned
  line moves with every character. Pass `{ fixed: true }` (soft and blank engines) to reserve the width.
- **A new weight renders in a fallback font for the first frames.** Add it to the `document.fonts.load(...)`
  list at the bottom of the engine.
- **Scene files share one scope.** They are pasted into one function, so a top-level `const` in `02.js` is
  visible in `03.js`. Useful for carry-overs; a clash if two files declare the same name outside their
  `{ }` blocks.
- **A travelling point parked on a finished drawing reads as a stray mark.** Send it somewhere with a
  reason (the next thing to be drawn, a corner read-out) or hide it during holds.
- **Writing every scene before cutting strips.** Stills can look right while the strips show seconds where almost
  nothing changes. Prove three moments in motion first (`reference/new-style.md`).
- **`check` reads an extrude as the letter's background.** The contrast audit reads the first extrude shade under each
  letter as its background, so an extrude close to the accent scores very low. The engine darkens the extrude until it is about 3.9:1 from the face (`deep()` in `styles/loud/film.src.html`).
  Keep that if you change the extrude, or the check fails on a frame that reads fine.
- **A font HyperFrames doesn't bundle needs its own file.** Lint reports it as
  `font_family_without_font_face`. The loud style therefore ships `fonts/Anton-Regular.ttf` (OFL) and `new_project.py`
  copies a style's `fonts/` into `assets/fonts/`. Do the same for any new family.
