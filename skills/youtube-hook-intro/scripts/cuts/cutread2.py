"""cutread2.py <part>: every cut judged on the SOURCE audio.
For a cut (out -> in): KEEP tail / what was dropped right after it, and what was dropped right before the in / KEEP head.
A cut that only removes room tone is listed as a pause trim."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sc_lib import *
from hear import hear
part=sys.argv[1]; seg=json.load(open(f"{W}/{part}/edl.json"))["segments"]
out=open(f"{W}/{part}/cutread2.txt","w")
def rl(t):
    r=run_at(t,slack=2); return 0 if not r else (r[1]-r[0])/100
t=0; npause=0
for k in range(len(seg)-1):
    o=seg[k][1]*FR; i=seg[k+1][0]*FR; t+=seg[k][1]-seg[k][0]
    if 0<i-o<3.0 and max(RAW[int(o*100):int(i*100)+1])<Q+2:
        npause+=1; out.write(f"{k+1:3d} {t*FR:7.2f} pause trim {i-o:.2f}s  (src {o:.2f} > {i:.2f})\n"); continue
    a0=max(seg[k][0]*FR,o-3.2); b1=min(seg[k+1][1]*FR,i+3.2)
    out.write(f"{k+1:3d} {t*FR:7.2f} src {o:.2f} (pause {rl(o):.2f}) > {i:.2f} (pause {rl(i):.2f})\n")
    out.write(f"      KEEP ..{hear(a0,o)[-60:]}  ##  after: {hear(o,o+1.3)[:34]}\n")
    out.write(f"      before: {hear(i-1.3,i)[-34:]}  ##  KEEP {hear(i,b1)[:60]}..\n"); out.flush()
out.write(f"pause trims {npause}\n"); print("done",part)
