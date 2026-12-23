#!/usr/bin/env python3
"""refs.py: your clips for the top half, from files on this Mac to clips the engine can use.

    refs.py look <file or folder> [...]                   one contact sheet per video (16 frames, times printed) to choose from by eye
    refs.py keep <name> <file> --credit "maker, where it came from, why you may use it" [--from S --dur S]
                                                          the chosen part, muted, 29.97 fps, into the library, with its own sheet and its credit logged
    refs.py list [word]                                   what the library already holds
    refs.py sheet <name>                                  redraw a clip's sheet

Library: $REF_LIBRARY, else $REELS_HOME/clips, else ~/reels/clips (clips, sheets/ and SOURCES.txt).
Only use footage you filmed, licensed, got permission for, or that is free to reuse (public domain, Creative Commons with its credit).
This tool does not download anything: put the files in a folder yourself."""
import os, subprocess, sys, datetime
from concurrent.futures import ThreadPoolExecutor
L = os.path.expanduser(os.environ.get("REF_LIBRARY") or os.environ.get("REELS_HOME", "~/reels") + "/clips").rstrip("/"); EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv")
ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def sheet(f, o, n=16, cols=8):
    d = dur(f); ff("-i", f, "-an", "-vf", "fps=%f,scale=240:300:force_original_aspect_ratio=decrease,pad=244:304:(ow-iw)/2:(oh-ih)/2,tile=%dx%d" % (n / d, cols, -(-n // cols)), "-frames:v", "1", "-update", "1", o); return ["%.1f" % ((i + .5) * d / n) for i in range(n)]
def look(f):
    os.makedirs(L + "/sheets/_look", exist_ok=True); o = "%s/sheets/_look/%s.jpg" % (L, os.path.splitext(os.path.basename(f))[0]); print("%s\n   %s   %.1f s, frames at %s" % (o, f, dur(f), " ".join(sheet(f, o))))
a = sys.argv[1:]
if not a: sys.exit(__doc__)
if a[0] == "look":
    F = []
    for p in map(os.path.expanduser, a[1:]): F += sorted(os.path.join(p, q) for q in os.listdir(p) if q.lower().endswith(EXT) and not q.startswith(".")) if os.path.isdir(p) else [p]
    with ThreadPoolExecutor(4) as ex: list(ex.map(look, F))
elif a[0] == "keep":
    n, f = a[1], os.path.expanduser(a[2]); opt = dict(zip(a[3::2], a[4::2])); o = "%s/%s.mp4" % (L, n); os.makedirs(L + "/sheets", exist_ok=True)
    if not opt.get("--credit"): sys.exit('say whose footage it is and why you may use it: --credit "..."')
    if os.path.exists(o): sys.exit("%s is already in the library: pick another name" % n)
    ff("-ss", opt.get("--from", "0"), *(["-t", opt["--dur"]] if "--dur" in opt else []), "-i", f, "-an", "-vf", "fps=30000/1001", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-g", "15", "-pix_fmt", "yuv420p", o); print(o, "frames at", " ".join(sheet(o, "%s/sheets/%s.jpg" % (L, n), 40, 10)))
    with open(L + "/SOURCES.txt", "a") as s: s.write("%s  %-24s %s\n" % (datetime.date.today(), n, opt["--credit"]))
elif a[0] == "list":
    if not os.path.isdir(L): sys.exit("no library yet at %s: add a clip with refs.py keep" % L)
    for f in sorted(os.listdir(L)):
        if f.endswith(".mp4") and not f.startswith(".") and (len(a) < 2 or a[1] in f): print("%-22s %5.1f s   sheets/%s.jpg" % (f[:-4], dur(L + "/" + f), f[:-4]))
elif a[0] == "sheet": print(" ".join(sheet("%s/%s.mp4" % (L, a[1]), "%s/sheets/%s.jpg" % (L, a[1]), 40, 10)))
else: sys.exit(__doc__)
