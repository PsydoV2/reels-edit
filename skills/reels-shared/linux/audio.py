"""The voice chain of render.swift and render_reel.swift, and audio.swift, on numpy. Same filters, times and levels."""
import glob, json, math, os, subprocess, wave

import numpy as np
from numba import njit
from scipy.signal import lfilter

from ff import FF, stereo

SR = 48000
SPF = SR * 1001 / 30000                          # samples per frame, 1601.6
rnd = lambda v: int(math.floor(v + .5))


def audio(a):
    """audio <video> <out.wav> <out env.txt>: the voice, 48 kHz mono 16-bit, and its level every 10 ms in dBFS"""
    src, wav, env = a[:3]; x = stereo(src); mic = os.environ.get("REELS_MIC", "mix").lower()
    v = x[:, 0] if mic == "left" else x[:, 1] if mic == "right" else x.mean(1)
    with wave.open(wav, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((v * 32767).clip(-32768, 32767).round().astype("<i2").tobytes())
    e = 10 * np.log10((v[:len(v) // 480 * 480].reshape(-1, 480).astype(np.float64) ** 2).mean(1) + 1e-12)
    open(env, "w").write("".join(f"{q:.1f}\n" for q in e))
    print("status 2 peak dBFS", 20 * math.log10(max(1e-9, float(np.abs(v).max()))))


def pick_mic(x, mode="auto", ratio_db=12.):
    """one voice from two channels: the louder one when the other is near-silent, else both averaged"""
    if mode == "auto":
        el, er = (float((x[:, k].astype(np.float64) ** 2).sum()) + 1e-9 for k in (0, 1)); d = 10 * math.log10(el / er)
        mode = "left" if d > ratio_db else "right" if d < -ratio_db else "mix"
    return mode, (x[:, 0] if mode == "left" else x[:, 1] if mode == "right" else x.mean(1)).astype(np.float64)


def assemble(segs, voices):
    """segs: [(start, end, voice index)] in frames; a short fade at every cut"""
    out, cum, fi, fo = [], 0, int(.006 * SR), int(.025 * SR)
    for s, e, k in segs:
        n = rnd((cum + e - s) * SPF) - rnd(cum * SPF); a = rnd(s * SPF); c = np.zeros(n); part = voices[k][a:a + n]; c[:len(part)] = part
        i, o = min(fi, n), min(fo, n); c[:i] *= np.arange(i) / fi; c[n - o:] *= np.arange(o)[::-1] / fo
        out.append(c); cum += e - s
    return np.concatenate(out)


def _pass(x, f, high):
    w = 2 * math.pi * f / SR; al, c = math.sin(w) / (2 * .7071), math.cos(w); a0 = 1 + al; q = (1 + c if high else 1 - c) / 2
    return lfilter([q / a0, (-2 if high else 2) * q / a0, q / a0], [1, -2 * c / a0, (1 - al) / a0], x)
highpass = lambda x, f: _pass(x, f, True)
lowpass = lambda x, f: _pass(x, f, False)


def lufs(x):
    """BS.1770 integrated loudness of a mono signal played on both channels; -70 for silence"""
    k = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x)
    k = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], k); s = SR // 10
    q = (k[:len(k) // s * s].reshape(-1, s) ** 2).mean(1)
    if len(q) < 4: return -70.
    b = (q[:-3] + q[1:-2] + q[2:-1] + q[3:]) / 2; L = lambda z: -.691 + 10 * np.log10(z)
    b = b[b > 10 ** ((-70 + .691) / 10)]
    if not len(b): return -70.
    return float(L(b[L(b) > L(b.mean()) - 10].mean()))


@njit(cache=True)
def _plosive(eL, eV, cap, vloud, floor, rel, att):
    n = len(eL); g = np.ones(n); gf, pops, inpop, deep = 1., 0, False, 0.
    for i in range(n):
        t = 1.
        if eL[i] > cap: t = math.sqrt(cap / eL[i])
        d = 10 * math.log10(vloud / max(eV[i], 1e-15)); m = 10. if d <= 15 else (0. if d >= 30 else 10 * (30 - d) / 15); over = 10 ** (m / 10)
        if eL[i] > floor and eL[i] > eV[i] * over: t = min(t, math.sqrt(eV[i] * over / eL[i]))
        gf = t if t < gf else rel * gf + (1 - rel) * t; g[i] = gf
        if t < .6 and not inpop: pops += 1; inpop = True
        elif t > .95: inpop = False
        deep = min(deep, 20 * math.log10(max(t, 1e-4)))
    gb = 1.
    for i in range(n - 1, -1, -1):
        gb = g[i] if g[i] < gb else att * gb + (1 - att) * g[i]; g[i] = min(g[i], gb)
    return g, pops, deep


def deplosive(x):
    """caps the band under 250 Hz where breath and p-pops push it over the voice (see render_reel.swift)"""
    lo = lowpass(lowpass(x, 250), 250); hi = highpass(highpass(x, 250), 250); vb = lowpass(highpass(highpass(x, 400), 400), 4000); a = math.exp(-1 / (.005 * SR))
    def env(z): f = lambda q: lfilter([1 - a], [1, -a], q); z = z * z; return (f(z) + f(z[::-1])[::-1]) / 2
    eL, eV = env(lo), env(vb); v = np.sort(eV[::48]); vloud = max(1e-15, v[min(len(v) - 1, int(len(v) * .98))]); s = np.sort(eL[::48][eV[::48] > vloud * 1e-3])
    cap = s[min(len(s) - 1, int(len(s) * .97))] if len(s) else np.inf
    g, pops, deep = _plosive(eL, eV, cap, vloud, vloud * 10 ** -4.5, math.exp(-1 / (.06 * SR)), math.exp(-1 / (.003 * SR)))
    print(f"de-plosive: low band capped at {10 * math.log10(max(cap, 1e-15)):.1f} dBFS; {pops} pops turned down (deepest {deep:.0f} dB)")
    return hi + lo * g


@njit(cache=True)
def _compress(x, side):
    thr, ratio, knee = -26., 3., 6.; det, att, rel = math.exp(-1 / (.010 * SR)), math.exp(-1 / (.005 * SR)), math.exp(-1 / (.120 * SR))
    ms = gr = 0.; y = np.empty_like(x)
    for i in range(len(x)):
        ms = det * ms + (1 - det) * side[i] * side[i]; over = 10 * math.log10(ms + 1e-12) - thr; t = 0.
        if over > knee / 2: t = -(over - over / ratio)
        elif over > -knee / 2: k = over + knee / 2; t = -((1 - 1 / ratio) * k * k / (2 * knee))
        gr = att * gr + (1 - att) * t if t < gr else rel * gr + (1 - rel) * t; y[i] = x[i] * 10 ** (gr / 20)
    return y


@njit(cache=True)
def _release(h, c):
    r = 1.
    for i in range(len(h)): r = min(h[i], r + (1 - r) * c); h[i] = r


def limit(x):
    """5 ms lookahead peak limiter, ceiling -1.5 dBFS"""
    from scipy.ndimage import minimum_filter1d
    ceil, look = 10 ** (-1.5 / 20), int(.005 * SR); g = np.minimum(1, ceil / np.maximum(np.abs(x), 1e-9)); w = look + 1
    h = minimum_filter1d(g, w, mode="constant", cval=1., origin=-(w // 2)); _release(h, 1 - math.exp(-1 / (.06 * SR)))
    c = np.concatenate([[0.], np.cumsum(h)]); i = np.arange(1, len(x) + 1); avg = (c[i] - c[np.maximum(0, i - look)]) / np.minimum(i, look)
    return np.clip(x * avg, -ceil, ceil)


@njit(cache=True)
def _svf(noise, f, q):
    low = band = 0.; o = np.empty_like(noise)
    for i in range(len(noise)): low += f[i] * band; band += f[i] * (noise[i] - low - q * band); o[i] = band
    return o


def synth(kind):
    """a stand-in for a sound the library does not have"""
    rng = np.random.default_rng(len(kind)); s, e, pi = np.sin, np.exp, np.pi
    def noise(dur, fc, env, q=.6): u = np.arange(int(dur * SR)) / int(dur * SR); return _svf(rng.uniform(-1, 1, len(u)), 2 * s(pi * np.minimum(fc(u), 9000) / SR), q) * env(u)
    t = lambda d: np.arange(int(d * SR)) / SR; sweep = lambda f: s(np.cumsum(2 * pi * f / SR)); half = lambda u: np.maximum(0, s(pi * u))
    if kind == "whoosh": o = noise(.46, lambda u: 350 + 3400 * half(u) ** 1.4, lambda u: half(np.minimum(1, u * 1.15)) ** 2.4)
    elif kind == "swish": o = noise(.22, lambda u: 1400 + 5200 * half(u), lambda u: half(u) ** 2, .9)
    elif kind == "riser": o = noise(.95, lambda u: 300 + 4200 * u * u, lambda u: u ** 2.2 * (1 - np.maximum(0, (u - .93) * 14)))
    elif kind == "marker": o = noise(.38, lambda u: 2600 + 900 * half(u), lambda u: half(u) ** .8 * .8, 1.4)
    elif kind == "scribble": o = noise(.55, lambda u: 1900 + 1500 * s(pi * 9 * u), lambda u: half(u) ** .7 * (.6 + .4 * s(pi * 14 * u)), 1.2)
    elif kind == "pop": z = t(.12); o = sweep(280 + 900 * e(-z / .018)) * e(-z / .028); o[:90] += rng.uniform(-1, 1, 90) * .35 * (1 - np.arange(90) / 90)
    elif kind == "tick": z = t(.03); o = s(2 * pi * 2700 * z) * e(-z / .005)
    elif kind == "ding": z = t(.55); o = (s(2 * pi * 1320 * z) + .45 * s(2 * pi * 1980 * z) + .2 * s(2 * pi * 2640 * z)) * e(-z / .16) * np.minimum(1, z / .002)
    elif kind == "impact": z = t(.75); o = sweep(48 + 40 * e(-z / .05)) * e(-z / .2) + lfilter([.08], [1, -.92], rng.uniform(-1, 1, len(z))) * 2.5 * e(-z / .04)
    elif kind == "shutter": z = t(.16); o = rng.uniform(-1, 1, len(z)) * (e(-z / .006) + np.where(z > .07, e(-np.maximum(0, z - .07) / .008) * .8, 0))
    else: return np.zeros(0)
    return o / max(1e-6, np.abs(o).max())


def sample(path):
    r = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64) if r.returncode == 0 else np.zeros(0)
    return x / np.abs(x).max() if len(x) and np.abs(x).max() > 1e-6 else None


def add_sfx(x, events):
    lib = os.path.expanduser(os.environ.get("SFX_LIB") or "~/.claude/skills/reels-shared/kit/sfx")
    try: trim = json.load(open(f"{lib}/levels.json"))
    except (OSError, ValueError): trim = {}
    names = sorted(os.path.basename(p) for p in glob.glob(f"{glob.escape(lib)}/*") if p.lower().endswith(".wav") and not os.path.basename(p).startswith("._"))
    cache, turn, stand, used = {}, {}, set(), 0
    for ev in events:
        kind, path = ev.get("kind", ""), ev.get("file")
        if not path:
            fs = [n for n in names if n == f"{kind}.wav" or n.startswith(f"{kind}-")]
            if fs: k = turn.get(kind, 0); turn[kind] = k + 1; path = f"{lib}/{fs[k % len(fs)]}"
        key = path or "synth:" + kind
        if key not in cache: s = sample(path) if path else None; cache[key] = synth(kind) if s is None else s
        if path: used += 1
        else: stand.add(kind)
        tr = trim.get(kind, 0); b = cache[key] * 10 ** ((float(ev.get("gain", -26)) + (tr if isinstance(tr, (int, float)) else 0)) / 20); at = int(float(ev["t"]) * SR)
        a, z = max(0, at), min(len(x), at + len(b))
        if z > a: x[a:z] += b[a - at:z - at]
    print(f"sfx mixed: {len(events)} events, {used} from the library" + (f"; built-in synth for {', '.join(sorted(stand))} (add files to {lib} to replace them)" if stand else ""))


def master(x, events, reel, fade):
    """the whole chain. reel: the vertical reels' version (steeper high-pass, de-plosive, a side chain without lows)"""
    print(f"edited audio: {len(x) / SR:.1f}s")
    x = deplosive(highpass(highpass(x, 90), 90)) if reel else highpass(x, 80)
    L = lufs(x); print(f"loudness before: {L:.1f} LUFS"); x = x * 10 ** ((-20 - L) / 20) if L > -70 else x
    x = _compress(x, highpass(highpass(x, 150), 150) if reel else x); L = lufs(x); x = x * 10 ** ((-14 - L) / 20) if L > -70 else x
    add_sfx(x, events); x = limit(x); n = min(len(x), int(fade * SR)); x[len(x) - n:] *= np.arange(n)[::-1] / n
    print(f"loudness after: {lufs(x):.1f} LUFS, peak {20 * math.log10(max(1e-9, float(np.abs(x).max()))):.1f} dBFS")
    return x


def write_wav(path, x):
    """stereo, both channels the same, 24 bit"""
    i = (np.clip(x, -1, 1) * 8388607).round().astype("<i4"); b = np.repeat(i[:, None], 2, 1).reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3]
    with wave.open(path, "wb") as f: f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR); f.writeframes(b.tobytes())
