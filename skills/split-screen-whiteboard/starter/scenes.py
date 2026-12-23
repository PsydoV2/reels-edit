"""STARTER: plain cards so the pipeline runs end to end. Replace every scene with a picture of what is said, then delete this line.

One block of HTML per sentence, laid out on the board: x 100-980, y 276-850 (captions sit at 872-940).
scenes(v, at) returns the board markup for version v; at("take", seconds) gives page time, for clips that need data-start.
big(v) returns the full-screen lines: a list of lines, each a list of (id, words, orange).
"""
import json
from parts import *
R = json.load(open("reel.json")); C = json.load(open("captions.json"))
CSS = ""
def scenes(v, at):
    takes = R["versions"][v] + R["body"]
    return "".join(f'<div class="scene" id="sc_{k}">{node("n_" + k, 425, 276)}<div class="abs bub" style="left:100px;top:420px;width:880px;height:380px;padding:60px;font-size:58px;font-weight:700;letter-spacing:-2px">{" ".join(g[0] or "" for g in C[k])}</div></div>' for k in takes)
def big(v): return []
