"""base.py: what every plan.py starts from. `from base import *`, then set what this reel needs. Do not edit per reel.
Times are reel seconds, frame numbers count from 0 at 29.97 fps, places are pixels on the 1080x1920 canvas."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(HERE); FR = 1001 / 30000
K = os.path.expanduser(os.environ.get("REF_LIBRARY") or os.environ.get("REELS_HOME", "~/reels") + "/clips").rstrip("/") + "/"     # your folder of clips (tools/refs.py fills it)
BURN = os.path.expanduser(os.environ.get("FILM_BURNS", "~/.claude/skills/reels-shared/kit/burns/v")).rstrip("/") + "/"     # burn-02 20 33 37 40 43 44
CUT = P + "/assets/v/cut_4k.mp4"; MATTE = P + "/assets/v/hook_matte.mp4"
load = lambda f: json.load(open(HERE + "/" + f))
# ---- the speaker
CROP = (1100, 1680)            # x and width of the part of the 3840x2160 frame that is ever used
SHIFT = []                     # [(until frame, dx, dy)] source px that cancel a small camera nudge between recordings
PATCH = []                     # [(first frame, frame after the last, file, second in file)] frames taken from elsewhere: a longer tail, a longer head
TOE = None                     # (until frame, [levels in], [levels out]) brings one recording's blacks to the others
BIG = ("P", "W", "W2")         # layouts reached by a punch: a longer shutter
SEAM = 960
# ---- everything a reel may leave out
JUMPS = []; REFS = []; MONT = []; MEND = 0; FLASH = (); PUSH3 = (); BURNS = []; LOOP = None; MORPH = {}
WALL = None; CODE = None; LIGHT = None; HOOK = None; CAP = []; HOT = []; FIX = {}; FIRST = {}; MUSIC = {}
