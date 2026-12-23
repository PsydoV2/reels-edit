#!/usr/bin/env python3
"""Makes every sound effect and music bed in this repo from scratch (numpy only), so nothing here needs a licence.

    python3 ~/.claude/skills/reels-shared/tools/make_sounds.py [out folder, default the kit folder beside tools]

The names, lengths and peak times are fixed: the styles place each sound by its peak. Swap any file for your own
with the same name; keep the peak in about the same place, or change the start time by the difference.
"""
import os, sys, wave
import numpy as np

R = 48000
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kit")
rng = np.random.default_rng(7)


def band(x, lo, hi, soft=.35):
    """Zero-phase band pass with soft edges."""
    n = len(x); f = np.fft.rfftfreq(n, 1 / R); lf = np.log2(np.maximum(f, 1))
    up = 1 / (1 + np.exp(-(lf - np.log2(max(lo, 1))) / soft * 4)); dn = 1 / (1 + np.exp((lf - np.log2(hi)) / soft * 4))
    return np.fft.irfft(np.fft.rfft(x) * up * dn, n)


def noise(n): return rng.normal(size=n)


def hump(t, peak, dur, a=2.2, b=3.0):
    """Rises to 1 at `peak`, back to 0 at `dur`."""
    return np.where(t < peak, np.clip(t / peak, 0, 1) ** a, np.clip((dur - t) / (dur - peak), 0, 1) ** b)


def sweep(n, t, f0, f1, width=1.2, steps=14):
    """Noise whose band glides from f0 to f1."""
    out = np.zeros(n); x = noise(n); pos = np.linspace(0, 1, steps); k = t / t[-1]
    for p in pos:
        c = f0 * (f1 / f0) ** p
        out += band(x, c / 2 ** (width / 2), c * 2 ** (width / 2)) * np.clip(1 - np.abs(k - p) * (steps - 1), 0, 1)
    return out


def tone(t, f, d): return np.sin(2 * np.pi * f * t) * np.exp(-t * d)


def save(name, x, peak, folder="sfx", stereo=.0):
    x = np.asarray(x, float)
    if x.ndim == 1:
        shift = int(.0006 * R * (1 if stereo else 0)); x = np.stack([x, np.roll(x, shift)], 1)
    n = min(len(x) // 2, int(.002 * R)); x[:n] *= np.linspace(0, 1, n)[:, None]; m = min(len(x) // 3, int(.012 * R)); x[-m:] *= np.linspace(1, 0, m)[:, None]
    x *= peak / np.abs(x).max(); rate = R
    if folder == "music": x = x[::2]; rate = R // 2          # the beds hold nothing above 11 kHz, so half the rate is enough
    os.makedirs(f"{OUT}/{folder}", exist_ok=True)
    with wave.open(f"{OUT}/{folder}/{name}.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype("<i2").tobytes())


def T(d): return np.arange(int(d * R)) / R


def effects():
    def whoosh(d, pk, f0, f1, w=1.5): t = T(d); return sweep(len(t), t, f0, f1, w) * hump(t, pk, d)
    save("whoosh-1", whoosh(.90, .346, 260, 1500), .24, stereo=1); save("whoosh-2", whoosh(1.64, .418, 160, 900), .19, stereo=1); save("whoosh_soft", whoosh(.90, .346, 180, 700, 1.2), .24, stereo=1)
    save("swish-1", whoosh(.672, .18, 900, 4200, 1.3), .35, stereo=1); save("swish-2", whoosh(.191, .067, 1500, 6000, 1.6), .80, stereo=1)
    def pop(d, pk, f): t = T(d); u = np.maximum(t - pk + .012, 0); return np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-u * 60))) / R) * np.exp(-u * 26) * (t > pk - .012) * np.clip((t - pk + .012) / .004, 0, 1)
    save("pop-1", pop(.263, .02, 420), .134); save("pop-2", pop(.197, .037, 620), .16); save("pop-3", pop(.212, .06, 820), .12)
    def tick(d, f, dec): t = T(d); return (band(noise(len(t)), f * .7, f * 1.6) * .8 + .5 * np.sin(2 * np.pi * f * t)) * np.exp(-t * dec) * np.clip(t / .002, 0, 1)
    save("tick-1", tick(.176, 2600, 60), .135); save("tick-2", tick(.193, 1900, 55), .117); save("tick-3", tick(.095, 3400, 90), .32)
    def ding(d, pk, f): t = T(d); u = np.maximum(t - pk + .01, 0); return sum(a * tone(u, f * k, 3.5 * k ** .7) for k, a in ((1, 1), (2.0, .35), (3.01, .16), (5.4, .06))) * np.clip(u / .006, 0, 1)
    save("ding-1", ding(.80, .056, 1318), .06); save("ding-2", ding(1.2, .032, 1046), .27)
    t = T(2.05); save("chime", sum(np.roll(tone(t, f, 2.2), int(s * R)) * (t >= s) for f, s in ((784, .0), (988, .18), (1318, .36), (1568, .54))), .12, stereo=1)
    def impact(d, f): t = T(d); return (np.sin(2 * np.pi * np.cumsum(f + 90 * np.exp(-t * 22)) / R) * np.exp(-t * 3.2) + .25 * band(noise(len(t)), 90, 1400) * np.exp(-t * 14)) * np.clip(t / .012, 0, 1)
    save("impact-1", impact(1.749, 44), .70); save("impact-2", impact(2.151, 36), .5)
    def riser(d, pk): t = T(d); return sweep(len(t), t, 400, 5200, 1.4) * np.where(t < pk, (t / pk) ** 2.6, np.clip((d - t) / (d - pk), 0, 1) ** 2) + .1 * np.sin(2 * np.pi * np.cumsum(180 + 520 * (t / pk) ** 2) / R) * np.where(t < pk, (t / pk) ** 3, 0)
    save("riser-1", riser(1.0, .846), .55, stereo=1); save("riser-2", riser(.973, .82), .30, stereo=1)
    t = T(.379); sh = lambda c, d, f: band(noise(len(t)), f, f * 3) * np.exp(-np.maximum(t - c, 0) * d) * (t >= c)
    save("shutter", .45 * sh(.05, 90, 1800) + sh(.236, 80, 1400) + .4 * sh(.262, 70, 2600), .8)
    def pen(d, hits): t = T(d); return band(noise(len(t)), 1800, 6500) * sum(np.exp(-((t - c) / w) ** 2) * a for c, w, a in hits)
    save("marker-1", pen(.644, [(.058, .03, 1), (.24, .09, .5), (.42, .08, .4)]), .6); save("marker-2", pen(.96, [(.2, .1, .5), (.45, .1, .6), (.671, .07, 1)]), .6)
    save("scribble-1", pen(1.3, [(.12, .05, .6), (.3, .06, .8), (.522, .06, 1), (.75, .06, .8), (.97, .05, .7), (1.15, .05, .5)]), .6); save("scribble-2", pen(.545, [(.046, .03, 1), (.2, .05, .7), (.36, .05, .6)]), .6)
    save("rustle", pen(.52, [(.1, .05, .5), (.267, .05, 1), (.4, .04, .4)]), .5, stereo=1)
    t = T(.42); save("thump", np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-t * 30)) / R) * np.exp(-t * 10), .58)
    t = T(.95); save("boom", np.sin(2 * np.pi * np.cumsum(34 + 62 * np.exp(-t * 16)) / R) * np.exp(-t * 4.6) + .1 * band(noise(len(t)), 300, 1800) * np.exp(-t * 55), .88)


def bed(name, bpm, bars, chords, bright, kick, keys, seed):
    """A calm, even bed: warm pad, soft keys, a low pulse. Loops on the bar."""
    B = 60 / bpm; N = int(bars * 4 * B * R); t = np.arange(N) / R; g = np.random.default_rng(seed); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    X = np.zeros((N, 2))
    def add(p, w, l, r):
        m = min(N - p, len(w))
        if m > 0: X[p:p + m, 0] += w[:m] * l; X[p:p + m, 1] += w[:m] * r
    for b in range(bars):
        c = chords[b % len(chords)]; a = int(b * 4 * B * R); u = np.arange(int(4.5 * B * R)) / R; env = np.clip(u / .5, 0, 1) * np.clip((u[-1] - u) / .5, 0, 1)
        for m in c[1:]:
            for d, l, r in ((-.05, .8, .35), (.05, .35, .8)):
                f = hz(m + d); add(a, .10 * env * sum(np.sin(2 * np.pi * f * k * u + g.uniform(0, 6)) / k ** 1.7 for k in (1, 2, 3, 4)), l, r)
        add(a, .13 * env * (np.sin(2 * np.pi * hz(c[0]) * u) + .35 * np.sin(4 * np.pi * hz(c[0]) * u)), 1, 1)
        for i, (beat, j) in enumerate(keys):
            v = np.arange(int(1.4 * R)) / R; f = hz(c[1 + j % (len(c) - 1)] + 12); add(a + int(beat * B * R), .085 * np.exp(-v * 3.2) * np.clip(v / .006, 0, 1) * (np.sin(2 * np.pi * f * v) + .3 * np.sin(4 * np.pi * f * v) * np.exp(-v * 6)), .75 - .4 * (i % 2), .35 + .4 * (i % 2))
    X *= (1 - .45 * np.exp(-(t % B) * 6.5))[:, None]; v = np.arange(int(.32 * R)) / R; k = np.exp(-v * 13) * np.clip(v / .004, 0, 1) * np.sin(2 * np.pi * (46 * v + 1.6 * (1 - np.exp(-v * 28)))); h = band(noise(int(.05 * R)), 5000, 11000) * np.exp(-np.arange(int(.05 * R)) / R * 90)
    for i in range(bars * 4):
        if i % 2 == 0 or kick > .2: add(int(i * B * R), kick * k, 1, 1)
        if kick > .15: add(int((i + .5) * B * R), .03 * h, .8, 1)
    X = np.stack([band(X[:, i], 45, bright) for i in (0, 1)], 1); save(name, X, .5, "music")


def beds():
    bed("bed-upbeat", 96, 24, [(33, 57, 60, 64, 67), (29, 53, 57, 60, 64), (36, 55, 60, 64, 67), (31, 55, 59, 62, 67)], 3200, .30, ((0, 0), (.75, 2), (1.5, 1), (2.5, 3), (3.25, 2)), 3)
    bed("bed-calm", 72, 16, [(38, 57, 62, 65, 69), (34, 53, 58, 62, 65), (41, 57, 60, 65, 69), (36, 55, 60, 64, 67)], 1500, .10, ((.5, 1), (2, 3), (3.5, 2)), 5)
    bed("bed-steady", 92, 28, [(40, 55, 59, 64, 67), (36, 55, 60, 64, 67), (43, 55, 59, 62, 67), (38, 54, 57, 62, 66)], 2400, .22, ((0, 0), (1, 2), (2, 1), (3, 3), (3.5, 2)), 9)
    bed("bed-warm-pulse", 76, 24, [(41, 57, 60, 64, 67), (40, 55, 59, 62, 67), (38, 53, 57, 60, 64), (36, 52, 55, 59, 62)], 1200, .13, ((.5, 0), (1.5, 2), (2, 1), (3, 3), (3.5, 2)), 4)


if __name__ == "__main__":
    effects(); beds(); print("wrote", ", ".join(sorted(os.listdir(OUT + "/sfx")) + sorted(os.listdir(OUT + "/music"))))
