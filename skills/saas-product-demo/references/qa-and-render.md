# QA and render

## Before every render
1. `npx --yes hyperframes@0.10.41 check`: 0 errors. The only warnings that are OK are `audio_clip_silent` on placeholders.
2. Snapshots: `npx --yes hyperframes@0.10.41 snapshot --at <comma-separated times> -o work/snap`. Then open `contact-sheet.jpg` and any frame that looks off at full size. Teaser moments to cover:
   - the hook: first word, the stall, dead air at about 0:03, the push into the caret
   - the reveal: hero landed, mid-step, mid-run (streaks), the world mid-sweep, the name landed, the line complete
   - every feature beat: each camera state settled, each claim half-risen and complete, mid-whip
   - payoff, end card complete, the last frame
3. In every image, check:
   - no text over text or over the UI it explains; claims sit in the free side of the frame
   - nothing cut off at the frame edge, including the UI during camera moves
   - card text in the product's ink (no black on glass)
   - no fallback fonts, no empty frames, no stale claim left on screen
   - no real customer data, emails or keys
   - the CTA is readable for at least 2.5 s
4. Fix, then snapshot the changed moments again.

## Draft, then delivery
```bash
npx --yes hyperframes@0.10.41 render -q draft -f 30 -o renders/<name>-draft.mp4
```
Watch the draft with sound. Claims should land on words, the lift on the reveal, and ducks should never swallow a word.
```bash
npx --yes hyperframes@0.10.41 render -q delivery -f 30 -o renders/<name>-16x9-vN.mp4
```
The delivery render with blur takes many minutes for a 45-50 s film, so run it in the background.

## After the render
- **Frozen frames:** `ffmpeg -i renders/x.mp4 -vf freezedetect=n=0.003:d=0.6 -map 0:v -f null - 2>&1 | grep freeze_`. A claim held while it reads (about 1-1.5 s) and the end card are fine. Anything longer mid-scene means a timeline stopped or a beat is too long. Placeholder scaffolds show a few of these until real VO drives the claims.
- **Loudness per window:** `ffmpeg -ss 0 -t 7 -i renders/x.mp4 -af ebur128=framelog=quiet -f null - 2>&1 | grep " I:"`. Measure the hook (quiet: voice only), the reveal (music up) and one feature beat (voice on top).
- **Normalise into `final/`:**
```bash
ffmpeg -i renders/x.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 256k final/<name>-16x9-vN.mp4
```
- Pull 3-4 frames from the delivered file at snapshot times and compare. The render should match the snapshots.

## Delivery
- Name files `<product>-teaser-16x9-vN.mp4` (add `-30fps` if the frame rate changed), and never overwrite an earlier version.
- Log the round in the project's `SPEC.md`: what was asked, what changed, the delivered path.
- Audio takes and the music source are gitignored. Keep your own copy of them.
- Report what changed and the full path of the file.

## Motion ad (3D wall, both sizes)
Run the same check and snapshots for each size, 20-30 moments each. In 9:16, keep text inside x 100-980, y 270-1590, and left of x 890 below y 1150 (`~/.claude/skills/reels-shared/docs/safe-area.md`), and check with `$PY ~/.claude/skills/reels-shared/tools/phoneview.py renders/name-9x16.mp4 --n 8 -o work/phone.jpg`. Build and render each size:
```bash
$PY tools/build.py && npx --yes hyperframes@0.10.41 render -q delivery -o renders/name-16x9.mp4
```
```bash
$PY tools/build.py --vertical && npx --yes hyperframes@0.10.41 render -q delivery -o renders/name-9x16.mp4
```
