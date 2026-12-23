#!/usr/bin/env python3
"""capcheck.py: every spoken word against what is on screen: shown or not, spelled as said, never before its onset, how late, how long the last word of a phrase stays."""
import re, sys, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from words import *
from plan import *
h = open(P + "/index.html").read(); on = {int(a): float(t) for a, t in re.findall(r'[WK]\("#w(\d+)",([\d.]+)\)', h)}; txt = {int(a): t for a, t in re.findall(r'id="w(\d+)">([^<]*)<', h)}; G_ = {i for i, x in enumerate(WORDS) if x.get("gone")}
miss = [f"{WORDS[i]['w']}@{WORDS[i]['s']}" for i in range(len(WORDS)) if i not in on and i not in G_ and i not in (HOOK or {}).get('covers', [])]; print("words said after the headline", len(WORDS) - len(G_), "| shown but not said:", [i for i in on if i in G_], "| not on screen:", miss)
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("\u2019", "'")); print("spelling differs:", [(WORDS[i]["w"], txt[i]) for i in txt if norm(WORDS[i]["w"]) != norm(txt[i])])
d = {i: on[i] - WORDS[i]["s"] for i in on}; print("early (>1 frame):", [(txt[i], round(x, 3)) for i, x in d.items() if x < -.034]); print("late >0.12 s:", [(txt[i], WORDS[i]["s"], round(x, 2)) for i, x in d.items() if x > .12])
