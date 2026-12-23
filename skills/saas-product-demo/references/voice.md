# Voice: one natural read, placed on the film

## The narrator
Use a narration file you recorded, or any text-to-speech you have the rights to use. Ask before spending the user's money on a voice.
- Direction: warm, confident, conversational, unhurried. If the tool takes bracketed notes or a stability setting, use them for that; a middling stability sounds more human than a high one.
- **One read of the whole script.** Separate pieces sound like separate sessions. Put each line in its own sentence, so the read leaves natural pauses to cut at.
- Play it at its own speed. **Never time-stretch** (no atempo). If a line won't fit its slot, move the picture, add a bar or shorten the line.
- Save it as `work/vo-main.mp3`. Audio takes are gitignored in the project.

## A second voice (the person who stalls in the hook)
A different voice with more hesitation. Write the stall into the text: "So the main thing I learned baking was... um... the...". Save it to `work/creator.mp3`. In `vo.json` `fx`, give it a little mic colour (highpass 95, lowpass 9000, light compression) so it reads as a recording, not narration. The film works without it: leave out line C1 and the hook types at even steps.

## Transcribe
```bash
$PY ~/.claude/skills/reels-shared/tools/transcribe.py work/vo-main.mp3 -o work/transcript-main.json
$PY ~/.claude/skills/reels-shared/tools/transcribe.py work/creator.mp3 -o work/transcript-creator.json
```
Check every word: recognisers sometimes drop one. Scenes that match words by text (the hook) interpolate a missing time, so the transcript must still be close.

## Find the pauses
```bash
ffmpeg -i work/vo-main.mp3 -af silencedetect=noise=-38dB:d=0.18 -f null - 2>&1 | grep -E "silence_(start|end)"
```
Each chunk runs from a `silence_end` to the next `silence_start`, so you cut only inside a breath gap.

## Place it: `tools/vo.json` then `$PY tools/vo_place.py`
```json
"chunks": { "C1": ["creator", 0.05, 4.1], "H": ["main", 0.0, 1.9], "S1": ["main", 2.4, 3.3], "S2": ["main", 3.6, 5.6] },
"place":  { "C1": 0.1, "H": 5.15, "S1": 9.64, "S2": 10.52 },
"split":  { "F12": ["F1", "F2", "and"] },
"fx":     { "C1": "highpass=f=95,lowpass=f=9000,acompressor=threshold=-22dB:ratio=3:attack=6:release=90," }
```
- `chunks`: LINE → [take, from_s, to_s] in take seconds.
- `place`: LINE → film seconds.
- `split`: one breath feeding two on-screen claims, split at a word. "It saves every note you make, and finds the one you need" can stay one clip.
- The script writes `assets/audio/vo.wav` (film length, levelled to -16 LUFS) and `assets/vo.js` (`window.VO.lines[LINE] = {start, end, words: [[text, t0, t1]…]}`). It refuses lines that overlap.
- Scenes read `vo.js` through `VF.say(tl, el, "S1", START)`. Move a line in `place`, re-run, and its claim follows. Then re-run `$PY tools/ducks.py` so the music ducks follow too.

## Placement habits
- The reveal line ("Meet X") starts on the downbeat where the name lands (9.64 s in the template, beat 6 of the reveal).
- Feature claims start 0.3-0.6 s after their camera move settles. Use `minAt` in `VF.say` so a claim never rises before its move.
- Leave each line's last word on screen at least 0.4 s before the claim leaves.
