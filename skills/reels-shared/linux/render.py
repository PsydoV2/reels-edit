"""render.swift and render_reel.swift on ffmpeg, OpenCV and numpy: the cut, the voice chain, and for the wide videos the
4K compositor (punch-ins, split / hero / takeover layouts, whips, graphics over the footage).

The files come out as H.264 instead of HEVC: ffmpeg writes it several times faster in software, Chrome on Linux can play
it back inside a composition, and Windows opens it without an extra codec. REELS_X264_PRESET (veryfast) and
REELS_X264_CRF (16) change speed and quality.
"""
import json, math, os, sys, time

import cv2, numpy as np

import audio as au
from ff import BT709, FF, FR, Encoder, frames, probe, stereo

F = float(FR)
load = lambda p: json.load(open(p)) if os.path.exists(p) else {}


def cut_frames(srcs, segs, pix, w, h):
    """every frame of the cut in order. segs: [(start, end, source index)]. Exactly end - start frames each."""
    ch = 3
    for s, e, k in segs:
        i = srcs[k]; n = e - s; got, last = 0, None
        fit = "" if (i["w"], i["h"]) == (w, h) else f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
        vf = f"fps=30000/1001:start_time=0,{fit}scale=in_color_matrix={i['matrix']}:out_color_matrix=bt709:out_range={'pc' if pix == 'bgr24' else 'tv'}"
        cmd = [FF, "-v", "error", "-ss", f"{max(0, s * F - .002):.5f}", "-i", i["path"], "-an", "-vf", vf, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", pix, "-"]
        for fr in (frames(cmd, w, h, ch) if pix == "bgr24" else frames(cmd, w, h * 3 // 2, 1)):
            got += 1; last = fr; yield fr
        if last is None: raise SystemExit(f"the source has no picture at {s * F:.2f} s (segment {s}-{e})")
        for _ in range(n - got): yield last                                    # the cut runs a frame past the end of the source


def encoder(out, wav, t0, dur, pix, w, h, ow, oh):
    vf = (f"scale={ow}:{oh}:out_color_matrix=bt709:out_range=tv,format=yuv420p" if pix == "bgr24" else "null")
    return Encoder([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{w}x{h}", "-r", "30000/1001", "-i", "-", "-ss", f"{t0:.5f}", "-t", f"{dur:.5f}", "-i", wav,
                    "-map", "0:v", "-map", "1:a", "-vf", vf, "-c:v", "libx264", "-preset", os.environ.get("REELS_X264_PRESET", "veryfast"), "-crf", os.environ.get("REELS_X264_CRF", "16"),
                    "-pix_fmt", "yuv420p", "-color_range", "tv", *BT709, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out])


class Progress:
    def __init__(self, n): self.n, self.t0 = n, time.time(); self.next = self.t0 + 15
    def __call__(self, k):
        if time.time() > self.next:
            self.next += 15; el, p = time.time() - self.t0, max(1e-9, k / self.n); print(f"export {p * 100:.1f}%  elapsed {el:.0f}s  eta {el / p - el:.0f}s", flush=True)
    def done(self): print(f"export status: 3 ok in {time.time() - self.t0:.0f}s")


# ---------- vertical reels: a plain cut ----------
def render_reel(a):
    """render_reel <source video> <edl.json> <out.mp4> <reel dir> [audio]"""
    if len(a) < 4: raise SystemExit(render_reel.__doc__)
    src, edl, out, work = a[0], json.load(open(a[1])), a[2], a[3]; plan = load(f"{work}/plan.json")
    segs = [(s[0], s[1], s[2] if len(s) > 2 else 0) for s in edl["segments"]]; paths = [src, *edl.get("sources", [])]
    mode = (os.environ.get("REELS_MIC") or load(f"{work}/../../source.json").get("mic") or "auto").lower(); print(f"reading audio (mic: {mode})…")
    x = au.assemble(segs, {k: au.pick_mic(stereo(paths[k]), mode, 10 * math.log10(30))[1] for k in {s[2] for s in segs}})
    x = au.master(x, plan.get("sfx", []), True, .8 if plan.get("fade") else .06); wav = f"{work}/edit_audio.wav"; au.write_wav(wav, x)
    if a[4:5] == ["audio"]: print("audio written"); return
    info = {k: {**probe(paths[k]), "path": paths[k]} for k in {0} | {s[2] for s in segs}}; w, h = (info[0][q] // 2 * 2 for q in "wh"); n = sum(e - s for s, e, _ in segs)
    print(f"building the cut…\ntimeline: {len(segs)} cuts, {n * F:.1f}s, source {w}x{h}", flush=True)
    enc = encoder(out, wav, 0, n * F, "yuv420p", w, h, w, h); pr = Progress(n)
    for k, f in enumerate(cut_frames(info, segs, "yuv420p", w, h)): enc.write(f); pr(k + 1)
    enc.close(); pr.done()


# ---------- wide videos: the compositor. Coordinates run from the top left. ----------
W, H = 3840, 2160
FACE = (.51 * W, .40 * H); MORPH, WHIP, TAKE = .48, .24, .34
DARK = np.full((H, W, 3), (10, 8, 8), np.uint8)
ORANGE = (0, 107, 255)


def bezier(x1, y1, x2, y2):
    def f(x):
        if x <= 0: return 0.
        if x >= 1: return 1.
        u = x
        for _ in range(12):
            b = 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u * u * x2 + u ** 3 - x; d = 3 * (1 - u) ** 2 * x1 + 6 * (1 - u) * u * (x2 - x1) + 3 * u * u * (1 - x2)
            if abs(d) < 1e-6: break
            u = max(0., min(1., u - b / d))
        return 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u * u * y2 + u ** 3
    return f
zoom_ease, morph_ease, whip_ease = bezier(.72, 0, .22, 1.10), bezier(.70, 0, .20, 1.10), bezier(.80, 0, .20, 1)
clamp = lambda v: max(0., min(1., v))


class Section:
    def __init__(self, g, work):
        self.name, self.start, self.end, self.layout, self.kind = g["name"], float(g["start"]), float(g["end"]), g["layout"], g.get("kind", "none"); self.reader = {}
        self.files = {"opaque": [f"{work}/gfx/{self.name}.mp4"], "overlay": [f"{work}/gfx/{self.name}_{q}.mp4" for q in "kw"]}.get(self.kind, [])
        if not all(os.path.exists(f) for f in self.files): print(f"  (missing render for {self.name})"); self.kind, self.files = "none", []

    def frame(self, t, k=0):
        """the graphic at edit time t (4K), or None before its start and after its end. Times must not go backwards."""
        i = int((t - self.start) / F + 1e-3)
        if i < 0: return None
        if k not in self.reader:
            m = probe(self.files[k])["matrix"]
            self.reader[k] = [frames([FF, "-v", "error", "-ss", f"{max(0, i * F - .002):.5f}", "-i", self.files[k], "-an", "-vf", f"fps=30000/1001:start_time=0,scale={W}:{H}:in_color_matrix={m}",
                                      "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], W, H, 3), i - 1, None]
        r = self.reader[k]
        while r[1] < i: r[2] = next(r[0], None); r[1] += 1
        return r[2]

    def close(self):
        for r in self.reader.values(): r[0].close(); r[2] = None
        self.reader = {}


class Compositor:
    def __init__(self, plan, work, total):
        rect = lambda d: tuple(float(d[k]) for k in ("x", "y", "w", "h"))
        self.pip = rect(plan.get("pip") or dict(x=80, y=80, w=1120, h=630)); self.card = rect(plan.get("card") or dict(x=2400, y=92, w=1360, h=1900))
        self.zooms = [(float(z["t"]), float(z["s"]), float(z["dur"]), float(z.get("x", 0))) for z in plan.get("zooms", [])]; self.total = total
        self.secs = [Section(g, work) for g in plan.get("sections", [])] or [Section(dict(name="all", start=0, end=total, layout="FULL"), work)]; self.masks = {}

    def zoom(self, t):
        v, x = 1., 0.
        for zt, s, d, zx in self.zooms:
            if zt > t: break
            k = 1. if d == 0 or t - zt >= d else zoom_ease((t - zt) / d); v += (s - v) * k; x += (zx - x) * k
        return v, x

    def rect(self, l): return (0., 0., W, H) if l == "FULL" else self.card if l == "SPLIT" else self.pip
    def crop(self, l):
        if l != "SPLIT": return (0., 0., W, H)
        cw = H * self.card[2] / self.card[3]; return (min(max(FACE[0] - cw / 2, 0), W - cw), 0., cw, H)

    def rounded(self, r, radius):
        """a soft-edged rounded rectangle, 0-255, over the frame"""
        m = np.zeros((H, W), np.uint8); x, y, w, h = (int(round(v)) for v in r); q = int(min(radius, w / 2, h / 2))
        if w < 1 or h < 1: return m
        cv2.rectangle(m, (x + q, y), (x + w - 1 - q, y + h - 1), 255, -1); cv2.rectangle(m, (x, y + q), (x + w - 1, y + h - 1 - q), 255, -1)
        for cx in (x + q, x + w - 1 - q):
            for cy in (y + q, y + h - 1 - q): cv2.circle(m, (cx, cy), q, 255, -1, cv2.LINE_AA)
        return m

    def boxed(self, head, crop, r, box, under):
        """the head in a rounded box with an orange ring and a shadow, over `under`. box 0-1 brings ring, radius and shadow in"""
        ring, rad = 8 * box, 56 * box; key = tuple(round(v, 1) for v in (*r, box))
        if key not in self.masks:
            if len(self.masks) > 2: self.masks.clear()
            big = self.rounded((r[0], r[1] + 24, r[2], r[3]), rad); s = cv2.resize(big, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            sh = cv2.resize(cv2.GaussianBlur(s, (0, 0), 34 / 4), (W, H), interpolation=cv2.INTER_LINEAR)
            self.masks[key] = [cv2.merge([m] * 3) for m in (255 - cv2.convertScaleAbs(sh, alpha=.6 * box), self.rounded((r[0] - ring, r[1] - ring, r[2] + 2 * ring, r[3] + 2 * ring), rad + ring), self.rounded(r, rad))]
        shade, edge, mask = self.masks[key]; img = cv2.multiply(under, shade, scale=1 / 255)
        img = mix(img, np.full_like(img, ORANGE), cv2.convertScaleAbs(edge, alpha=box) if box < 1 else edge)
        k = r[3] / crop[3]; M = np.float32([[k, 0, r[0] + (r[2] - crop[2] * k) / 2 - crop[0] * k], [0, k, r[1] - crop[1] * k]])
        if k < .6: q = .5; head = cv2.resize(head, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); M[:, :2] /= q            # no shimmer when it is shrunk a lot
        return mix(img, cv2.warpAffine(head, M, (W, H), flags=cv2.INTER_LINEAR), mask)

    def overlay(self, s, t, bg, op):
        """a graphic rendered on black and on white: over(bg) = B + bg * (1 - (W - B))"""
        b, w = s.frame(t, 0), s.frame(t, 1)
        if b is None or w is None or op <= 0: return bg
        o = cv2.add(cv2.multiply(bg, cv2.absdiff(w, b), scale=1 / 255), b); return o if op >= .999 else cv2.addWeighted(o, op, bg, 1 - op, 0)

    def whip(self, a, b, u, vertical=False):
        p = whip_ease(u); r = int(math.sin(math.pi * min(1, u)) * 90); n = H if vertical else W; d = int(round(n * p)); ax = 0 if vertical else 1
        both = np.concatenate([np.take(a, range(d, n), ax), np.take(b, range(0, d), ax)], ax) if 0 < d < n else (b if d >= n else a)
        return both if r < 1 else cv2.blur(both, (1, 2 * r + 1) if vertical else (2 * r + 1, 1), borderType=cv2.BORDER_REPLICATE)

    def still(self, s, t, head):
        g = s.frame(t) if s.kind == "opaque" else None; g = DARK if g is None else g
        if s.layout == "TAKE": return g
        if s.layout == "FULL": return self.overlay(s, t, head, 1) if s.kind == "overlay" else head
        return self.boxed(head, self.crop(s.layout), self.rect(s.layout), 1., g)

    def __call__(self, src, t):
        i = max([k for k, s in enumerate(self.secs) if s.start <= t + 1e-6], default=0); s = self.secs[i]; prev = self.secs[i - 1] if i else None; since = t - s.start
        for q in self.secs[:max(0, i - 1)]: q.close()
        take = bool(prev) and "TAKE" in (prev.layout, s.layout) and since < TAKE; morph = bool(prev) and not take and prev.layout != s.layout and since < MORPH
        whip = bool(prev) and not take and prev.layout == s.layout != "FULL" and since < WHIP; m = morph_ease(since / MORPH) if morph else 1.
        z, zx = self.zoom(t)
        if s.layout != "FULL" and not (take and prev.layout == "FULL"): keep = max(0., 1 - m) if morph and prev.layout == "FULL" else 0.; z = 1 + (z - 1) * keep; zx *= keep
        shift = min(max(zx * W, -(z - 1) * (W - FACE[0])), (z - 1) * FACE[0])      # never past the picture's own edge
        head = src if abs(z - 1) < 1e-4 else cv2.warpAffine(src, np.float32([[z, 0, (1 - z) * FACE[0] + shift], [0, z, (1 - z) * FACE[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if take: img = self.whip(self.still(prev, t, head), self.still(s, t, head), since / TAKE, True)
        elif s.layout == "TAKE": img = self.still(s, t, head)
        elif s.layout == "FULL" and not morph: img = head
        else:
            now = s.frame(t) if s.kind == "opaque" else None; was = prev.frame(t) if prev and prev.kind == "opaque" and (morph or whip) else None
            lerp = lambda p, q, u: tuple(a + (b - a) * u for a, b in zip(p, q)); l0 = prev.layout if morph else s.layout
            r = lerp(self.rect(l0), self.rect(s.layout), m); c = lerp(self.crop(l0), self.crop(s.layout), clamp(m)); w0, w1 = float(l0 != "FULL"), float(s.layout != "FULL"); box = clamp(w0 + (w1 - w0) * m)
            if now is not None and was is not None: under = self.whip(was, now, since / WHIP) if whip else cv2.addWeighted(now, clamp(m), was, 1 - clamp(m), 0)
            else: under = now if now is not None else was if was is not None else DARK
            img = head if box < .001 and r[2] >= W - 1 else self.boxed(head, c, r, box, under)
        if not take and prev and prev.kind == "overlay" and (morph or (since < .3 and prev.layout == s.layout == "FULL")): img = self.overlay(prev, t, img, max(0., 1 - m * 2.2) if morph else max(0., 1 - since / .3))
        if not take and s.kind == "overlay" and s.layout != "TAKE": img = self.overlay(s, t, img, clamp((m - .5) * 2) if morph else 1.)
        left = self.total - t
        return cv2.convertScaleAbs(img, alpha=max(0., left / .8)) if left < .8 else img


def mix(a, b, m):
    return cv2.add(cv2.multiply(a, 255 - m, scale=1 / 255), cv2.multiply(b, m, scale=1 / 255))


def render(a):
    """render <source> <edl.json> <out.mp4> <workdir> [audio | start:duration | 4k:start:duration]"""
    if len(a) < 4: raise SystemExit(render.__doc__)
    src, edl, out, work, extra = a[0], json.load(open(a[1])), a[2], a[3], a[4] if len(a) > 4 else ""
    segs = [(s[0], s[1], 0) for s in edl["segments"]]; plan = load(f"{work}/plan.json"); print("reading audio…"); mode, v = au.pick_mic(stereo(src)); print("mic channel:", {"left": "L", "right": "R"}.get(mode, "both"))
    x = au.master(au.assemble(segs, [v]), plan.get("sfx", []), False, .8); wav = f"{work}/edit_audio.wav"; au.write_wav(wav, x)
    if extra == "audio": print("audio written"); return
    n = sum(e - s for s, e, _ in segs); f0, f1 = 0, n
    if extra: p = [float(q) for q in extra.replace("4k:", "").split(":")]; f0 = min(n - 1, int(p[0] / F + .5)); f1 = min(n, f0 + max(1, int(p[1] / F + .5)))
    small = bool(extra) and not extra.startswith("4k:"); print("building timeline…"); comp = Compositor(plan, work, n * F)
    print(f"sections: {len(comp.secs)}\ntimeline: {len(segs)} cuts, {len(comp.zooms)} zoom events, {n * F:.1f}s", flush=True)
    part, at = [], 0                                                          # only the pieces of the cut the range needs
    for s, e, k in segs:
        lo, hi = max(f0, at), min(f1, at + e - s)
        if lo < hi: part.append((s + lo - at, s + hi - at, k))
        at += e - s
    enc = encoder(out, wav, f0 * F, (f1 - f0) * F, "bgr24", W, H, *((1920, 1080) if small else (W, H))); pr = Progress(f1 - f0)
    for k, f in enumerate(cut_frames([{**probe(src), "path": src}], part, "bgr24", W, H)): enc.write(comp(f, (f0 + k) * F)); pr(k + 1)
    for s in comp.secs: s.close()
    enc.close(); pr.done()
