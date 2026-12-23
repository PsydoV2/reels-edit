"""final.py <work> <out.mp4> [audio|video|all]: mix the sound effects under the voice, lay every overlay and takeover
over the base picture, and write the finished video.

Sounds come from the effects library ($SFX_LIB, default the kit in reels-shared): each file is peak-normalized, then set to the event's
gain; numbered variants of a kind are taken in turn. The mix is mastered to -14 LUFS with peaks under -1 dBTP.
"""
import glob, json, os, re, subprocess, sys
from config import FFMPEG as FF, SFX

W, OUTF = sys.argv[1], sys.argv[2]
STAGE = sys.argv[3] if len(sys.argv) > 3 else "all"
LIB = SFX
M = json.load(open(f"{W}/edit_map.json"))
D = M["frames"] / M["fps"]
EV = json.load(open(f"{W}/events.json"))
TK = json.load(open(f"{W}/takeovers.json")) if os.path.exists(f"{W}/takeovers.json") else []
OVL = f"{W}/gfx/overlays.mov"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: sys.exit(r.stderr[-1500:])
    return r


def lufs(path):
    r = run([FF, "-nostdin", "-v", "info", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1])


def audio():
    levels = json.load(open(f"{LIB}/levels.json")) if os.path.exists(f"{LIB}/levels.json") else {}
    files, turn, peak = {}, {}, {}
    for f in sorted(glob.glob(f"{LIB}/*.wav")):
        b = os.path.basename(f)
        m = re.fullmatch(r"([a-z]+)(?:-\d+)?\.wav", b)
        if m: files.setdefault(m.group(1), []).append(f)
    sfx = []
    for e in EV["events"]:
        sfx += [(e["t"] + t, k, g) for t, k, g in e["sfx"]]
    for o in TK:
        sfx += [(o["t"] + t, k, g) for t, k, g in o["sfx"]]
    sfx.sort()
    missing = sorted({k for _, k, _ in sfx if k not in files})
    if missing: sys.exit(f"library has no {missing}: add <kind>-1.wav files (reference/sound.md)")
    ins, chains = [], []
    for n, (t, k, g) in enumerate(sfx):
        f = files[k][turn.get(k, 0) % len(files[k])]
        turn[k] = turn.get(k, 0) + 1
        if f not in peak:
            r = run([FF, "-nostdin", "-v", "info", "-i", f, "-af", "volumedetect", "-f", "null", "-"])
            peak[f] = float(re.findall(r"max_volume:\s+(-?[\d.]+) dB", r.stderr)[-1])
        gain = g - peak[f] + levels.get(k, 0)
        ins += ["-i", f]
        ms = int(round(t * 1000))
        chains.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={gain:.2f}dB,adelay={ms}|{ms}[s{n}]")
    if not sfx: ins, chains, sfx = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"], ["[0:a]anull[s0]"], [None]
    graph = ";".join(chains) + ";" + "".join(f"[s{n}]" for n in range(len(sfx))) + \
        f"amix=inputs={len(sfx)}:normalize=0:dropout_transition=0,apad=whole_dur={D:.3f},atrim=0:{D:.3f}[out]"
    run([FF, "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", graph, "-map", "[out]",
         "-c:a", "pcm_s24le", f"{W}/sfx_bus.wav"])
    print(f"sfx bus: {sum(turn.values())} sounds from the library ({', '.join(f'{k} x{v}' for k, v in sorted(turn.items()))})")

    mix = (f"[0:a]pan=stereo|c0=c0|c1=c0[v];[v][1:a]amix=inputs=2:normalize=0:duration=first,"
           f"afade=t=in:d=0.15,afade=t=out:st={D - 0.6:.3f}:d=0.6")
    run([FF, "-nostdin", "-v", "error", "-y", "-i", f"{W}/voice.wav", "-i", f"{W}/sfx_bus.wav", "-filter_complex", mix,
         "-c:a", "pcm_s24le", f"{W}/mix_pre.wav"])
    l, _ = lufs(f"{W}/mix_pre.wav")
    run([FF, "-nostdin", "-v", "error", "-y", "-i", f"{W}/mix_pre.wav", "-af",
         f"volume={-14 - l:.2f}dB,alimiter=limit=0.87:attack=3:release=50:level=disabled", "-c:a", "pcm_s24le", f"{W}/mix.wav"])
    l2, p2 = lufs(f"{W}/mix.wav")
    print(f"mix.wav: {l2:.1f} LUFS, true peak {p2:.1f} dBFS")


def video():
    X, Yp = EV["pos"]
    ins = ["-i", f"{W}/base/base_v.mp4"]
    g, last, n = [], "0:v", 1
    for o in TK:                                   # takeovers: full frame, opaque
        ins += ["-i", f"{W}/gfx/tk_{o['name']}.mp4"]
        g.append(f"[{n}:v]setpts=PTS-STARTPTS+{o['t']:.4f}/TB[t{n}];[{last}][t{n}]overlay=0:0:eof_action=pass:repeatlast=0[b{n}]")
        last, n = f"b{n}", n + 1
    for e in EV["events"]:                         # chips, badges, GIF cards: cut out of the overlay render
        ins += ["-ss", f"{e['slot']:.4f}", "-t", f"{e['d']:.4f}", "-i", OVL]
        g.append(f"[{n}:v]setpts=PTS-STARTPTS+{e['t']:.4f}/TB[o{n}];[{last}][o{n}]overlay={X}:{Yp}:eof_action=pass:repeatlast=0:format=auto[b{n}]")
        last, n = f"b{n}", n + 1
    g.append(f"[{last}]fade=t=in:d=0.25,fade=t=out:st={D - 0.6:.3f}:d=0.6,format=yuv420p[v]")
    cmd = [FF, "-nostdin", "-y", *ins, "-i", f"{W}/mix.wav", "-filter_complex", ";".join(g),
           "-map", "[v]", "-map", f"{n}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high",
           "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart",
           "-frames:v", str(M["frames"]), OUTF]
    with open(f"{W}/final_render.log", "w") as log:
        r = subprocess.run(cmd, stderr=log)
    if r.returncode: sys.exit("video pass failed, see final_render.log")
    print(f"{OUTF} written")


if STAGE in ("audio", "all"): audio()
if STAGE in ("video", "all"): video()
