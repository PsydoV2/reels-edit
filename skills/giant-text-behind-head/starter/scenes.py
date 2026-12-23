# STARTER: proves the pipeline runs. Write the real scenes from the words said (docs/style.md), then delete this line.
from parts import *


def film(f):
    n = min(5, len(f.words)); W = [w["w"].strip(".,?!") for w in f.words]; T = [w["s"] for w in f.words]
    f.cam(0, f.dur, 1.0, 1.06)
    f.lead(" ".join(W[:n]), T[:n], f.dur, y=292, size=72)
    f.headline(W[n] if len(W) > n else W[-1], T[min(n, len(T) - 1)], f.dur, y=376)
