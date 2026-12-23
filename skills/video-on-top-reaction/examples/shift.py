"""shift.py: put another opening on a finished reel. Copy the finished plan to build/v9.py, then in the new plan: from shift import *; everything after the opening moves by SH frames."""
from v9 import *
def moved(SH, KEEP):
    """the finished plan from frame KEEP on (its own numbers), moved by SH frames"""
    f = lambda n: n + SH; s = lambda t: t + SH * FR; ok = lambda t: t >= KEEP * FR - .001
    return dict(NF=f(NF), END=f(NF) * FR, JUMPS=[(f(j), w) for j, w in JUMPS if j >= KEEP], MORPH={f(k): v for k, v in MORPH.items() if k >= KEEP}, PATCH=[(f(a), f(b), p, q) for a, b, p, q in PATCH if a >= KEEP],
        SHIFT=[(f(q[0]),) + q[1:] for q in SHIFT if q[0] > KEEP], CAM=[(s(m[0]),) + m[1:] for m in CAM if ok(m[0])], REFS=[(s(r[0]), s(r[1])) + r[2:] for r in REFS if ok(r[0])], MONT=[(f(m[0]),) + m[1:] for m in MONT], MEND=f(MEND),
        FLASH=tuple(map(f, FLASH)), PUSH3=tuple(map(f, PUSH3)), BURNS=[(f(b), c) for b, c in BURNS if b >= KEEP], HOT=[(a, b, c, f(NF) * FR - .04 if o > END - .1 else s(o)) for a, b, c, o in HOT], FIRST={})
