"""Shared by the cut tools: the envelope (env.txt, 100 levels a second in dB), the transcript, and where the real pauses are."""
import json, os, sys
W = os.environ.get("YT_WORK") or sys.exit("set YT_WORK to the video's work folder")
RAW=[float(x) for x in open(f"{W}/env.txt")]
WORDS=[json.loads(l) for l in open(f"{W}/words.jsonl")]
FR=1001/30000
# Quiet means close to this recording's own room tone: -45 dB for a clean mic, higher in a noisy room. Set YT_QUIET (dB) to override.
FLOOR=sorted(RAW)[len(RAW)//10]
Q=float(os.environ.get("YT_QUIET") or min(-28.0, max(-45.0, FLOOR+5)))
VOICE=Q+7                   # at or above this someone is speaking
MINRUN=14                   # a real pause: room tone for 0.14 s or more
def runs():
    """quiet runs; one or two noisy frames inside a pause do not split it"""
    raw=[];f=0;N=len(RAW)
    while f<N:
        if RAW[f]>=Q: f+=1; continue
        g=f
        while g<N and RAW[g]<Q: g+=1
        raw.append([f,g]); f=g
    out=[]
    for r in raw:
        if out and r[0]-out[-1][1]<=2 and max(RAW[out[-1][1]:r[0]])<VOICE: out[-1][1]=r[1]
        else: out.append(r)
    return [(a,b) for a,b in out if b-a>=MINRUN]
RUNS=runs()
import bisect
STARTS=[r[0] for r in RUNS]
def run_at(t, slack=6):
    """the quiet run that holds t, or whose edge is within `slack` frames of t, else None"""
    f=int(round(t*100)); j=bisect.bisect_right(STARTS,f+slack)-1
    if j>=0 and RUNS[j][0]-slack<=f<=RUNS[j][1]+slack: return RUNS[j]
    return None
def run_before(t):
    f=int(round(t*100)); j=bisect.bisect_right(STARTS,f)-1
    while j>=0 and RUNS[j][1]>f+2: j-=1
    return RUNS[j] if j>=0 else (0,0)                    # the file's own start and end count as pauses
def run_after(t):
    f=int(round(t*100)); j=bisect.bisect_left(STARTS,f)
    return RUNS[j] if j<len(RUNS) else (len(RAW),len(RAW))
def words_between(t0,t1):
    return " ".join(w["w"].strip() for w in WORDS if t0<=(w["s"]+w["e"])/2<t1)
def segs(part):
    return [[s*FR,e*FR] for s,e in json.load(open(f"{W}/{part}/edl.json"))["segments"]]
