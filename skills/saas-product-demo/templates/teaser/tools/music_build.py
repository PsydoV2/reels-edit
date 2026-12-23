#!/usr/bin/env python3
"""Arrange the music for the film from one track, cut on downbeats.   python3 tools/music_build.py  (reads tools/music.json)

music.json:
  film          film length (s)
  source        the full track (assets/audio/src/<track>.wav), yours or a reels-shared bed (kit/music)
  lead_silence  seconds of silence at the top (the pain hook plays with no music: the dead air is real)
  segments      [{from: track_s, dur: s}, ...]  joined in order with a 30 ms crossfade; put every cut on a downbeat
                (scripts/hits.py in the motion-toolkit skill lists downbeats, lifts and the ending)
  out           assets/audio/music.wav
Typical: segment 1 starts one bar before the song's first lift so the lift lands on the reveal; the last segment is the
song's own ending under the end card.
No source yet: writes silence, so the scaffold still builds.
"""
import json, pathlib, subprocess, tempfile, os

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.load(open(ROOT / "tools" / "music.json"))
FILM, SR = float(C["film"]), 48000
out = ROOT / C.get("out", "assets/audio/music.wav"); out.parent.mkdir(parents=True, exist_ok=True)
src = ROOT / pathlib.Path(C["source"]).expanduser() if C.get("source") else None
if not src or not src.exists():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo", "-t", str(FILM),
                    "-c:a", "pcm_s16le", str(out)], check=True)
    print("no music source yet: wrote silence to", out.relative_to(ROOT)); raise SystemExit
segs = C["segments"]
ins, chain = [], []
for i, s in enumerate(segs):
    ins += ["-ss", str(s["from"]), "-t", str(s["dur"] + (0.03 if i < len(segs) - 1 else 0)), "-i", str(src)]
    chain.append(f"[{i}:a]aformat=sample_rates={SR}:channel_layouts=stereo[s{i}]")
last = "s0"
for i in range(1, len(segs)):
    chain.append(f"[{last}][s{i}]acrossfade=d=0.03:c1=tri:c2=tri[x{i}]"); last = f"x{i}"
tmp = pathlib.Path(tempfile.mkstemp(suffix=".wav")[1])
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-c:a", "pcm_s16le", str(tmp)], check=True)
n = int(FILM * SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                f"adelay=delays={int(float(C.get('lead_silence', 0)) * 1000)}:all=1,apad=whole_len={n},atrim=end_sample={n}",
                "-c:a", "pcm_s16le", str(out)], check=True)
os.remove(tmp)
print("wrote", out.relative_to(ROOT))
