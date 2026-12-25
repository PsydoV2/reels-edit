"""ffmpeg pipes shared by the Linux ports."""
import json, os, subprocess
from fractions import Fraction

import numpy as np

FF, FP = os.environ.get("FFMPEG", "ffmpeg"), os.environ.get("FFPROBE", "ffprobe")
FR = Fraction(1001, 30000)                       # the skills' frame: 29.97 fps
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def probe(src):
    """{"w", "h" (upright), "fps" (Fraction), "dur", "matrix", "channels"}"""
    r = subprocess.run([FP, "-v", "error", "-show_streams", "-show_format", "-of", "json", src], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"can't read {src}: {r.stderr.strip()[-300:]}")
    d = json.loads(r.stdout); o = {"dur": float(d["format"].get("duration", 0)), "channels": 0}
    for s in d["streams"]:
        if s["codec_type"] == "audio" and not o["channels"]: o["channels"] = int(s["channels"])
        if s["codec_type"] == "video" and "w" not in o:
            rot = next((abs(int(float(x["rotation"]))) for x in s.get("side_data_list", []) if "rotation" in x), 0)
            w, h = s["width"], s["height"]
            o["w"], o["h"] = (h, w) if rot % 180 == 90 else (w, h)
            rate = s.get("avg_frame_rate", "0/0"); o["fps"] = Fraction(s["r_frame_rate"] if rate.endswith("/0") or rate.startswith("0/") else rate)
            o["matrix"] = {"smpte170m": "bt601", "bt470bg": "bt601", "bt2020nc": "bt2020", "bt2020c": "bt2020"}.get(s.get("color_space"), "bt709")
    return o


def wide(f):
    """a 1 MB pipe instead of 64 KB, where the system allows it"""
    try: import fcntl; fcntl.fcntl(f, 1031, 1 << 20)                           # F_SETPIPE_SZ
    except (OSError, ImportError): pass
    return f


def read_exact(f, n):
    """n bytes as a bytearray, fewer at the end. Read in place: joining the pipe's 64 KB pieces is very slow for 4K frames."""
    b = bytearray(n); v, k = memoryview(b), 0
    while k < n:
        c = f.readinto(v[k:])
        if not c: return b[:0] if not k else bytearray(v[:k])
        k += c
    return b


def frames(cmd, w, h, ch):
    """frames (h, w[, ch]) uint8 from an ffmpeg command that writes raw video to stdout"""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, bufsize=0); n = w * h * ch; wide(p.stdout)
    try:
        while True:
            b = read_exact(p.stdout, n)
            if len(b) < n: break
            yield np.frombuffer(b, np.uint8).reshape((h, w, ch) if ch > 1 else (h, w))
        if p.wait(): raise SystemExit(f"ffmpeg could not decode: {' '.join(map(str, cmd[:12]))} ...")
    finally:
        if p.poll() is None: p.kill()
        p.stdout.close(); p.wait()


class Encoder:
    def __init__(self, args): self.p = subprocess.Popen(args, stdin=subprocess.PIPE, bufsize=0); wide(self.p.stdin)
    def write(self, a):
        v = memoryview(np.ascontiguousarray(a)).cast("B")
        while len(v): v = v[self.p.stdin.write(v):]
    def close(self):
        self.p.stdin.close()
        if self.p.wait(): raise SystemExit("ffmpeg could not encode the result")


def stereo(src):
    """float32 (n, 2) at 48 kHz, starting at the file's time zero; a mono source is on both channels"""
    ch = probe(src)["channels"]
    if not ch: raise SystemExit(f"{src} has no audio track")
    n = 1 if ch == 1 else 2
    r = subprocess.run([FF, "-v", "error", "-i", src, "-map", "0:a:0", "-af", "aresample=48000:first_pts=0", "-ac", str(n), "-f", "f32le", "-"], capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode()[-400:])
    x = np.frombuffer(r.stdout, np.float32)
    return np.repeat(x[:, None], 2, 1) if n == 1 else x.reshape(-1, 2)
