#!/usr/bin/env python3
"""Sound-effects bus. Every sound belongs to something visible: a word slamming in, the comet cutting
something, typing, a window arriving, a scene change. Times come from work/words.json, the same list the
picture uses, so a new voice take moves the sounds with the picture.

    python3 src/mix_sfx.py

The library is a folder of short sounds named by kind and number: impact-1, whoosh-1, whoosh_soft, swish-1,
pop-1, tick-1, marker-1, riser-1, shutter, ding-1 ... (.wav). By default it is the free set in the reels-shared
skill (kit/sfx). To use your own licensed sounds, set "sfx_library" in project.json to your folder and keep the
names. With an empty plan no effects track is written and the film is built without one.
"""
import json, os, pathlib, subprocess
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.load(open(ROOT / "project.json"))
SKILLS = pathlib.Path(os.environ.get("CLAUDE_SKILLS_DIR", "~/.claude/skills")).expanduser()
LIB = pathlib.Path(cfg.get("sfx_library") or SKILLS / "reels-shared" / "kit" / "sfx").expanduser()
SR = 48000
words = json.load(open(ROOT / "work" / "words.json"))
W = [w[1] for w in words]; WE = [w[2] for w in words]
DUR = round(words[-1][2] + cfg["tail"], 1)
FRAME = 1 / cfg["fps"]
# peak level per kind, dBFS. These sit under a voice at about -15 LUFS; change a single hit with gain_db instead.
LEVEL = {"whoosh_soft": -21, "impact": -10, "whoosh": -19, "swish": -18, "pop": -18, "tick": -25, "shutter": -16, "riser": -13, "marker": -18, "scribble": -18, "ding": -21}

cache = {}
bus = np.zeros((int(DUR * SR), 2), dtype=np.float32)

missing = set()
def hit(t, file, gain_db=0.0):
    """Place `file` so its loudest moment lands one frame after picture time t (a riser therefore ENDS at t)."""
    if not (LIB / file).exists():
        missing.add(file); return
    if file not in cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(LIB / file), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
        m = np.abs(x).max(axis=1)
        cache[file] = (x, int(m.argmax()), float(m.max()))
    x, pk, mx = cache[file]
    y = x * (10 ** ((LEVEL[file.split("-")[0].split(".")[0]] + gain_db) / 20) / mx)
    start = int(round((t + FRAME) * SR)) - pk
    if start < 0:
        y = y[-start:]; start = 0
    end = min(len(bus), start + len(y))
    if end > start:
        bus[start:end] += y[: end - start]

tick = lambda k: f"tick-{k % 3 + 1}.wav"
def typing(t0, t1, n, g=0.0):
    """n key clicks spread from t0 to t1."""
    for k in range(n): hit(t0 + (t1 - t0) * k / n, tick(k), g)
slam = lambda t, g=0.0, big=False: hit(t, "impact-1.wav" if big else "impact-2.wav", g)

# ---------------------------------------------------------------------------------------------------
# THE PLAN. Write it scene by scene, next to the scene files, using the same word indexes and offsets
# the picture uses. Patterns that worked (the skill's examples/ folders each hold a whole film's plan):
#
#   scene change (smear, glitch, rush at the lens)      hit(t_out - 0.02, "whoosh-1.wav" or "swish-1.wav", 1)
#   a word slams in                                     slam(W[i] - 0.03, -4)         big=True for the 3-4 biggest
#   the comet cuts something                            hit(t + 0.04, "swish-2.wav", 5); slam(t + 0.07, -3)
#   something struck out / underlined                   hit(t, "marker-1.wav", -2)
#   typing                                              typing(W[a], WE[z], 6)
#   a UI thing pops in / a setting changes              hit(t, "pop-2.wav", 2)
#   frames stepping                                     hit(t + 0.03, "shutter.wav")
#   the one riser of the film, into the last big word   hit(W[last] - 0.08, "riser-2.wav")
#
# Keep it sparse enough that each sound still means something: roughly one or two a second at the busiest.
# ---------------------------------------------------------------------------------------------------

# Explainer plan (no music): fill in with this film's word indexes. examples/assistant-shop-pages/sfx_plan.py is a whole one.
#   air = "whoosh_soft.wav"
#   for t in (<each camFly start>): hit(t + 0.35, air, 0)          a quiet airy whoosh as the camera travels
#   for t in (<each camTo start>):  hit(t + 0.25, air, -7)         the same, softer, for glides inside an area
#   hit(<click time>, "tick-1.wav", 2)                              each cursor click
#   typing(t0, t1, max(3, int((t1 - t0) * 7)), -4)                  ticks while text types
#   hit(<send>, "pop-2.wav", -3); hit(<tile pops>, "pop-3.wav", -2); hit(<rail step / checklist tick>, "pop-1.wav", -6)
#   hit(<badge>, "ding-1.wav", -4)                                  one ding, for the payoff
# About 40-60 sounds in a minute, all quiet; nothing percussive.


peak = float(np.abs(bus).max())
if peak > 0.8:
    bus *= 0.8 / peak
(ROOT / "assets" / "audio").mkdir(parents=True, exist_ok=True)
out = ROOT / "assets" / "audio" / "sfx.wav"
if peak == 0:      # nothing placed: leave no silent track for the build to mount
    out.unlink(missing_ok=True)
    print("no effects placed (the plan is empty, or the library has none of these files): no effects track written")
    if missing: print("not in the library:", ", ".join(sorted(missing)))
    raise SystemExit(0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(out)], input=bus.tobytes(), check=True)
print("wrote", out.relative_to(ROOT), "peak", round(20 * np.log10(peak), 1), "dBFS")
if missing: print("not in the library, skipped:", ", ".join(sorted(missing)))
