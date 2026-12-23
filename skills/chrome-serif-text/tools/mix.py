#!/usr/bin/env python3
"""mix.py <project>: assets/audio/mix.wav = the voice (loudness evened out) + the music ducked under it + soft sounds on the
visible actions. All times come from plan.json, so run it again whenever the plan changes, then build.py."""
import json, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
    sys.exit(__doc__)
P = os.path.abspath(sys.argv[1]); E = build.load(P)
SR = 48000; END = E["END"]; N = int(END * SR); FR = build.FR
A = P + "/assets/audio/"


def rd(f, af="anull"):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, 2).astype("f8")


v = rd(A + "voice.wav", "highpass=f=70,loudnorm=I=-15.5:TP=-2:LRA=9:linear=false")[:N]
out = np.zeros((N, 2)); out[:len(v)] += v
fx = np.zeros((N, 2))


def put(f, t, g):
    if t >= END:
        return
    s = rd(A + f + ".wav"); i = max(0, int(t * SR)); s = s[:N - i] * g; fx[i:i + len(s)] += s


if E["open"]:
    put("swish2", 0.0, .20); put("swish1", .12, .10)                   # the three picture cards rise
for l in E["LOCK"]:                                                    # each big serif word lands
    put("whoosh_soft", l[4] - .12, .10)
for c in E["CHIPS"]:
    put("pop1", c[3] + .02, .14)
    if c[1] == "pill":
        put("ding2", c[3] + .38, .07)                                  # the check badge
for b in E["burns"]:
    put("whoosh_soft", b["frame"] * FR - .21, .24)
if E.get("card"):
    put("whoosh1", E["card"]["in"] - .08, .22); put("pop2", E["card"]["in"] + .30, .12)      # into the card, the notification
if E["bars"]:
    for i in range(5): put("tick1", E["bars"]["in"] + i * .13, .09)
if E["graph"]:
    g0 = E["graph"]["in"]; put("riser1", g0 - .6, .10); put("pop2", g0 + .1, .14); put("swish2", g0 + .1, .14)
if os.path.exists(A + "music.wav"):
    m = rd(A + "music.wav"); m = np.tile(m, (N // len(m) + 1, 1))[:N]  # a short track repeats
    h = 480; e = np.array([np.abs(out[i:i + h]).max() for i in range(0, N, h)]) > .03
    d = np.array([e[max(0, i - 20):i + 25].any() for i in range(len(e))]).astype(float); g = np.zeros(len(d)); y = d[0]
    for i, q in enumerate(d): y += (q - y) * (.12 if q > y else .04); g[i] = y
    g = np.interp(np.arange(N), np.arange(len(g)) * h, g)
    tt = np.arange(N) / SR; fade = np.clip(tt / .3, 0, 1) * np.clip((END - tt) / .5, 0, 1)
    out += m * ((.30 * (1 - g) + .16 * g) * fade)[:, None]
out += fx
pk = np.abs(out).max(); out *= min(1, .89 / pk)
w = wave.open(A + "mix.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
print("mix.wav %.2f s, peak %.2f before limit" % (N / SR, pk))
