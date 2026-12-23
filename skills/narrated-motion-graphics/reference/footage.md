# Pictures and footage

Type, diagrams and UI are drawn in code. Photographs and moving footage are not: use what the user
supplies, free stock they have the rights to, or any image or video generator, and place them with `src/plates.json` (soft engine; the loud engine can take the
same plate block if a film needs it).

## Order of work

1. **Decide what the film needs** from the storyboard: usually three or four subjects in one palette, each
   used more than once (full-bleed, as a card, blurred behind a card). Fewer, reused, looks more designed
   than many.
2. **Stills first.** Generate one still per subject at the film's aspect ratio. Look at them together on
   one sheet before going further: same light, same palette, room for type, nothing odd.
3. **Animate the stills that work**, each from its own still as the first frame, silent. Ask for one small,
   slow motion and a steady camera, and say what must not change ("the plane keeps its exact shape",
   "nothing new appears"). Ten seconds for anything that will be on screen longer than five.
4. **Look at each clip** as six frames across its length before using it: does the subject hold its shape,
   and where does it sit in the frame over time. Lay text on the other side.
5. **Smooth before slowing.** Generated clips are usually 24 fps. Played slower than real time they
   stutter, so interpolate first and slow that:
   `ffmpeg -i raw.mp4 -vf "scale=1920:1080:flags=lanczos,minterpolate=fps=48:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,format=yuv420p" -an -c:v libx264 -crf 16 -g 12 assets/plates/name.mp4`
6. **Make the derived files**: a poster (`ffmpeg -i clip.mp4 -frames:v 1 name_p.jpg`) for anything that
   starts as a still; a blurred copy (`-vf gblur=sigma=26`) for a backdrop behind a card. Do the blur in
   ffmpeg, not CSS.
7. **Declare each use** in `src/plates.json` and place it in the scene (`styles/soft/engine.md`).

Build the scenes on placeholders first. `python3 tools/placeholders.py` makes a soft moving gradient (and its poster)
for every clip in `src/plates.json` that isn't there yet. Or make a ten-second video from each still
(`ffmpeg -loop 1 -t 10 -i still.png -vf scale=1920:1080,format=yuv420p -r 30 clip.mp4`) under the final
file name, replaced when the real clip lands.

## Prompts that work

One paragraph each, concrete, photographic, ending with what to leave out:

> A wide, calm dawn sky photographed on medium-format film. Soft cumulus clouds lit warm peach and cream
> from below, drifting across a pale powder-blue sky that fades to warm apricot at the horizon. A thin line
> of low golden hills at the very bottom of the frame. Airy and minimal, lots of open sky, gentle diffused
> light, fine film grain, pastel palette of cream, peach and powder blue. No text, no people, no birds.

Keep one sentence of palette and light identical across all the stills of a film. For the motion:

> The clouds drift very slowly from left to right across the sky. An extremely slow, steady push-in. Soft,
> calm, natural motion; the light stays constant. Nothing new appears. Level horizon, no camera shake.

## Cost

Generation costs money or credits. Before the first paid call: get a price for each kind of job (most
tools have a free cost check), tell the user the plan and the total, set a cap, and stop if it would be
passed. Buy the cheap thing first (stills), look, then the dear thing (clips). Clips cost several
times what stills do, and long or high-resolution clips more again.

## Honesty and rights

- Say in the film only what happened (don't call generated footage filmed).
- No real people, brands or logos in generated pictures unless the user owns them. Leave a laptop screen
  blank and put real UI on it in code if needed.
- Log every generated or supplied asset in `LICENSES.txt` with the tool, model and job id or file name.

## Size

Footage and grain make the master large (about 100 MB a minute at high quality). Keep the master and make
a bitrate-limited copy for phones and messaging (SKILL.md, step 10).
