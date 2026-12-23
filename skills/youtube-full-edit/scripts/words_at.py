import sys
from timeline import load
# words_at.py <work> <t0> <t1>: every kept word heard between t0 and t1 (edited seconds), with its time.
# Use it to anchor figures and camera moves to the exact word.
tm = load(sys.argv[1]); t0, t1 = float(sys.argv[2]), float(sys.argv[3])
print(" ".join(f"{tm.W[i]['w'].strip()}@{tm.heard(i):.2f}" for i in tm.kept if t0 <= tm.heard(i) <= t1))
print("cuts:", [round(c, 3) for c in tm.cut_times if t0 <= c <= t1])
