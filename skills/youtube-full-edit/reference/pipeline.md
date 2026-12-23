# Pipeline: commands and gotchas

Built on macOS frameworks (AVFoundation, Core Image, Vision, Speech) and HyperFrames (headless Chrome + GSAP). No editing app needed.

```bash
S=~/.claude/skills/youtube-full-edit/scripts     # this skill
K=~/.claude/skills/long-video-to-reels/scripts   # the flow style's cutter and renderer
T=~/reels/_tools                                 # compiled by: bash $S/setup.sh
PY=~/.cache/reels-edit/venv/bin/python
HF="npx --yes hyperframes@0.10.41"               # in zsh, run it as: ${=HF} check ...
SRC=/path/to/recording.mov
P=~/reels/my-video; W=$P/work; mkdir -p "$W" "$P/gfx" "$P/final"
```

## 1. Ingest and transcribe

```bash
$T/audio "$SRC" "$W/audio.wav" "$W/env.txt"      # 48 kHz mono WAV + loudness every 10 ms (dBFS)
$T/stt2 "$W/audio.wav" "$W/words.jsonl"          # word timestamps, on device: about 20 s for 35 minutes
```

- **First run** downloads the on-device speech model (about a minute). `REELS_LANG=en-GB` and so on picks the language.
- **Mic:** a clip-on mic often records on one channel only. The tools pick the louder channel, or average the two when both carry
  sound; `REELS_MIC=left|right|mix` forces it. The renderer always writes the voice to both sides.
- **Timestamps:** the transcriber folds pauses into the next word's time and runs early or late at sentence ends. Word times only tell you
  *which* words; the loudness envelope tells you *where* to cut.
- **Frame rate:** `render.swift` and `render_reel` work at 29.97 fps. Convert other footage first, or use the tutorial path below for 30 fps
  screen recordings.

## 2. Flow: cut, base, build, render

```bash
RD=$W/section; mkdir -p "$RD"                               # one folder per section, or one for the whole video
# write $RD/keep.json: {"keep": [[first word, last word], ...], "pace": {"pad_tail": 0.26, "pad_lead": 0.12, "min_sil": 0.6}}
python3 $K/reel_cut.py "$W" "$RD"                           # edl.json, words.json, cuts.json; "validation problems" must be 0
mkdir -p "$RD/gfx"
$T/render_reel "$SRC" "$RD/edl.json" "$RD/gfx/base.mp4" "$RD"   # the cut footage with the mixed voice
python3 $S/grade.py "$RD/gfx/base.mp4"                      # optional; keeps base_ungraded.mp4
cp $S/flow_template.py "$RD/flow.py"                        # rewrite its states and scenes to your words
python3 "$RD/flow.py" --snap 8,16,22                        # stills and a contact sheet
python3 "$RD/flow.py" --render                              # the picture, no sound
$T/render_reel "$SRC" "$RD/edl.json" /dev/null "$RD" audio  # voice + the SFX in plan.json -> edit_audio.wav
ffmpeg -i "$RD/gfx/video.mp4" -i "$RD/edit_audio.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart out.mp4
python3 $S/flow_srt.py "$P/final/my-video.srt" "$RD/words.json" --fix fix.json
```

Long videos render in chunks, from `scripts/flow_full_template.py` copied to `$RD/full.py`:

```bash
python3 "$RD/full.py"                     # plan: chunk bounds, warnings, the speaker's share of the frame; builds every chunk
python3 "$RD/full.py" --slice             # one footage file per chunk, stream-copied from the graded base
$T/render_reel "$SRC" "$RD/edl.json" /dev/null "$RD" audio
python3 "$RD/full.py" --render all        # about 5 minutes per minute of 4K video; run it in the background
python3 "$RD/full.py" --join "$P/final/my-video.mp4"
```

- **After a re-cut**, check that `base.mp4` is as long as the cut list says before you render graphics on it. A stale base puts the old picture under
  the new voice.
- **True peak after AAC:** a mix that peaks at -1.5 dBFS can read above 0 dBTP once it is encoded. Mux the final through
  `-af "aresample=192000,alimiter=limit=0.75:attack=2:release=60:level=disabled,aresample=48000"` and measure with `ebur128=peak=true`.
- **One extra frame:** HyperFrames renders one frame past a chunk's end when the count rounds up. `--join` cuts each chunk at its own
  frame count, because half a frame would shift every later chunk.
- **Check the voice before designing:** put `edit_audio.wav` on a black 1920x1080 clip and run `QA_SIZE=1920x1080 python3 $K/qa.py clip.mp4 "$RD"`.
  Numbers and near-homophones ("2nd" for "second") are often false alarms.

## 3. Glass figures: cut, base, build, render

**Cut.** Number the words, choose the last clean take of each line, and write `$W/keep.json`:

```json
{"keep": [[0, 41], [55, 118], [131, 164, null, 61.20]]}
```

A third or fourth value pins a range's start or end in source seconds, where the timestamps are off.

```bash
python3 $S/edl.py "$W"                    # edl.json; "validation problems" must be 0
$T/cutdiff "$SRC" "$W/edl.json"           # head jump at each cut: 5.5 or more gets a punch-in or a hidden move
python3 $S/words_at.py "$W" 0 60          # every kept word with its edited time, and the cuts in that range
```

- Speech comes from the envelope: active at -44 dB, decayed at -51 dB, gaps under 0.30 s merged. In a noisy room those levels rise with the
  room tone by themselves. The first line of output shows what was used.
- 0.30 s stays after the voice has decayed and 0.15 s before speech starts. Only pauses over 0.8 s get shortened (`min_sil`).
- Cuts inside a phrase happen only at near-silent dips, searched from the middle of the word.
- If the end of a sentence drops out of a re-transcription, it really is clipped. Pin the end later.

**Build.** Anchor every figure and camera move to `words_at.py` times.

```bash
cp $S/figures_template.py "$W/figures.py"      # set D and the beat times (dict C), then rewrite the figure blocks
python3 "$W/figures.py" "$W" "$P/gfx"          # writes $W/demo/plan.json and $P/gfx/demo/index.html
$T/render "$SRC" "$W/edl.json" "$P/gfx/demo/base.mp4" "$W/demo" 4k:<start>:<dur>    # cut, zooms and voice; drop the last argument for all of it
python3 "$W/figures.py" "$W" "$P/gfx"          # again, now over the real footage
```

`plan.json` holds `{"zooms": [{t, s, dur, x}], "sfx": [{t, kind, gain}]}`. Zooms scale about the face anchor (51% across, 40% down); `x`
slides sideways, clamped so the frame edge never shows. The audio pass (`$T/render "$SRC" "$W/edl.json" /dev/null "$W/demo" audio`) rebuilds
only the sound.

**Voice chain:** high-pass 80 Hz, gain to -20 LUFS, compressor (-26 threshold, 3:1), makeup to -14 LUFS, lookahead limiter at -1.5 dBFS.

**Check and render.**

```bash
cd "$P/gfx/demo"
npx --yes hyperframes@0.10.41 check --json
npx --yes hyperframes@0.10.41 snapshot . --at 3.9,7.4,12.1 -o /tmp/snaps --no-end --describe false
$T/grid sheet.jpg 3 640 /tmp/snaps/frame-*.png             # contact sheet
HF_CAPTURE_PARALLEL_STREAM=true npx --yes hyperframes@0.10.41 render . --format mp4 --quality delivery --resolution 4k --fps 30000/1001 -w 3 -o video.mp4
ffmpeg -i video.mp4 -i base.mp4 -map 0:v -map 1:a -c:v copy -af "afade=t=in:d=0.15,afade=t=out:st=<D-.55>:d=0.55" -c:a aac -b:a 320k -shortest -movflags +faststart out.mp4
python3 $S/captions.py "$W" "$P/final/my-video.srt"        # spellings and chapters come from $W/captions.json
```

## 4. Before you hand it over

```bash
ffmpeg -i out.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | tail -14       # about -14 LUFS, peak about -1 dB
for c in 0 1; do ffmpeg -i out.mp4 -af "pan=mono|c0=c$c,volumedetect" -vn -f null - 2>&1 | grep mean_volume; done   # within 1 dB
```

Watch it once with sound. Check every cut, every graphic against its word, and the first and last frame.

## Screen-recorded tutorials

A light edit for a screen recording with your camera in a corner: false starts out, dead air out, long waits turned into 1 to 5 s
fast-forwards, small badges, and a real page taking over the app window now and then. The recording must be 1920x1080 at 30 fps.

Transcribe as in step 1, then write `$W/tutorial.json`. `scripts/obs/config.py` documents every key; only `source` is required:

```json
{"source": "/path/to/recording.mov", "app": [48, 105, 1392, 870], "overlay_pos": [1440, 745],
 "remove": [[479, 498]], "private": [[300, 341]], "fix": {"\\bget hub\\b": "GitHub"}}
```

`app` is the app window's box in your layout and `overlay_pos` an empty 480x320 slot for badges (the defaults suit a big window on the left with a
square camera on the right).

| Step | Command | What it does |
|---|---|---|
| Cut | `python3 $S/obs/tut_cut.py $W` | Keeps everything but the `remove` word ranges. Waits where the screen is busy become fast-forwards; `private` ranges are never shown. |
| Base | `python3 $S/obs/build.py $W` | One encode per segment (speed and blur baked in), joined without re-encoding; voice, room tone under fast-forwards, voice chain. |
| Check | `python3 $S/obs/qa_words.py $W out.srt` | Transcribes the edit and compares it with the words that should be there; writes the .srt. |
| Badges | `python3 $S/obs/gfx.py $W` then render `$W/gfx/overlays` with `--format mov` to `$W/gfx/overlays.mov` | One transparent composition with every fast-forward badge, counter chip and GIF card. |
| Takeovers | copy `$S/obs/scenes_example.py` to `$W/scenes.py`, rewrite it, `python3 $S/obs/takeover.py $W`, render each `$W/gfx/tk_<name>` to `$W/gfx/tk_<name>.mp4` | A captured page arrives in 3D over the frosted app window; the camera stays. |
| Finish | `python3 $S/obs/final.py $W out.mp4` | Sound effects, master to -14 LUFS, then one pass that lays everything over the base. |

- **Removed words leak back in** when they run straight on from a kept word. `tut_cut.py` cuts in the quietest 30 ms between the two when they
  are under 0.6 s apart. Word starts run up to about 0.4 s early, so trust the envelope.
- **Always run `qa_words.py`** after the base. Words heard but not expected are leaks; words expected but missing next to a cut are
  clips. Most other differences are the recogniser disagreeing with itself.

## Noisy audio

**First choice: DeepFilterNet3 at medium strength.** `--atten-lim 18` removes up to 18 dB of noise and leaves a little room, so the voice stays natural;
24 is the next step up. It is optional and lives in its own environment:

```bash
uv venv --python 3.11 ~/.cache/deepfilternet-venv
uv pip install --python ~/.cache/deepfilternet-venv/bin/python "torch==2.2.2" "torchaudio==2.2.2" "numpy<2" deepfilternet
~/.cache/deepfilternet-venv/bin/deepFilter take1.wav take2.wav -o out --atten-lim 18
```

It runs about 35x faster than real time with no latency. Cut on the raw envelope as usual, and convert its output to 16-bit mono.

**Heavier: Apple's voice isolation** (`$T/isolate in.wav out.wav 100`), for a car or steady loud noise. It strips everything and can sound robotic. It
adds 2704 samples (56 ms) of delay at 48 kHz; `$PY $S/clean_mix.py audio.wav out.wav audio_clean.wav` measures and removes that, then blends the original back
at -24 dB so pauses keep a faint room. Its raw output is float: convert to 16-bit before `stt2`, which hears nothing otherwise.

## Gotchas

- **Glass needs the footage inside the composition.** An overlay rendered separately cannot blur what is behind it.
- **The lens map is built once at load.** Elements need their final size at that point (opacity 0 still has layout). `backdrop-filter: url(#svg)`
  works in Chrome only, which HyperFrames uses.
- **`background-clip:text` goes invisible after a word-by-word span split** unless each span gets the class too.
- **A JavaScript error leaves the whole timeline at its starting state.** Snapshot every beat.
- **SVG transforms:** use `svgOrigin` for `<g>` rotation and scale. Typing uses `tl.set` steps, not onUpdate. Per-frame logic goes through `driver()`.
- **No graphic may run past the edit's end.** The macOS exporter refuses with -11841 or -17390 when the composition is longer than its instructions.
- **Apple decodes FFmpeg ProRes 4444 alpha as opaque.** Lay transparent renders over the video with ffmpeg, as `obs/final.py` does.
- **WAV writes in Swift:** call `file.close()` before reading the file back, or the header stays unfinished.
- **Disk:** a 19-minute 4K HEVC master is about 3 GB, and HyperFrames keeps a render cache in `$TMPDIR` that can grow past 100 GB. Clear both
  after delivery.
- **External drives formatted as exFAT** cannot hold `node_modules` or symlinks. Keep the tools on the Mac and only the media there.
