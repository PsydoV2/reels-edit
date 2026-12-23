"""fx/lab.py: try one or more effects over sample footage (or a flat background) and get a contact sheet.

    python3 fx/lab.py <name> <dur> '<json list of calls>' <t,t,t> [--footage clip.mp4] [--render]
    e.g. python3 fx/lab.py blur_line 4 '[{"fx":"blur_line","t0":0.3,"t1":3.8,"text":"This changes everything","accent":["everything"]}]' 1,2.5,3.5

Each call: {"fx": name, "t0", "t1", "box": [x, y, w, h] (optional), "z" (optional), ...effect options}.
Writes $REELS_HOME/_fxlab/<name>/ and $REELS_HOME/_fxlab/<name>/snaps/sheet.jpg; --render also writes <name>.mp4 (draft quality).
--footage puts your own 1920x1080 clip behind the effect; without it the background is flat #15161A.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ytkit import Comp
from paths import HOME

name, dur, calls, times = sys.argv[1], float(sys.argv[2]), json.loads(sys.argv[3]), [float(t) for t in sys.argv[4].split(",")]
P = f"{HOME}/_fxlab/{name}"
c = Comp(P, dur)
if "--footage" in sys.argv: c.footage(sys.argv[sys.argv.index("--footage") + 1])
else: c.html('<div style="position:absolute;inset:0;background:#15161A"></div>')
for k in calls:
    k = dict(k); fx = k.pop("fx"); t0 = k.pop("t0"); t1 = k.pop("t1"); box = k.pop("box", None); z = k.pop("z", 20)
    c.fx(fx, t0, t1, box=tuple(box) if box else None, z=z, **k)
c.write()
c.snapshot(times, f"{P}/snaps")
print("sheet:", f"{P}/snaps/sheet.jpg")
if "--render" in sys.argv:
    rc = c.render(f"{P}/{name}.mp4", quality="draft")
    print("render:", f"{P}/{name}.mp4", "rc", rc)
