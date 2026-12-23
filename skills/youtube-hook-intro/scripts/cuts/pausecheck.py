"""pausecheck.py <part> [min]: stretches of the EDIT with no voice (nothing louder than room tone + a margin, see sc_lib) longer than min seconds"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sc_lib import *
if len(sys.argv)<2: sys.exit(__doc__)
part=sys.argv[1]; mn=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
seg=json.load(open(f"{W}/{part}/edl.json"))["segments"]
ed=[]; src=[]
for s,e in seg:
    f0,f1=int(round(s*FR*100)),int(round(e*FR*100)); ed+=RAW[f0:f1]; src+=list(range(f0,f1))
last=0; worst=[]
for i,v in enumerate(ed):
    if v>=VOICE:
        if (i-last)/100>=mn: worst.append(((i-last)/100,last/100,src[last]/100))
        last=i
worst.sort(reverse=True)
print(part,"gaps >=",mn,":",len(worst))
for g,t,s_ in worst[:25]: print(f"  {g:.2f}s at edit {t:7.2f} (src {s_:.2f})")
