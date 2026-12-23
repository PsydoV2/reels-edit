# Audio for the motion ad: voice, music, effects, timings

For the teaser use voice.md and music-and-sound.md. The voice can be a recording or text-to-speech you have the rights to use; music light and bright.

## Voice
- One file per script line: `assets/vo/l1.wav` … `l7.wav`. Easy to time, easy to redo one line.
- Trim leading/trailing silence so the file starts on the first sound:
  `ffmpeg -i raw1.wav -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse" l1.wav`
- Duration of each line (goes into the build script):
  `ffprobe -v error -show_entries format=duration -of csv=p=0 l1.wav`

## When each word lands
Short lines have short gaps between words, so silence detection gives word starts:
```
ffmpeg -i l2.wav -af silencedetect=noise=-38dB:d=0.06 -f null - 2>&1 | grep silence_end
```
Each `silence_end` is where the next word begins (seconds into the file). Add the line's start time in the video to get the absolute time. For long lines, or if gaps are too short, use `$PY ~/.claude/skills/reels-shared/tools/transcribe.py l2.wav -o l2.json` instead. Write the results as constants: `HIT_LINK = 1.35`.

## Music
- Pick the track first and note its BPM. 120 BPM = a beat every 0.5 s. Find the first beat offset (zoom into the waveform or detect the first transient) so beats are `offset + n * 60/BPM`.
- Put text slams and UI events on beats; put voice lines just after a beat.
- Duck the music under the voice (HyperFrames `data-fx-carve` on the music clip, or about -10 dB under speech). Fade out the last 0.3 s.

## Sound effects (about a dozen)
whoosh (camera whips), short whoosh (text in), click (button), soft pop (cards, chips), tick (checkboxes), typing (inputs, terminal), slam/hit (logo), riser into the end. Place each on the exact UI event time from the build script. Keep them quiet: -18 to -10 dB under the voice. Credit any CC-BY effects in the description.

## Loudness
After render, check integrated loudness:
```
ffmpeg -i out.mp4 -af ebur128=framelog=quiet -f null - 2>&1 | grep " I:"
```
Aim for about -14 LUFS, true peak below -1 dBTP. If it's off, adjust the master gain (or `loudnorm=I=-14:TP=-1:LRA=11` on the audio, keeping the video stream copied).
