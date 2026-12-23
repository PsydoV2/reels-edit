# Lessons and traps

## What makes this format work

- **Recreate, don't just show.** A row of screenshots reads as a slideshow. Rebuild the window and the new screens in code so
  each setup step *happens* on its word: the cursor clicks, the search types, options light up as each is named, fields fill, a
  file chip slides in, rows arrive, the badge pops.
- **One canvas, a moving camera.** The camera glides inside an area and flies (pull back, travel, land) between areas, and keeps
  returning to the app window. There are no cuts between unrelated cards.
- **Diagrams and numbers explain.** A step rail for progress, a node diagram for how it works, counters, a line and a donut for
  results, a dots grid for reach, a ranking that bounces back for the limit, a checklist for what you do get.
- **Real material is a receipt inside that world** (two headline cards under the date, the help-center line beside the ranking),
  not the whole film.
- **Keep it plain.** White ground, the product's own look, no neon, no heavy caps, no generated photos unless the user asks, no
  eyebrows, tracked caps or glows.
- **3 to 7 real strings per screen,** quiet filler bars elsewhere, one focal object, windows that run off an edge.

## Script

- The hook is the news plus what it means for the viewer. Over real headlines it reads as news, not an ad.
- Be honest about the edge. Usually it is being early and accurate, not a promised result. Say the limit out loud with the
  company's own words on screen.
- Mark which facts come from the company and which from press.
- Write numbers as words for the voice and fix the display with `SHOW`.

## Technical traps

1. **A JS syntax error renders an all-black video with exit code 0.** Run `scripts/check.sh` before every render. After one, a
   bitrate far under about 1.5 Mb/s at 1080 × 1920 means look at a frame.
2. **Shadowing an engine global also renders black, and `node --check` passes.** A `const ACC` in a scene shadows the engine's
   own. `check.sh` loads the film in headless Chrome and prints page errors for this reason. The names are in `engine.md`.
3. **The engine already defines `pop`, `svg`, `stroke`, `mk`, `logo`, `win`.** Redeclaring a const is a syntax error.
   Redeclaring a *function* silently replaces the engine's.
4. **HyperFrames' timeline has no `.vars`.** `tl.vars.defaults = …` passes the headless check and then breaks the render. The
   default ease is set with `gsap.defaults()`. If the check passes but the render fails, search the render output for `PAGEERROR`.
5. **`onUpdate` never fires on the renderer's silent seeks.** Drive per-frame work from `ticks.push` or a property setter.
6. **`filter: blur()` on a card holding a large scaled image flashes black for a frame** in headless Chrome. Move cards with
   opacity, x, y and scale only.
7. **Cards must start hidden.** A `fromTo` with `immediateRender: false` leaves the element visible before its start time. Use the
   helpers (`appear`, `cutOn`, `popIn`), which hide it first.
8. **Typed text wraps mid-word** when each character is its own inline span. `typeWrap` keeps each word in a `nowrap` span.
9. **An unknown sound prefix raises a KeyError and the old `sfx.wav` stays in the film.** Add new names to `LEVEL`.
10. **Crop regions must stay inside the image,** or a band of background shows at the card edge.
11. **Engine CSS overrides SVG stroke attributes** (`svg.dr *` sets white, 4 px). Set strokes with inline `style`.
12. **Donut segments draw as dots** with round line caps. Use `stroke-linecap:butt`.
13. **Camera moves must not overlap.** The build throws and names both times. A faster voice take can cause it: shorten the first
    move or start it a word earlier.
14. **Neighbouring areas peek in.** Plan the canvas first, hide an area whose beat is over with `cutOff`, and hide the window
    during a flight that passes over it.
15. **Faded tops.** Anything whose top sits under the white narration wash looks faded. Frame it so its top is at screen y 640 or
    lower, or let only quiet chrome go under it.
16. **Launch footage is usually longer than the sentence.** Speed it up (`rate` 1.2 to 2.5) instead of cutting the action off.

## Honest labels

Competitor names in a "you vs them" are invented, never a real business. Caption a wall of made-up listings "Example listings",
and demo figures "Example numbers" or "Numbers from the company's demo". Say in the report what is illustrative.

## Defaults that work

- About 14 scenes for 57 s (165 words), one block per sentence.
- 40 to 60 quiet sounds in a minute. Voice around −15 LUFS, the finished mix around −14.
- Something carries every hold: the handheld camera, typing or a counter.
