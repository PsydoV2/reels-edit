#!/usr/bin/env python3
"""Music bed. Reads the track named in project.json ("music_source"), finds its events and
writes them to work/music.json so the narration can be timed to them (work/anchors.json, see src/voice.py);
then levels the track under the voice and writes assets/audio/music.wav, cut to the film's length.

    python3 src/music.py            events + levelled bed (needs work/words.json for the length)
    python3 src/music.py --events   events only (before there are word timings)

project.json "music_bed": a number (about 0.25) holds an even, ambient track at that one level with a soft
start and a lifted tail after the voice; leave it null for a track with sections, which is ducked where the
full band plays.

Events, in the order they happen:  hitN = a single accent in a quiet stretch;  liftN / fallN = where the
full band comes in and drops out;  stop = the end of the last full section, when the track then rings out.
"""
import json, pathlib, subprocess, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.load(open(ROOT / "project.json"))
SRC = ROOT / cfg["music_source"]
if not SRC.exists():      # a film builds fine without music
    print(f"no music file at {cfg['music_source']}: nothing to do. To add music, save a licensed track there (docs/music-and-sound.md)."); sys.exit(0)
SR = 48000
QUIET, FULL, TAIL = 0.28, 0.18, 0.5     # gain while the track is sparse / while the full band plays / after the stop

def dec(af=None, ch=2):
    cmd = ["ffmpeg", "-v", "error", "-i", str(SRC)] + (["-af", af] if af else []) + ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, dtype=np.float32)

x = dec().reshape(-1, 2).copy()
lo = dec("lowpass=f=150", 1); h = SR // 50
MS = int(float(cfg.get("music_start") or 0) * SR)    # project.json "music_start": seconds into the track to begin
x, lo = x[MS:], lo[MS:]; total = len(x) / SR                                  # 20 ms frames of the low end
db = 20 * np.log10(np.array([np.sqrt((lo[i:i + h] ** 2).mean()) for i in range(0, len(lo) - h, h)]) + 1e-6)
thr = np.percentile(db, 92) - 5.0                                            # 5 dB under the full band: pickups and swells stay out
loud = db > thr
wide = np.array([loud[max(0, i - 12):i + 13].any() for i in range(len(loud))])  # bridge the gaps between kicks
runs = []; i = 0
while i < len(wide):
    if wide[i]:
        j = i
        while j < len(wide) and wide[j]: j += 1
        a = next(k for k in range(i, j) if loud[k]); b = max(k for k in range(i, j) if loud[k])
        if (b - a) * 0.02 >= 2.5:   # a section: it starts where the band is properly in, not at the first loud frame
            a = next((k for k in range(a, b) if db[k:k + 10].mean() > thr), a)
        runs.append((a * 0.02, (b + 1) * 0.02)); i = j
    else: i += 1
merged = []
for a, b in runs:                     # a dip of under a second inside a section is still the same section
    if merged and a - merged[-1][1] < 1.0 and max(b - a, merged[-1][1] - merged[-1][0]) >= 2.5: merged[-1] = (merged[-1][0], b)
    else: merged.append((a, b))
runs = merged
ev = {}; nh = nl = 0; sections = []
for a, b in runs:
    if b - a >= 2.5:
        nl += 1; ev[f"lift{nl}"] = round(a, 2); ev[f"fall{nl}"] = round(b, 2); sections.append([a, b])
    else:
        nh += 1; ev[f"hit{nh}"] = round(a, 2)
if sections and total - sections[-1][1] > 1.0 and total - sections[-1][1] < 15:
    ev["stop"] = ev.pop(f"fall{nl}")
json.dump(ev, open(ROOT / "work" / "music.json", "w"), indent=1)
print(f"{SRC.name}: {total:.1f} s; events:", " ".join(f"{k}@{v}" for k, v in sorted(ev.items(), key=lambda q: q[1])))

wp = ROOT / "work" / "words.json"
if "--events" in sys.argv or not wp.exists():
    sys.exit(0)
DUR = round(json.load(open(wp))[-1][2] + cfg["tail"], 1)
if DUR > total + 0.05: print(f"!! the film is {DUR} s but the music is {total:.1f} s: get a longer edit of the track")
N = min(int(DUR * SR), len(x)); y = x[:N]; tt = np.arange(N) / SR
BED = cfg.get("music_bed")           # an even ambient track: one level, a soft start, a lifted tail after the voice
vend = json.load(open(wp))[-1][2]
pts = [(0, QUIET)]
for a, b in ([] if BED else sections):
    last = "stop" in ev and abs(b - ev["stop"]) < 0.03
    pts += [(a - 0.35, QUIET), (a - 0.03, FULL), (b, FULL), (b + (0.3 if last else 0.9), TAIL if last else QUIET)]
    if last: pts += [(DUR - 0.9, TAIL)]
if BED: pts = [(0, 0.0), (1.4, BED), (vend - 0.4, BED), (vend + 1.4, min(1.0, BED * 2.6)), (DUR - 1.0, min(1.0, BED * 2.6))]
pts += [(DUR - 0.9, pts[-1][1]), (DUR, 0.0)]
pts = sorted((max(0.0, t), g) for t, g in pts if t <= DUR)
g = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)[:, None]
(ROOT / "assets" / "audio").mkdir(parents=True, exist_ok=True)
out = ROOT / "assets" / "audio" / "music.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(out)], input=(y * g).tobytes(), check=True)
print(f"wrote {out.relative_to(ROOT)} ({DUR} s)")
