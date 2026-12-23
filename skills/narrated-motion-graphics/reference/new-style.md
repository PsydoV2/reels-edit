# Building a style that isn't built in

Use this when the user shows a reference video, or describes a look that is neither loud nor soft. The aim
is an engine as considered as the two finished ones, not one of them with different colours.

Expect to write the look yourself. Often every line of CSS and every visual helper is new, and only the
timeline, the clock and the scene plumbing are kept. That is normal, and it is what the blank engine is for.

## 1. Get something to look at

Ask for one or two example videos if there are none. If the user can only describe it, write the one-page
grammar below from the description, show it to them as a few stills (step 5) and correct from there; don't
build a whole film on a description.

Download a reference with whatever you have (`yt-dlp`, a video-watching skill, a file the user sends), then
cut strips from the file. If it was filmed off a screen, crop to the screen:

```bash
python3 tools/strips.py <reel.mp4> ref_a 0 9.6 5 8 300 1010:560:35:640     # start, seconds, fps, columns, tile width, crop
```

Cover the whole reel. Read every strip.

## 2. Write the grammar on one page

Answer these from the strips (or the description), in the project as `STYLE.md`. One or two lines each.

| | Question |
|---|---|
| Ground | What is behind everything? Flat colour, gradient, texture, footage? Does it move? |
| Palette | Which colours, and what does each *mean* (true/new, refused/old, neutral)? |
| Type | Which kinds of face, at what share of the frame? How does a word arrive: all at once, per word, per letter? From blur, from scale, from a mask? How does it leave? |
| Spoken words | Caption, or is the narration the type itself? How is the current word marked? |
| Objects | Windows, cards, diagrams, photographs, footage? Flat or tilted? Real-looking or schematic? |
| Connective tissue | What carries one scene into the next: a travelling object, a carried-over element, a camera move? |
| Scene changes | List every kind you see, with how long each takes |
| Tempo | How often does something new happen? How long is a hold? How fast is the voice? |
| Light and texture | Glow, bloom, grain, blur, shadow: which, how much |
| Sound | Kind of music, how busy the effects are |
| Absent on purpose | What does it never do? (No cuts; no bold; nothing below the fold; never two colours at once) |

The last row matters as much as the others. A style is mostly what it refuses.

## 3. Choose where to start

- **`--style blank`** for a look of its own. It has the machinery (timeline, scenes, caption, corner labels,
  a travelling point, line drawing, typing, footage plates) and no look. This is the usual choice.
- **`--style loud` or `--style soft`** only when the look is a relative of one: the same kind of ground,
  type and movement with different values.
- The two finished engines share the blank one's core, so pieces move between them. Take what the grammar
  calls for from either source file. A dark but calm look (which "dark → loud, calm → soft" can't place)
  starts from blank, with soft's pace and whatever ground it needs.

Then work through the engine file (`src/film.src.html`) in the project. Its four marked blocks:

1. **Ground**: the CSS for `#bg` and anything the ground does over time.
2. **Type**: the `.t` classes and how the spoken word is shown (a caption, or the narration as type).
3. **Moves**: `arrive` and `leave`. Changing how a thing arrives changes the whole feel; do this first. Set
   durations and eases to the grammar's tempo, and add the scene changes it lists as helpers of their own.
4. **Surfaces**: boxes, cards, windows, line weight, the travelling point.

Leave the rest alone: the timeline and per-frame clock, `scene()`, the plate helpers, `src/build.py`.

Three things that are easy to miss:

- **Fonts.** The `document.fonts.load(...)` list at the bottom of the engine must name every family and
  weight you use. Families HyperFrames bundles resolve by name (Inter, Montserrat, Anton, JetBrains Mono,
  Instrument Serif among them); any other needs an `@font-face` to a file in `assets/fonts/`.
- **Pace.** `project.json` → `pace` and `tail` came from the preset you scaffolded with. Set them to the
  grammar's tempo (`reference/audio.md`).
- **The name.** Set `"style"` in `project.json` to your style's name; it still says where you started.

## 4. Build three moments before anything else

Pick the three most characteristic moments (an arrival, a hold with its ambient motion, a scene change) and
build only those against draft timings. Render ten seconds and cut strips:

```bash
npx --yes hyperframes@0.10.41 render -q draft --end 10 -o renders/moments.mp4
python3 tools/strips.py renders/moments.mp4 mo 0 10 7.5 8 300
```

With a reference, cut its strips at the same rate and put the two side by side; fix until a row of yours
could sit among theirs. Without one, check each row against your `STYLE.md`, line by line.

Do this before writing the remaining scenes, even when the stills look right. Stills hide the stretches
where nothing happens, and those are cheap to fix now and dear to fix after the scenes around them are written.

## 5. Show it early

Send the user a contact sheet of stills (`tools/snap.py`) or the ten-second draft and ask if this is the
look. One early correction is cheaper than a finished film in the wrong register.

## 6. Check it the way the style needs

`tools/deadair.py` was made for bright shapes on black. For thin lines, light grounds, grain or footage its
numbers mislead (its header says how to adjust it); the strips are the check.

## 7. Write it down

When the film is accepted, add the style to the skill so the next one starts from it:
`styles/<name>/` with `film.src.html`, `scenes/00_setup.js`, a short `01_example.js`, `preset.json`,
`style.md` (your grammar page plus what you learned) and `engine.md` (the helpers and their arguments).
`new_project.py` picks it up by name.
