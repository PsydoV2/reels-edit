# Gotchas (each one can cost a render)

## Design and copy
- **Short generic class names collide with the product's CSS.** A generated `.wm` wrapper can pick up the product's own wordmark class, and every claim renders tiny. Prefix your own classes (`vf-mask`, `rv-`, `ft-`).
- **A scene that never sets its ink falls back to black.** That is why the reveal has `#rv-col { color: var(--ink) }`. Set `color` at every scene root.
- **Claims must come from the product's site.** If the site says beta, the end card says beta. Check before every render.

## Layout checker
- It reads an element's own opacity, so a claim faded to 0 but still in the layout counts as overlapping. Hide finished blocks with `autoAlpha`/`visibility`. `VF.wordsOut` does this.
- Big decorative movers (the reel mask, the 13x world, the title over it) need `data-layout-allow-overlap` / `data-layout-allow-overflow`. Background blobs need `data-layout-ignore`.
- Placeholder audio gives `audio_clip_silent` warnings until real takes exist. That's expected.

## Timing and seeking
- Scenes are hidden at build time, so `offsetHeight`/`getBoundingClientRect` read 0. Hard-code sizes.
- GSAP `onUpdate` doesn't fire on silent seeks. Use `AE.drive` (setter-based).
- HyperFrames' StaticGuard rejects template-literal `querySelector` calls. Build selectors with `+` or use `getElementById`.
- Moving a scene? Move it by whole bars (1.875 s at 128 BPM) and shift every later scene, voice line and SFX by the same amount. Then re-run `vo_place.py` and `ducks.py`.

## Motion blur and smear
- **Smear must be in screen units.** An element scaled 13x needs its smear divided by the element's own scale. motion-toolkit does this.
- **A held element must not carry blur.** In motion-toolkit a track's velocity is zero outside its keyed window. If an old copy of `ae-motion.js` shows ghosting on held cards, re-vendor it from `~/.claude/skills/motion-toolkit`.
- A light SVG blur on a huge scaled gradient bands in Chrome. Switch smear off below about 18 px/frame.
- The render blur skips preserve-3d movers, and it can't follow content moving through a fixed window (a reel). Use smear there and set `data-motion-blur="off"` on that subtree.
- Ghosts or stripes as the world lands: cut the reel as soon as the world covers the frame.

## Audio
- Some ffmpeg builds ignore `adelay=1000|1000` inside a filter chain. Use the named form `adelay=delays=1000:all=1` (vo_place.py does).
- Speech recognition can drop a word. Match transcript words to the script by text and interpolate the missing one.
- `hits.py` needs numpy, so run it with `$PY`. Pass `--offset` along with `--bpm`.
- Cut the music arrangement yourself, on downbeats.
- A voice that sounds less human usually means an older engine, separate reads or a time-stretch. Use one read, at natural speed.

## Render
- Use the 30 fps delivery render with blur on: many minutes for a 45-50 s film. Run it in the background.
- Use the `-q delivery` preset. Draft renders are softer and blur less faithfully.
- Never overwrite a delivered version. Name each one `-vN` and keep the earlier files for comparison.
