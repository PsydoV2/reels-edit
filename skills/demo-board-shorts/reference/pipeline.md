# Commands and gotchas

The base steps are long-video-to-reels' (`reference/pipeline.md` there). This page has what changes for scripted takes and for the board.

```bash
K=~/.claude/skills/long-video-to-reels/scripts; F=~/.claude/skills/demo-board-shorts/scripts
SH=~/.claude/skills/reels-shared/tools; PY=~/.cache/reels-edit/venv/bin/python
RH="${REELS_HOME:-$HOME/reels}"; T="$RH/_tools"
HF() { npx --yes hyperframes@0.10.41 "$@"; }
WORK="$RH/my-clip"; RD="$WORK/reels/01-slug"; P="$RD/video"; mkdir -p "$P"
```

## 1. Ingest and read the takes

```bash
python3 "$K/ingest.py" "/path/to/clip.mov" "$WORK"
SRC=$(python3 -c "import json;print(json.load(open('$WORK/source.json'))['src'])")
```

Print the transcript with word indices, grouped at pauses over a second. In scripted takes each line is said two to four times: use the last complete, clean one. Skip lines said to the editor ("let me say that again") and speech that isn't the speaker, like a TV in the background.

## 2. Cut

```bash
# $RD/keep.json: {"pace": {"pad_tail": 0.15, "pad_lead": 0.06, "min_sil": 0.28}, "keep": [[37,59,112.38,null], [60,66,177.28,null], ...]}
python3 "$K/reel_cut.py" "$WORK" "$RD"          # must say validation problems: 0
python3 "$F/segcheck.py" "$WORK" "$RD"          # no segment may say NO WORDS
python3 "$F/slice.py" "$WORK" 111.0:3 243.8:3   # real word edges and the envelope at every flagged cut
```

| Pace | Values |
|---|---|
| scripted takes | `pad_tail 0.15, pad_lead 0.06, min_sil 0.28` |
| tighter | `0.12, 0.05, 0.22` |
| pieces of a natural talk | `0.2, 0.12, 0.5`, which keeps the breaths |

- **Adjacent ranges merge.** Two ranges whose word indices continue ([37,59] then [60,66]) become one segment, with everything between them in the source, hums included. Give the second range a start pin.
- **Folded timestamps.** A word after a long pause can carry a huge span. Never cut from that start: slice it and pin the real onset.
- **Stutters** like "or or": end one range after the first word and start the next at the following one, with pins.
- **Pins.** End = where the last word decays into the room tone + 0.06 s. Start = 0.06 s before the next word's onset, or 0.08-0.10 s before a soft S or F. Read both in `env.txt`. Cut through a breath rather than around it.
- **Hiss tails.** A word ending in a stop plus S, SH or F ("fix", "box", "chips") has a short silent gap before the hiss. A pin at the transcript's word end plays "fi". Look about 0.4 s past it and pin after the hiss.
- **Final plosives.** The "d" in "around" bursts after a short closure. Keep it.
- **No room at a join inside a sentence.** End on the full word, then borrow a moment of silence from the same take: `python3 "$F/beat.py" "$RD" SEG T0 T1` after `reel_cut.py`. It adds a segment, so every later `C[...]` in reel.py moves up by one. Hide both cuts in one move: `fl.state(C[k] - 0.12, ...)`.
- **A line borrowed from another clip:** `"sources"` in keep.json (see the engine's pipeline page). Check that the framing matches on both sides.
- **Caption spellings:** fix product names in `words.jsonl` before cutting (keep a copy), or use `r.spell("heard", "Correct")` in reel.py.

## 3. Base, voice and the audio check

```bash
"$T/render_reel" "$SRC" "$RD/edl.json" "$P/base.mp4" "$RD" > "$RD/render_base.log" 2>&1
cp "$RD/edit_audio.wav" "$RD/edit_audio_voice.wav"      # voice only, as long as no plan.json existed yet
ffmpeg -y -v error -f lavfi -i "color=black:s=1080x1920:r=30000/1001" -i "$RD/edit_audio.wav" -map 0:v -map 1:a \
  -c:v libx264 -preset ultrafast -pix_fmt yuv420p -c:a aac -ar 48000 -ac 2 -shortest "$RD/preqa.mp4"
python3 "$K/qa.py" "$RD/preqa.mp4" "$RD"
$PY "$F/joincheck.py" "$RD"                             # the breath at every cut
```

- If `plan.json` exists when `render_reel` runs, its sound effects get mixed in. Move it aside to get a voice-only track.
- A CLIPPED or LEAK flag on a word that sounds like another ("gonna" and "going to") can be wrong. Transcribe each side of the cut to prove it, then add `"word@seconds"` to `qa_ignore.json`. Check the time again after every re-cut.
- `joincheck.py` targets 0.17-0.30 s at a sentence change and at most 0.25 s inside a sentence.
- **Colour (optional).** Grade `base.mp4` itself, before the head cut-outs are made from it. Keep the original. Write the colour tags (`-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709`): without them the browser can decode the band and the cut-out differently, and half the face changes colour at the seam. Check with ffprobe.
- After any new `base.mp4`, delete `fg_*` and `fg.json` if a cut-out looks stale. They normally rebuild by themselves.

## 4. Design

```bash
PAPER_NOPOP=1 $PY "$RD/reel.py" "$RD" "$P"   # fast, no cut-out
$PY "$RD/reel.py" "$RD" "$P"                 # board: every jump cut is inside a move / speaker on screen NN%
$PY "$F/sfxmix.py" "$RD"                     # the sound effects over edit_audio_voice.wav
```

- Plan the states from `r.cuts` first, then the scenes.
- `sfxmix.py` is the quick way to remix the sound. `render_reel ... "$RD" audio` does the same from the source clip.
- **Anchors match inside longer phrases:** `at("make sure")` finds the first one. Pass `after=` when a phrase repeats.
- **No backslashes inside f-string expressions** on older Pythons. Put the time in a variable first.
- **GSAP fromTo:** a property only in the from-vars never animates. Put `opacity: 1` in both, or the element stays invisible.
- **Transforms only.** Animate x and y, not left and top.
- **Class names clash with the kit.** reelkit, paperkit and uikit style `.cap .ck .ck2 .cm .cmp .hd .hub .mono .ok .pill .s .tk .tx .big .fs .lt .bub .cl .fl .ft .ic .sp .ph .dock .pos .l .v .d .tt .ap` and more. A scene card with one of those names can vanish or collapse. Give every class in your reel a short prefix of its own.
- **Several `UIK.setAt` on one property** fight over its frame-0 value. Chain the states with `tl.set` at 0 and one `tl.set` per step.

**The board in split for the whole reel** (something above the head all the time): only `fl.state(0, "split")`, hide each cut in a band push centred on it, alternating (`r.zoom(c - 0.25, 1.06 if on else 1.0, 0.5, -0.012 if on else 0)`), and use `fl.build(check=False)`.

**Floating mode:**
- `PaperReel(..., pop=False, face_y_full=0.60)` puts the eyes low, so there is wall above the head. Only `fl.state(0, "full")`, no board scenes, `fl.build(check=False)` then `fx.build()`.
- Rebuild an app as its parts, not its window: a prompt bubble, a reply card, a row of column cards.
- Pieces stay between y 280 and 625. Captions: `r.cap_y["full"] = 751` with `.cap{transform:translateY(-100%)}`, so the text ends at y 712. If the head is higher or lower than that in your shot, move both.
- In at a cut: 0.12 s before it, inside the punch. Out: 0.18 s before the next one. Pieces that leave just before a burn go 0.4 s ahead of it, or they turn grey in its red tail.

## 5. Check

```bash
cd "$P" && HF check . --json                     # fix errors
HF snapshot . --at "$(cat "$RD/snaps.txt")" -o "$RD/snaps" --no-end --describe false
"$T/vgrid" "$RD/snaps/sheet.jpg" 6 300 "$RD"/snaps/frame-*.png
$PY "$SH/phoneview.py" "$RD"/snaps/frame-*.png -o "$RD/snaps/phone.jpg"
# one transition, every frame:
HF snapshot . --at "$(python3 -c "print(','.join(f'{9.55+k/29.97:.3f}' for k in range(24)))")" -o "$RD/tr" --no-end --describe false
```

- These `check` notes are expected in this style: text or cards hidden behind the band, a card under a stacked card, or a burn's white frame (`text_occluded`), a scene running past the board window (`container_overflow`, `escaped_container`), text overlap in the middle of a flight, and captions shown for a short word. Anything about media, ids or a script error is real: fix it.
- Look at every tile: framing, captions clear of the content, nothing white on white, phones readable, the right scene on the right word. Frames in the middle of a flight are blurred by design.
- **Head breakout:** look at a split frame, a canvas frame (nothing of the head peeking in at the bottom) and a morph. On the final, crop in round the hair: the edge should be smooth with no halo.

## 6. Render, finish, scan

```bash
cd "$P" && NODE_OPTIONS=--max-old-space-size=8192 HF render . --format mp4 --quality delivery --fps 30000/1001 -w 3 -o video.mp4 > render.log 2>&1
bash "$K/finish.sh" "$P" "$RD" "$WORK/final/<title>.mp4"
$PY "$F/jumpscan.py" "$WORK/final/<title>.mp4"        # one-frame spikes and frozen frames
python3 "$F/leakscan.py" "$WORK/final/<title>.mp4" --pattern "your-app-domain"   # only when real screens are shown
```

- Use `-w 3`. More workers plus 4K decoding can run a Mac out of memory.
- Render reels one after another, not at once.
- Private things in a real recording: blur the field in the recording first, tracked through any scroll, then run `leakscan.py` again.

## Several reels from one long talk

- Pick moments, not takes: 35-60 s arcs with a story, a claim and a payoff. Map them back to word indices.
- Joins at talking speed often have no silence. Start on the connecting word ("Then", "And if you") or drop the clause.
- If the reel doesn't show how to do something, the plain long-video-to-reels look usually fits better than the board.
