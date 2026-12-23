"""The tall headline type: our own capitals for the big headline, drawn for the exact box they fill.

A stretched font goes blocky: its crossbars get fat as the row gets taller. Here uprights are 100 units, crossbars stay
BAR units at any height, sides are straight and counters are slits, so a row can be 130 or 400 px high and keep one colour.
line(text, x, y, w, h) -> SVG path data that fills the box exactly.  weight: SLIM for the headline, OPEN for a small line in front."""
S, BAR, GAP, SPACE = 100, 80, 20, 82
SLIM, OPEN = 40, 50


def shape(pts):
    """A closed outline. A point is (x, y) or (x, y, radius)."""
    P = [(p + (0,))[:3] for p in pts]; n = len(P); out = []
    for i, (x, y, r) in enumerate(P):
        ends = []
        for j in (i - 1, (i + 1) % n):
            dx, dy = P[j][0] - x, P[j][1] - y; d = (dx * dx + dy * dy) ** .5 or 1; k = min(r, d * (.5 if P[j][2] else 1)) / d; ends.append((x + dx * k, y + dy * k))
        out.append(((x, y), ends if r else None))
    return out


def glyph(c, T, C):
    """(width, [outlines]) of one character, T units high, counters C units wide. A second outline, drawn the other way round, is a hole."""
    b, w, R, r, q = BAR, 2 * S + C, 92, 72, C * .5; m = T / 2; X = S + C
    hole = lambda y0, y1, l=0: shape([(S, y0, l), (S, y1, l), (X, y1, q), (X, y0, q)])
    ring = lambda k: shape([(0, 0, k), (w, 0, k), (w, T, k), (0, T, k)])
    if c == " ": return SPACE, []
    if c == "A":
        w += 14; f = .23 * T; t = 30; L, Q = S - 1, w - S + 1; lo, hi = T - f, T - f - b
        return w, [shape([(t, 0), (w - t, 0), (w, T), (Q, T), (Q - 4, lo), (L + 4, lo), (L, T), (0, T)]), shape([(w / 2 - 3, b * 1.35), (L + 6, hi), (Q - 6, hi), (w / 2 + 3, b * 1.35)])]
    if c == "B":
        y = .485 * T; return w, [shape([(0, 0), (w - 4, 0, r), (w - 4, y, 46), (w - 17, y + 8), (w, y + 18, 46), (w, T, r), (0, T)]), hole(b, y - b / 2 + 4), hole(y + b / 2 + 4, T - b)]
    if c == "C": return w, [shape([(w, .49 * T - 19), (X, .49 * T - 19), (X, b, q), (S, b, q), (S, T - b, q), (X, T - b, q), (X, .49 * T + 19), (w, .49 * T + 19), (w, T, R), (0, T, R), (0, 0, R), (w, 0, R)])]
    if c == "G":
        g = .49 * T; e = S + C * .42; return w, [shape([(w, 0, R), (w, g - 19), (X, g - 19), (X, b, q), (S, b, q), (S, T - b, q), (X, T - b, q), (X, g + 19 + b * .8), (e, g + 19 + b * .8), (e, g + 19), (w, g + 19), (w, T), (w - 22, T), (w - 26, T - 24, 10), (w - 62, T, 40), (0, T, R), (0, 0, R)])]
    if c == "D": return w, [shape([(0, 0), (w, 0, r), (w, T, r), (0, T)]), hole(b, T - b)]
    if c in "EF":
        e = 166; y = .485 * T; k = [(0, 0), (e, 0), (e, b), (S, b), (S, y - b / 2), (e - 10, y - b / 2), (e - 10, y + b / 2), (S, y + b / 2)]
        return e, [shape(k + ([(S, T - b), (e, T - b), (e, T), (0, T)] if c == "E" else [(S, T), (0, T)]))]
    if c == "H": y = .49 * T; return w, [shape([(0, 0), (S, 0), (S, y - b / 2), (X, y - b / 2), (X, 0), (w, 0), (w, T), (X, T), (X, y + b / 2), (S, y + b / 2), (S, T), (0, T)])]
    if c == "I": return S, [shape([(0, 0), (S, 0), (S, T), (0, T)])]
    if c == "J": return w - 6, [shape([(X - 6, 0), (w - 6, 0), (w - 6, T, R), (0, T, R), (0, .66 * T), (S - 6, .66 * T), (S - 6, T - b, q), (X - 6, T - b, q)])]
    if c == "K": w += 14; return w, [shape([(0, 0), (S, 0), (S, .455 * T), (S + C * 1.12, 0), (w, 0), (w - 42, .49 * T), (w + 4, T), (w - 104, T), (S, .585 * T), (S, T), (0, T)])]
    if c == "L": return 158, [shape([(0, 0), (S, 0), (S, T - b), (158, T - b), (158, T), (0, T)])]
    if c == "M": w = 316 + C * .4; h = w / 2; return w, [shape([(0, 0), (S + 34, 0), (h, .66 * T), (w - S - 34, 0), (w, 0), (w, T), (w - S + 4, T), (w - S, .30 * T), (h + 38, T), (h - 38, T), (S, .30 * T), (S - 4, T), (0, T)])]
    if c == "N": return w, [shape([(0, 0), (S + 9, 0), (X + 2, .55 * T), (X, 0), (w, 0), (w, T), (X - 9, T), (S - 2, .44 * T), (S, T), (0, T)])]
    if c in "O0": return w, [ring(R), hole(b, T - b, q)]
    if c == "P": y = .655 * T; return w, [shape([(0, 0), (w, 0, r), (w, y, r), (S, y), (S, T), (0, T)]), hole(b, y - b)]
    if c == "Q": return w, [ring(R), hole(b, T - b, q), shape([(X - 6, T - b * 1.2), (X + 60, T - b * 1.2), (w + 22, T + 26), (w - 66, T + 26)])]
    if c == "R":
        y = .535 * T; return w, [shape([(0, 0), (w, 0, r), (w, y - 8, 44), (w - 15, y + 2), (w, y + 12, 34), (w + 2, T), (X, T), (X, y + b / 2, q), (S, y + b / 2), (S, T), (0, T)]), hole(b, y - b / 2)]
    if c in "S$":
        k = [shape([(X, .355 * T), (X, b, q), (S, b, q), (S, .385 * T, 60), (w, .51 * T, 100), (w, T, R), (0, T, R), (0, .625 * T), (S, .625 * T), (S, T - b, q), (X, T - b, q), (X, .605 * T, 60), (0, .48 * T, 100), (0, 0, R), (w, 0, R), (w, .355 * T)])]
        return w, k + ([shape([(w / 2 - 17, -46), (w / 2 + 17, -46), (w / 2 + 17, 10), (w / 2 - 17, 10)]), shape([(w / 2 - 17, T - 10), (w / 2 + 17, T - 10), (w / 2 + 17, T + 46), (w / 2 - 17, T + 46)])] if c == "$" else [])
    if c == "T": w = 196; return w, [shape([(0, 0), (w, 0), (w, b), (w / 2 + 50, b), (w / 2 + 50, T), (w / 2 - 50, T), (w / 2 - 50, b), (0, b)])]
    if c == "U": return w, [shape([(0, 0), (S, 0), (S, T - b, q), (X, T - b, q), (X, 0), (w, 0), (w, T, R), (0, T, R)])]
    if c == "V": w += 22; h = w / 2; return w, [shape([(0, 0), (S + 2, 0), (h, .72 * T), (w - S - 2, 0), (w, 0), (h + 64, T), (h - 64, T)])]
    if c == "W": w = 392 + C * .5; h = w / 2; return w, [shape([(0, 0), (S - 4, 0), (h - 84, .70 * T), (h - 46, 0), (h + 46, 0), (h + 84, .70 * T), (w - S + 4, 0), (w, 0), (w - 38, T), (h + 34, T), (h, .30 * T), (h - 34, T), (38, T)])]
    if c == "X": w += 22; h = w / 2; return w, [shape([(4, 0), (S + 6, 0), (h, .33 * T), (w - S - 6, 0), (w - 4, 0), (h + 62, .49 * T), (w, T), (w - S - 4, T), (h, .66 * T), (S + 4, T), (0, T), (h - 62, .49 * T)])]
    if c == "Y": w += 26; h = w / 2; return w, [shape([(0, 0), (S + 1, 0), (h, .44 * T), (w - S - 1, 0), (w, 0), (h + 50, .66 * T), (h + 50, T), (h - 50, T), (h - 50, .66 * T)])]
    if c == "Z": w = 214; return w, [shape([(0, 0), (w, 0), (w, b + 26), (S + 8, T - b), (w, T - b), (w, T), (0, T), (0, T - b - 26), (w - S - 8, b), (0, b)])]
    if c == "1": return 142, [shape([(42, 0), (142, 0), (142, T), (42, T), (42, b * 1.35), (0, b * 1.35), (0, b * .6), (30, b * .45, 14)])]
    if c == "2": return w, [shape([(0, .34 * T), (0, 0, R), (w, 0, R), (w, .43 * T, 60), (S + 4, T - b), (w, T - b), (w, T), (0, T), (0, T - b * 1.5), (X, .41 * T, 40), (X, b, q), (S, b, q), (S, .34 * T)])]
    if c == "3":
        y = .49 * T; return w, [shape([(0, .32 * T), (0, 0, R), (w, 0, R), (w, y - 6, 46), (w - 15, y), (w, y + 6, 46), (w, T, R), (0, T, R), (0, .68 * T), (S, .68 * T), (S, T - b, q), (X, T - b, q), (X, y + b / 2, q), (S - 14, y + b / 2), (S - 14, y - b / 2), (X, y - b / 2, q), (X, b, q), (S, b, q), (S, .32 * T)])]
    if c == "4": y = .66 * T; w += 6; return w + 18, [shape([(w - S - 72, 0), (w, 0), (w, y), (w + 18, y), (w + 18, y + b), (w, y + b), (w, T), (w - S, T), (w - S, y + b), (0, y + b), (0, y)]), shape([(w - S - 3, .22 * T), (S - 8, y), (w - S, y)])]
    if c == "5": y = .36 * T; return w, [shape([(0, 0), (w - 6, 0), (w - 6, b), (S, b), (S, y), (w, y, R), (w, T, R), (0, T, R), (0, .68 * T), (S, .68 * T), (S, T - b, q), (X, T - b, q), (X, y + b, q), (S, y + b, q), (S, .52 * T), (0, .52 * T)])]
    if c in "69":
        y = .39 * T; k = [[(w, 0, R), (w, .29 * T), (X, .29 * T), (X, b, q), (S, b, q), (S, y), (w, y, r), (w, T, R), (0, T, R), (0, 0, R)], [(S, y + b, q), (S, T - b, q), (X, T - b, q), (X, y + b, q)]]
        return w, [shape(o if c == "6" else [(w - p[0], T - p[1]) + tuple(p[2:]) for p in o]) for o in k]
    if c == "7": w = 210; return w, [shape([(0, 0), (w, 0), (w, b + 10), (S + 32, T), (24, T), (w - S - 2, b), (0, b)])]
    if c == "8": y = .485 * T; return w, [shape([(4, 0, r), (w - 4, 0, r), (w - 4, y, 46), (w - 16, y + 8), (w, y + 16, 46), (w, T, r), (0, T, r), (0, y + 16, 46), (16, y + 8), (4, y, 46)]), hole(b, y - b / 2 + 4, q), hole(y + b / 2 + 4, T - b, q)]
    if c in "'’‘": return 66, [shape([(0, 0), (66, 0), (52, min(.3 * T, 180)), (14, min(.3 * T, 180))])]
    if c == ".": return 92, [shape([(0, T - 92), (92, T - 92), (92, T), (0, T)])]
    if c == ",": return 92, [shape([(0, T - 92), (92, T - 92), (92, T), (44, T + 66), (6, T + 66), (30, T), (0, T)])]
    if c == "!": return S, [shape([(0, 0), (S, 0), (S - 12, T - 150), (12, T - 150)]), shape([(4, T - 92), (96, T - 92), (96, T), (4, T)])]
    if c == "?": return w, [shape([(0, .30 * T), (0, 0, R), (w, 0, R), (w, .43 * T, 60), (S + 48, .60 * T, 20), (S + 48, T - 140), (S - 48, T - 140), (S - 48, .56 * T, 30), (X, .38 * T, 40), (X, b, q), (S, b, q), (S, .30 * T)]), shape([(S - 46, T - 92), (S + 46, T - 92), (S + 46, T), (S - 46, T)])]
    if c in "-–": return 130, [shape([(0, m - b / 2), (130, m - b / 2), (130, m + b / 2), (0, m + b / 2)])]
    if c == "+": return 200, [shape([(60, m - 100), (140, m - 100), (140, m - 40), (200, m - 40), (200, m + 40), (140, m + 40), (140, m + 100), (60, m + 100), (60, m + 40), (0, m + 40), (0, m - 40), (60, m - 40)])]
    if c == "%":
        u, v, i, g = 150, .43 * T, 56, 116; o = lambda x, y: [shape([(x, y, 60), (x + u, y, 60), (x + u, y + v, 60), (x, y + v, 60)]), shape([(x + i, y + b * .8, 18), (x + i, y + v - b * .8, 18), (x + u - i, y + v - b * .8, 18), (x + u - i, y + b * .8, 18)])]
        return 2 * u + g, o(0, 0) + o(u + g, T - v) + [shape([(u + g + 8, 0), (u + g + 74, 0), (u - 8, T), (u - 74, T)])]
    raise SystemExit(f"STOP: the tall headline has no '{c}'. It has A-Z, 0-9 and . , ! ? ' - + $ %. Say it another way.")


KERN = {p: k for k, s in ((-24, "AV VA AY YA AW WA LV LY LT LW PA FA TA AT YO OY"), (-10, "TO OT RY RT RV KO OV VO AO OA")) for p in s.split()}


def units(text, C=SLIM):
    text = text.upper(); return sum(glyph(c, 700, C)[0] for c in text) + GAP * (len(text) - 1) + sum(KERN.get(text[i:i + 2], 0) for i in range(len(text)))


def line(text, x, y, w, h, C=SLIM):
    text = text.upper(); u = w / units(text, C); T = h / u; pos = 0; d = []
    for i, c in enumerate(text):
        gw, shapes = glyph(c, T, C); P = lambda p: f"{x + (pos + p[0]) * u:.1f} {y + p[1] * u:.1f}"
        for s in shapes:
            for k, (v, e) in enumerate(s):
                a = e[0] if e else v; d.append(("L" if k else "M") + P(a))
                if e: z = .60; c1, c2 = [(q[0] + (v[0] - q[0]) * z, q[1] + (v[1] - q[1]) * z) for q in e]; d.append(f"C{P(c1)} {P(c2)} {P(e[1])}")
            d.append("Z")
        pos += gw + GAP + KERN.get(text[i:i + 2], 0)
    return "".join(d)
