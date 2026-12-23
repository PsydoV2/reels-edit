#!/usr/bin/env python3
"""build.py <project>: index.html from plan.json, assets/v/plate.json and engine/page.html.

Every picture is a pure function of time (render(t) in the page, driven by one GSAP proxy), so the film is changed by
editing plan.json and building again, never index.html. Run it once before mix.py and once after (the second run adds
the finished mix). plan.json, part by part, is in docs/style.md. null as an "out" means "to the end of the film".
"""
import html as H, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import burn  # noqa: E402

FR = 1001 / 30000
ICON = {
    "ticker": '<path d="M16 16l4.5 4.5"/><circle cx="11" cy="11" r="6.5"/>',
    "chip": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2.2 2.2 0 0 0 4 0"/>',
    "pill": '<path d="M4 12.5l4.5-4 3 2.5 3.5-3.5 5 5"/><path d="M4 18h16"/>',
}
SVG = '<svg viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</svg>'


def icon(k, px=30):
    return SVG % (px, px, "#fff", "2", ICON[k])


def letters(w):
    return "".join('<span class="lt" data-layout-allow-occlusion>%s</span>' % ("&nbsp;" if c == " " else H.escape(c)) for c in w)


def load(P):
    """plan.json with the frame numbers turned into seconds and the open ends closed."""
    pl = json.load(open(P + "/plan.json"))
    end = round(pl["frames"] * FR, 4)
    late = lambda v: 99 if v is None else v
    at = lambda d, k: d[k + "_frame"] * FR if k + "_frame" in d else d.get(k)
    ev = {"END": end, "open": pl.get("open"), "bars": pl.get("bars"), "graph": pl.get("graph"), "confetti": pl.get("confetti")}
    ev["LOCK"] = [["L%d" % (i + 1), l["small"], l["big"], l["t_small"], l["t_big"], late(l["out"]), "tr" if l.get("place") == "right" else "tl"] for i, l in enumerate(pl["lockups"])]
    ev["SIDE"] = [[s["text"], s["in"], late(s["out"])] for s in pl.get("side", [])]
    ev["CHIPS"] = [["c%d" % (i + 1), c["kind"], c["text"], c["in"], late(c["out"]), -1 if c.get("x") is None else c["x"], c["y"]] for i, c in enumerate(pl.get("chips", []))]
    ev["burns"] = pl.get("burns", [])
    ev["camera"] = [{"from": at(c, "from"), "to": end if at(c, "to") is None else at(c, "to"), "s0": c["s0"], "s1": c["s1"]} for c in pl["camera"]]
    if pl.get("card"):
        ev["card"] = dict(pl["card"], out=round(at(pl["card"], "out"), 4))
    return ev


def main(P):
    P = os.path.abspath(P)
    ev = load(P)
    face = json.load(open(P + "/assets/v/plate.json"))
    ev["BASE"] = round(face["face"][1] - 0.74 * face["face_w"]); ev["DY"] = round(face["face"][1] - 985)
    for l in ev["LOCK"]:
        assert l[5] > max(l[3], l[4]), "lockup '%s' leaves before it has landed" % l[2]
    imgs = (ev["open"]["images"] if ev["open"] else []) + ([ev["card"]["image"]] if ev.get("card") else [])
    for f in imgs:
        assert os.path.exists(P + "/assets/img/" + f), "missing picture assets/img/" + f

    cards = "\n    ".join('<div class="bc" id="bc%d" style="left:%dpx;top:%dpx"><img src="assets/img/%s"></div>' % (i, 46 + 344 * i, 270 if i == 1 else 330, f)
                          for i, f in enumerate(ev["open"]["images"])) if ev["open"] else ""
    locks = "\n    ".join('<div class="lock" id="%s" data-layout-allow-overlap><div class="big">%s</div><div class="sm">%s</div></div>' % (l[0], letters(l[2]), H.escape(l[1])) for l in ev["LOCK"])
    ok = '<b class="ok">%s</b>' % (SVG % (22, 22, "#111", "3.2", '<path d="M5 12.5l4.5 4.5L19 7.5"/>'))
    chips = "\n  ".join('<div class="chip %s" id="%s"><i class="ic">%s</i><span class="tx">%s</span>%s</div>' % (c[1], c[0], icon(c[1]), H.escape(c[2]), ok if c[1] == "pill" else "") for c in ev["CHIPS"])
    card = ""
    if ev.get("card"):
        c = ev["card"]
        note = ('<div id="note"><i class="ic">%s</i><div class="nt"><b>%s</b></div><em>%s</em></div>' % (icon("chip", 34), H.escape(c["note"]), H.escape(c.get("note_when", "now")))) if c.get("note") else '<div id="note" style="visibility:hidden"></div>'
        card = ('<div id="card"><img id="cardimg" src="assets/img/%s"><div id="cshade"></div>\n  %s\n  <div class="lock" id="LC" data-layout-allow-overlap><div class="big">%s</div>'
                '<div class="sm" id="LCs">%s</div><div class="sm" id="LCt">%s</div></div>\n</div>' % (c["image"], note, letters(c["big"]), H.escape(c["after"]), H.escape(c["before"])))
    tags, fades, seen = [], [], set()
    for i, b in enumerate(ev["burns"]):
        assert b["clip"] not in seen, "burn %s is used twice; add another clip to assets/burns" % b["clip"]
        seen.add(b["clip"])
        assert os.path.exists("%s/assets/burns/%s.mp4" % (P, b["clip"])), "missing assets/burns/%s.mp4" % b["clip"]
        tag, js, _ = burn.cut(b["clip"], b["frame"], "b%d" % (i + 1))
        tags.append(tag); fades.append("burnFade('b%d',%d*FR+%s)" % (i + 1, b["frame"], js.rsplit(",", 1)[1].strip(" );")))
    aud = ('<audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="%s" data-track-index="20" data-volume="1"></audio>' % ev["END"]) if os.path.exists(P + "/assets/audio/mix.wav") else ""

    h = open(os.path.join(HERE, "..", "engine", "page.html"), encoding="utf-8").read()
    for k, v in {"__END__": str(ev["END"]), "__EV__": json.dumps(ev).replace("</", "<\\/"), "__CARDS__": cards, "__LOCKS__": locks, "__SIDE__": "", "__CHIPS__": chips, "__CARD__": card,
                 "__BURNS__": "\n".join(tags), "__FADES__": "const BF=[%s];" % ",".join(fades), "__AUD__": aud}.items():
        h = h.replace(k, v)
    open(P + "/index.html", "w", encoding="utf-8").write(h)
    print("index.html: %.3f s, %d lockups, %d burns%s" % (ev["END"], len(ev["LOCK"]), len(tags), "" if aud else " (no sound yet: run mix.py, then build.py again)"))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    main(sys.argv[1])
