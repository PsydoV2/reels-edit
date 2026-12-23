#!/usr/bin/env python3
"""hits.py: find the moments in a music track that motion should land on.

`npx hyperframes beats` gives the tempo grid. This adds what the grid can't tell you:
  - onsets: every transient, with strength and band (low = kick / impact, mid = snare / clap,
    high = hats / ticks), from spectral flux with an adaptive threshold
  - hits: the strongest onsets, thinned so no two are closer than --min-gap (the slams)
  - downbeats: which beat of the grid is "1" (bar starts), from where the low band hits hardest
  - energy: loudness per bar, plus lifts (big rises: a drop) and dips (breakdowns)

Usage:
  $PY ~/.claude/skills/motion-toolkit/scripts/hits.py track.mp3 [--beats beats.json] [--bpm 120] [--offset 0.035]
      [--top 24] [--min-gap 0.25] [--per-bar 4] [-o hits.json]

--beats takes the JSON that `npx hyperframes beats <file> --json` prints (bpm + beatTimes).
Needs numpy and ffmpeg (FFMPEG env var, else ffmpeg on PATH).
In a composition: const b = AE.beats(json); b(n) is beat n, b.near(t), b.after(t), b.downbeat(i),
b.onsetNear(t), b.onsetAfter(t), b.hits, b.lifts (every time snapped to a frame).
"""
import argparse, json, os, shutil, subprocess, sys

import numpy as np

SR = 22050
HOP = 256
NFFT = 2048


def ffmpeg_bin():
    for c in (os.environ.get("FFMPEG"), shutil.which("ffmpeg")):
        if c and os.path.exists(c):
            return c
    sys.exit("hits.py: ffmpeg not found (set FFMPEG)")


def load(path):
    raw = subprocess.run([ffmpeg_bin(), "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def stft_mag(x):
    win = np.hanning(NFFT).astype(np.float32)
    pad = np.concatenate([np.zeros(NFFT // 2, np.float32), x, np.zeros(NFFT // 2, np.float32)])
    n = 1 + (len(pad) - NFFT) // HOP
    idx = np.arange(NFFT)[None, :] + HOP * np.arange(n)[:, None]
    return np.abs(np.fft.rfft(pad[idx] * win, axis=1))          # frames x bins


def flux(mag, lo, hi):
    freqs = np.fft.rfftfreq(NFFT, 1 / SR)
    band = mag[:, (freqs >= lo) & (freqs < hi)]
    lg = np.log1p(100 * band)
    d = np.diff(lg, axis=0, prepend=lg[:1])
    return np.maximum(d, 0).sum(axis=1)


def pick(env, fps, k=1.4, win=0.25, min_gap=0.07):
    w = max(1, int(win * fps))
    out, last = [], -1e9
    for i in range(1, len(env) - 1):
        lo, hi = max(0, i - w), min(len(env), i + w + 1)
        thr = np.median(env[lo:hi]) * k + 0.02 * env.max()
        if env[i] > thr and env[i] >= env[i - 1] and env[i] >= env[i + 1] and (i - last) / fps >= min_gap:
            out.append(i); last = i
    return out


def tempo(env, fps):
    e = env - env.mean()
    ac = np.correlate(e, e, mode="full")[len(e) - 1:]
    lags = np.arange(len(ac)) / fps
    ok = (lags > 60 / 200) & (lags < 60 / 70)
    lag = lags[ok][np.argmax(ac[ok])]
    bpm = 60 / lag
    while bpm < 90: bpm *= 2
    while bpm > 180: bpm /= 2
    period = 60 / bpm
    phases = np.linspace(0, period, 64, endpoint=False)
    t = np.arange(len(env)) / fps
    score = [env[np.clip(np.round((np.arange(p, t[-1], period)) * fps).astype(int), 0, len(env) - 1)].sum() for p in phases]
    return bpm, float(phases[int(np.argmax(score))])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("--beats", help="JSON from `npx hyperframes beats <file> --json`")
    ap.add_argument("--bpm", type=float); ap.add_argument("--offset", type=float)
    ap.add_argument("--top", type=int, default=24); ap.add_argument("--min-gap", type=float, default=0.25)
    ap.add_argument("--per-bar", type=int, default=4)
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    x = load(a.audio)
    dur = len(x) / SR
    mag = stft_mag(x)
    fps = SR / HOP
    bands = {"low": flux(mag, 30, 160), "mid": flux(mag, 160, 2500), "high": flux(mag, 2500, 11000)}
    full = sum(v / (v.max() + 1e-9) for v in bands.values())
    peaks = pick(full, fps)
    onsets = []
    for i in peaks:
        contrib = {k: float(v[i] / (v.max() + 1e-9)) for k, v in bands.items()}
        onsets.append({"t": round(i / fps, 3), "strength": round(float(full[i] / full.max()), 3), "band": max(contrib, key=contrib.get)})

    # grid
    if a.beats:
        bj = json.load(open(a.beats))
        bpm = float(bj.get("bpm")); beats = [float(b) for b in bj.get("beatTimes", bj.get("beats", []))]
    else:
        if a.bpm:
            bpm, off = a.bpm, a.offset
            if off is None:   # phase of the given tempo: the offset whose beats sit on the most onset energy
                step = 60.0 / bpm
                cands = np.arange(0, step, 1.0 / fps)
                idx = lambda o: np.clip(np.round((o + np.arange(0, dur - o, step)) * fps).astype(int), 0, len(full) - 1)
                off = float(max(cands, key=lambda o: float(full[idx(o)].sum())))
        else:
            bpm, off = (float(v) for v in tempo(full, fps))
            if a.offset is not None: off = a.offset
        n = int((dur - off) * bpm / 60) + 1
        beats = [round(off + i * 60 / bpm, 3) for i in range(n)]       # from the index, never accumulated

    # downbeat phase: the beat position in the bar where the low band hits hardest
    low = bands["low"] / (bands["low"].max() + 1e-9)
    score = [0.0] * a.per_bar
    for i, b in enumerate(beats):
        j = int(round(b * fps));
        if 0 <= j < len(low): score[i % a.per_bar] += float(low[max(0, j - 2):j + 3].max())
    ph = int(np.argmax(score))
    downbeats = [b for i, b in enumerate(beats) if i % a.per_bar == ph]

    # strongest hits, thinned
    hits, taken = [], []
    for o in sorted(onsets, key=lambda o: -o["strength"]):
        if all(abs(o["t"] - t) >= a.min_gap for t in taken):
            hits.append(o); taken.append(o["t"])
        if len(hits) >= a.top: break
    hits.sort(key=lambda o: o["t"])
    for h in hits:
        nb = min(beats, key=lambda b: abs(b - h["t"])) if beats else None
        h["beat"] = nb; h["offBeat"] = round(h["t"] - nb, 3) if nb is not None else None

    # energy per bar, lifts and dips
    rms = np.sqrt(np.convolve(x * x, np.ones(HOP) / HOP, mode="same")[::HOP] + 1e-12)
    bars = downbeats + [dur]
    energy = []
    for s, e in zip(bars[:-1], bars[1:]):
        seg = rms[int(s * fps):max(int(s * fps) + 1, int(e * fps))]
        energy.append({"t": round(s, 3), "db": round(float(20 * np.log10(seg.mean() + 1e-9)), 1)})
    lifts = [energy[i]["t"] for i in range(1, len(energy)) if energy[i]["db"] - energy[i - 1]["db"] >= 3]
    dips = [energy[i]["t"] for i in range(1, len(energy)) if energy[i]["db"] - energy[i - 1]["db"] <= -3]

    res = {"file": os.path.basename(a.audio), "duration": round(dur, 3), "bpm": round(bpm, 2), "beats": beats,
           "downbeats": downbeats, "onsets": [o["t"] for o in onsets], "onsetDetail": onsets, "hits": hits,
           "energy": energy, "lifts": lifts, "dips": dips}
    s = json.dumps(res, indent=1)
    if a.out:
        open(a.out, "w").write(s)
        print(f"{a.out}: {bpm:.1f} BPM, {len(onsets)} onsets, {len(hits)} hits, downbeat phase {ph}, lifts at {lifts}")
    else:
        print(s)


if __name__ == "__main__":
    main()
