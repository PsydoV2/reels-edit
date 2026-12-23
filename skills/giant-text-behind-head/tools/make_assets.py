#!/usr/bin/env python3
"""Already run once; kept so the assets can be rebuilt. make_assets.py <Archivo-Variable.ttf>
Fonts: three fixed cuts of Archivo (OFL) under our own names, so widths can be measured exactly at build time. Two get deep notches.
Sounds: boom, buzz, lines, ring are made here from scratch (nothing licensed)."""
import os, sys, wave
import numpy as np
A = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "assets")


def notch(f, slit):
    """Redraw N K M W A Y V so the strokes bend together into one deep narrow slit. That is what gives the small line its look."""
    from array import array
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    gt, H = f["glyf"], float(f["OS/2"].sCapHeight); V2 = lambda *p: np.array(p, float); r = .15 * H
    on = lambda c: [V2(x, y) for (x, y), q in zip(*(lambda co, _, fl: (co, fl))(*gt[c].getCoordinates(gt))) if q & 1]
    def meet(p, d, q, e): k = np.linalg.solve(np.array([d, -e]).T, q - p); return p + d * k[0]
    def cut(a1, a2, b1, b2, tip, v=None, d=None):
        """Edge a1->a2 comes in, edge b2->b1 goes out; both run into a slit that ends at height tip (or x, for K)."""
        u, w = (a2 - a1) / np.linalg.norm(a2 - a1), (b2 - b1) / np.linalg.norm(b2 - b1); v = meet(a1, u, b1, w) if v is None else v
        d = (u + w) / np.linalg.norm(u + w) if d is None else d; n = V2(-d[1], d[0]); n = n * np.sign(np.dot(a1 - v, n)) * slit / 2
        end = v + d * ((tip - v[1]) / d[1] if abs(d[1]) > .5 else (tip - v[0]) / d[0]); out = []
        for side, p, e in ((n, a1, u), (-n, b1, w)):
            c = meet(p, e, v + side, d); k = min(r, np.linalg.norm(c - p) * .8); q = [(c - e * k, 1), (c, 0), (c + d * min(k, max(8, np.dot(end - c, d) * .85)), 1), (end + side, 1)]; out += q if side is n else q[::-1]
        return out
    P = lambda *z: [(q, 1) for q in z]; new = {}
    q = on("N"); L, s, H0, R = q[0][0], q[-1][0], q[1][1], max(z[0] for z in q); X = sorted(z[0] for z in q if z[1] == H0)[2]
    ta, tb = q[2], q[3]; lo = [z for z in q if z[1] == 0 and s < z[0] < R][0]; back = V2(L + R, H0) - tb
    new["N"] = [P(V2(L, 0), V2(L, H0), ta) + cut(ta, tb, V2(X, H0), V2(X, H0 / 2), .115 * H, d=V2(.16, -1) / 1.0127) + P(V2(X, H0), V2(R, H0), V2(R, 0), lo) + cut(lo, back, V2(s, 0), V2(s, H0 / 2), .885 * H, d=V2(-.16, 1) / 1.0127) + P(V2(s, 0))]
    q = on("K"); L, S, top, bot = q[0][0], q[2][0], (q[4], q[5]), (q[8], q[7]); v = V2(q[6][0], .505 * H); up, dn = q[5] - v, q[7] - v; ju, jd = .60 * H, .41 * H
    cu, cd = top[0] + up * ((ju - top[0][1]) / up[1]), bot[0] + dn * ((jd - bot[0][1]) / dn[1]); cu[0], cd[0] = max(cu[0], S + 14), max(cd[0], S + 14); e1, e2 = up / np.linalg.norm(up), dn / np.linalg.norm(dn)
    new["K"] = [P(V2(L, 0), V2(L, H0), V2(S, H0), V2(S, ju)) + [((S + cu[0]) / 2 * V2(1, 0) + V2(0, ju), 1), (cu, 0), (cu + e1 * r * .8, 1)] + P(top[0], top[1]) + cut(top[1], v, bot[1], v, S + .13 * H, v, V2(-1, 0)) + P(bot[1], bot[0]) + [(cd + e2 * r * .8, 1), (cd, 0), ((S + cd[0]) / 2 * V2(1, 0) + V2(0, jd), 1)] + P(V2(S, jd), V2(S, 0))]
    q = on("M"); L, R, s = q[0][0], max(z[0] for z in q), q[-1][0]; t = [z for z in q if z[1] == H0]; b = sorted([z for z in q if z[1] == 0], key=lambda z: z[0]); inner = [z for z in q if .45 * H < z[1] < .62 * H]; X = b[4][0]
    m1, m2 = [z for z in q if .28 * H < z[1] < .70 * H and t[1][0] < z[0] < t[2][0]][0], [z for z in q if .28 * H < z[1] < .70 * H and t[1][0] < z[0] < t[2][0]][-1]; dl = max((z for z in q if .4 * H < z[1] < .6 * H and z[0] < b[2][0]), key=lambda z: z[0]); dr = min((z for z in q if .4 * H < z[1] < .6 * H and z[0] > b[3][0]), key=lambda z: z[0])
    new["M"] = [P(V2(L, 0), V2(L, H0), t[1]) + cut(t[1], m1, t[2], m2, .125 * H) + P(t[2], V2(R, H0), V2(R, 0), V2(X, 0)) + cut(V2(X, 0), V2(X, H / 2), b[3], dr, .87 * H) + P(b[3], b[2]) + cut(b[2], dl, V2(s, 0), V2(s, H / 2), .87 * H) + P(V2(s, 0))]
    q = on("W"); t = sorted([z for z in q if z[1] == H0], key=lambda z: z[0]); b = sorted([z for z in q if z[1] == 0], key=lambda z: z[0]); g = [z for z in q if 0 < z[1] < H0]; yl = g[0][1]; low = sorted([z for z in g if abs(z[1] - yl) < 1], key=lambda z: z[0])
    new["W"] = [P(b[0], t[0], t[1]) + cut(t[1], low[0], t[2], low[1], .105 * H) + P(t[2], t[3]) + cut(t[3], low[2], t[4], low[3], .105 * H) + P(t[4], t[5], b[3], b[2]) + cut(b[2], q[-5], b[1], q[-2], .78 * H) + P(b[1])]
    q = on("A"); o, h = q[:8], q[8:]; new["A"] = [P(*o), P(h[0], h[1]) + cut(h[1], h[2], h[0], h[-1], .905 * H)]
    q = on("Y"); new["Y"] = [P(q[0], q[1], q[2], q[3]) + cut(q[3], q[4], q[6], q[5], .46 * H) + P(*q[6:])]
    q = on("V"); t = sorted([z for z in q if z[1] == H0], key=lambda z: z[0]); new["V"] = [P(q[0], t[0], t[1]) + cut(t[1], q[3], t[2], [z for z in q if .3 * H < z[1] < .6 * H][-1], .11 * H) + P(t[2], t[3], q[-1])]
    for c, shapes in new.items():
        g, z, ends = gt[c], [], []
        for k in shapes: z += k; ends.append(len(z) - 1)
        g.coordinates = GlyphCoordinates([(round(float(a[0])), round(float(a[1]))) for a, _ in z]); g.flags = array("B", [k for _, k in z]); g.endPtsOfContours = ends
        g.recalcBounds(gt)
    for t in ("fpgm", "prep", "cvt ", "gasp", "hdmx", "VDMX"):
        if t in f: del f[t]
    for c in gt.keys():
        if hasattr(gt[c], "program"): gt[c].removeHinting()


def fonts(src):
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    for name, wd, wg in (("EchoLead", 92, 700), ("EchoHeavy", 94, 860), ("EchoText", 98, 580)):
        f = instancer.instantiateVariableFont(TTFont(src), {"wdth": wd, "wght": wg})
        if name != "EchoText": notch(f, 21 if wg < 800 else 28); f["hmtx"]["space"] = (round(.29 * f["head"].unitsPerEm), 0)     # wide gaps between words, tight ones between letters
        f.save(f"{A}/fonts/{name}.ttf")


def sounds():
    sr = 48000; rng = np.random.default_rng(7)
    def put(n, x, peak):
        x = x / np.abs(x).max() * peak; k = int(.003 * sr); x[:k] *= np.linspace(0, 1, k); x[-k * 4:] *= np.linspace(1, 0, k * 4)
        w = wave.open(f"{A}/sfx/{n}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
    from scipy.signal import butter, sosfilt
    bp = lambda x, lo, hi: sosfilt(butter(4, [lo, hi], "band", fs=sr, output="sos"), x)
    t = np.arange(int(.95 * sr)) / sr                      # boom: a falling sub hit with a soft knock on top
    f = 34 + 62 * np.exp(-t * 16); put("boom", np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 4.6) + .12 * bp(rng.normal(size=len(t)), 300, 1800) * np.exp(-t * 55), .9)
    t = np.arange(int(.16 * sr)) / sr                      # buzz: a sign flickering on, three short bursts
    gate = ((t < .035) | ((t > .062) & (t < .085)) | (t > .112)).astype(float); put("buzz", (np.sign(np.sin(2 * np.pi * 120 * t)) * .35 + bp(rng.normal(size=len(t)), 2500, 9000)) * gate * np.exp(-t * 6), .6)
    t = np.arange(int(.22 * sr)) / sr                      # lines: a short sheet of static, peak at 0.07 s
    put("lines", bp(rng.normal(size=len(t)), 1800, 12000) * np.minimum(1, t / .07) ** 2 * np.exp(-np.maximum(0, t - .07) * 26), .6)
    t = np.arange(int(.62 * sr)) / sr                      # ring: a phone buzzing on a desk, two pulses
    gate = np.clip(np.minimum(np.minimum((t % .33) / .015, (.24 - (t % .33)) / .02), 1), 0, 1); put("ring", (np.sin(2 * np.pi * 158 * t) + .5 * np.sin(2 * np.pi * 316 * t) + .25 * np.sin(2 * np.pi * 790 * t)) * gate, .6)


if __name__ == "__main__":
    if len(sys.argv) > 1: fonts(sys.argv[1])
    sounds()
