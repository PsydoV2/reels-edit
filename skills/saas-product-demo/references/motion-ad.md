# Motion ad format: 15-30 s, 3D wall, 16:9 + 9:16

The short, fast format: full app screens hung on a 3D wall, one camera flying between them, kinetic text on the voice and the beat. Use it when the person asks for a quick ad or needs a vertical cut. For anything longer or story-led, use the teaser (SKILL.md).

## Steps
1. **Brand.** Same as the teaser: read the repo, copy tokens, fonts (`assets/fonts/`), logo, icons. Pick 3-4 real screens: input, working, result, integrations or settings.
2. **Plan, then stop for approval.** `PLAN.md` from the "Motion ad" section of `plan-template.md`: a one-sentence story, 5-8 short voice lines (20-25 s total), and a beat table of camera, UI and text per second.
3. **Audio.** See `audio.md`: one file per line (see `voice.md`), a track around 120-128 BPM whose beats become the grid, about a dozen SFX, and word times measured with ffmpeg or a transcriber.
4. **Rebuild the UI in HTML.** Every part is its own element. Real copy, sample data.
5. **Camera.** Use a 2x2 wall in CSS 3D, with one camera built from nested dolly / position / rotation divs. It dives in, glides along a field, tilts down a list, whips to the next screen and pulls back at the end. It never fully stops. See `camera-and-text.md`. Ease and spring the moves with motion-toolkit (`AE.track`, `AE.C.*`).
6. **Text layer.** A separate composition on top, with letter slams, word mask-rises, underline sweeps, scramble-ins and counters. Every effect starts on the spoken word and lands on a beat. In 16:9, text sits in a column beside the UI. In 9:16, it sits in a top band (y 270-700) with the UI framed low.
7. **Check stills.** Run `npx --yes hyperframes@0.10.41 check` and take 20-30 snapshots per size. The wall carries `data-layout-ignore` (3D confuses the layout checker), so the snapshots are the real test.
8. **Render both sizes.** Run `$PY tools/build.py` and `$PY tools/build.py --vertical`. The vertical cut gets its own camera keys. Loudness should be -14 LUFS.
9. **Review rounds.** Usually two.

## One generator script
Start from `templates/build.py`, a working 12.5 s skeleton: a 4-screen wall, camera keys for both sizes, slam / rise / underline text and audio slots. It passes `npx --yes hyperframes@0.10.41 check`. Every timing is a constant or a list row (`("tab3", 13.08)`). Never hand-edit the generated HTML.

## Starter prompt (for someone else's product)
```
Make a 20–25 second SaaS-style motion ad for [product] ([url]), in 16:9 and 9:16.
Use HyperFrames. Don't use screenshots of the real site: rebuild its UI in HTML
with the real colors, fonts, icons and logo from [repo path or site], and animate it.
Story: [one sentence]. Voiceover, a light music track around 120 BPM, sound on every UI action.
Plan first (script + second-by-second beat table) for my approval; check stills before rendering;
the vertical version gets its own framing, not a crop.
```
