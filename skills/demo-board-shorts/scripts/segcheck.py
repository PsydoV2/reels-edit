"""segcheck.py WORK REEL_DIR: every segment of the cut with the words inside it. A segment with NO WORDS is something
reel_cut merged in between two takes (a hum, an "mhm", a breath): it happens when two keep ranges are adjacent in word
index. Fix it by giving the second range a start pin (3rd value) so the ranges don't merge."""
import json, sys
W = [json.loads(l) for l in open(sys.argv[1] + "/words.jsonl")]
e = json.load(open(sys.argv[2] + "/edl.json")); f = 1001 / 30000; t = 0
for s in e["segments"]:
    a, b = s[0] * f, s[1] * f
    ws = [w["w"].strip() for w in W if w["s"] < b - 0.05 and w["e"] > a + 0.05] if len(s) < 3 else ["(other source)"]
    print(f"{t:6.2f} src {a:7.2f}-{b:7.2f} {' '.join(ws)[:70]}{'' if ws else '   <-- NO WORDS'}"); t += b - a
