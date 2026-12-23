"""Floating mode: separate pieces over the speaker's full shot, plus film burns and motion punches on the cuts.

No paper, no board, no window chrome. Each scene is a handful of pieces (a chat bubble, a result card, a column, a
dialog, a tile) that float over the wall above the speaker's head, each with its own shadow. They rise in out of soft
focus one by one (UIK.cine) and leave the same way, and the scene's layer drifts a few px while it's up.

    from floatkit import Float, punches, transitions, bookends
    fx = Float(r, ui)                                   # adds the CSS, turns on UIK.cine
    fx.scene("s2", html, a, b)                          # a layer of pieces, up from a to b (drifts while up)
    fx.ins(["#s2_in", "#s2_ub"], a)                     # staggered soft-focus rise
    fx.outs(["#s2_in", "#s2_ub"], b - 0.18)             # staggered soft-focus fall
    punches(r, C, skip=[C[3]])                          # every other cut hides in a quick 8% punch
    transitions(r, ui, burns=[(C[3], "burn-44")])       # a film burn (+ whoosh) on a section change
    bookends(r, ui)                                     # a burn into frame one and out of the last frame
    ...
    fl.build(check=False); fx.build()                   # the layer goes over the video, under the captions

Pieces: give each one class "fc" (white card, radius 24, the floating shadow) or "fc cr" (cream), position it
absolutely in screen px, and keep it inside x 100-980, y 280-625 when the captions sit just above the head (caption
bottom at y 712): a one-line caption's top is ~y 644 and the layer drifts 9 px. Use `<div class="frow">` for a row of
pieces that size to their content (a pill, chips). A cursor (ui.cursor) must live in the same scene layer as its targets.
Prefix the reel's own CSS classes so they don't clash with the kit: reelkit, paperkit and uikit already style .cap .ck
.ck2 .cm .hd .mono .ok .pill .s .tk .tx .big .fs .lt .bub .cl .fl .ft .ic .sp and more. Dim nothing: a cream card at 50%
opacity over a dark wall reads as grey glass. To point at one piece, scale it up a little with an accent edge and step
the others back to ~0.965.

Film burns: use them sparingly, about 4 in a 60-75 s reel, on the turns in the story, never on every cut. Every other
jump cut hides in a motion punch (`punches`). `transitions` adds a whoosh whose peak lands on each burn's cut, at -14 dB:
the UI ticks and pops at -35..-41 are near-silent on a phone, so a transition at those levels is never heard.
"""
import json

FLOAT_CSS = """
#pzpaper,#flwfade,.flwlink,#flw{display:none}
.fly{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none}
.flyS{position:absolute;left:0;top:0;width:1080px;height:1920px}
.fc{position:absolute;background:#fff;border-radius:24px;color:#1F1E1C;font-family:"Inter",sans-serif;
  box-shadow:0 40px 70px -28px rgba(0,0,0,.72),0 14px 30px -14px rgba(0,0,0,.45),0 0 0 1px rgba(0,0,0,.05)}
.fc.cr{background:#FAF9F5}
.frow{position:absolute;display:flex;gap:14px;align-items:center}
.frow>.fc{position:relative}
"""
SHADOW = "0 40px 70px -28px rgba(0,0,0,.72),0 14px 30px -14px rgba(0,0,0,.45),0 0 0 1px rgba(0,0,0,.05)"
# where each whoosh in reels-shared/kit/sfx is loudest (s from the file's start), so its peak lands on the cut. If you
# swap in your own files, measure them again.
PEAK = {"whoosh-1": 0.38, "whoosh-2": 0.46, "whoosh_soft": 0.34, "swish-1": 0.20, "riser-1": 0.84, "riser-2": 0.80}


class Float:
    def __init__(self, r, ui, cine=True):
        self.r, self.ui, self.scn = r, ui, []
        r.css.append(FLOAT_CSS)
        if cine:
            ui.cine()

    def scene(self, sid, html, a, b, amt=9):
        """one scene's pieces in their own layer, drifting up `amt`..-`amt` px from a to b so the pieces float"""
        self.scn.append(f'<div class="flyS" id="{sid}">{html}</div>')
        self.ui.js(f'tl.set("#{sid}", {{y: {amt}}}, 0); tl.fromTo("#{sid}", {{y: {amt}}}, {{y: {-amt}, duration: {max(0.5, b - a):.3f}, '
                   f'ease: "sine.inOut", immediateRender: false}}, {max(0.0, a):.3f});')

    def ins(self, els, t, st=0.06, y=34):
        for k, e in enumerate(els):
            self.ui.js(f'UIK.show("{e}", {t + k * st:.3f}, {{x: 0, y: {y}}});')

    def outs(self, els, t, st=0.03):
        for k, e in enumerate(els):
            self.ui.js(f'UIK.off("{e}", {t + k * st:.3f});')

    def build(self):
        """call after fl.build(): the layer goes over the video and under the captions"""
        self.r.over.insert(0, '<div class="fly">' + "".join(self.scn) + '</div>')


def punches(r, cuts, skip=(), amount=0.08, d=0.5, x=-0.012, lead=0.14, ease=(.45, 0, .2, 1)):
    """a motion punch on each cut (not in skip), alternating in and out: an 8% move that starts `lead` s before the cut,
    so the jump lands inside the motion. It is the same move as the pieces rising in at that cut (they start 0.12 s before
    it and settle ~0.5 s later), on a curve with no overshoot: the engine's default zoom curve overshoots, and a 0.3 s punch
    on it snaps while the rest is still moving."""
    on = False
    for c in cuts:
        if any(abs(c - k) < 0.01 for k in skip):
            continue
        on = not on
        r.zoom(round(c - lead, 3), 1 + amount if on else 1.0, d, x if on else 0.0, ease=list(ease))


def transitions(r, ui, burns=(), leaks=(), burn_sfx="whoosh-1", leak_sfx="whoosh-2", burn_gain=-14, leak_gain=-19,
                tail=0.25):
    """burns: [(cut time, clip name), ...] -> film burn clips (ui.burn_clip, peak on the cut, under the captions), each
    with a whoosh whose peak lands on the cut. A (cut time, (x, y)) pair draws a burn in code instead (ui.burn).
    leaks: [(cut time, side), ...] drawn light leaks. tail: each clip fades out over its last `tail` s, so a clip that
    stops on a frame with some red left in it doesn't drop its tint in one frame."""
    for k, (t, what) in enumerate(burns):
        if isinstance(what, str):
            t0, t1 = ui.burn_clip(t, what)
            if tail:
                assert 'class="uibc"' in r.over[-1]
                bid = f"fkburn{k}"
                r.over[-1] = r.over[-1].replace('<div class="uibc"', f'<div class="uibc" id="{bid}"', 1)
                s = max(t1 - tail, t + 0.1)          # never dim the white peak on the cut
                ui.js(f'tl.fromTo("#{bid}", {{opacity: 1}}, {{opacity: 0, duration: {t1 - s:.3f}, ease: "none", '
                      f'immediateRender: false}}, {s:.3f});')
        else:
            ui.burn(t, side=what, seed=k * 3 + 1)
        if burn_sfx:
            r.sfx(round(t - PEAK.get(burn_sfx, 0.3), 3), burn_sfx, burn_gain)
    for k, (t, sd) in enumerate(leaks):
        ui.leak(t, d=0.8, side=sd, seed=k * 5 + 2)
        if leak_sfx:
            r.sfx(round(t - PEAK.get(leak_sfx, 0.3), 3), leak_sfx, leak_gain)


def bookends(r, ui, start="burn-20", end="burn-37", in_sfx="swish-1", out_sfx="whoosh-1", in_gain=-17, out_gain=-14,
             tail=0.22):
    """A burn into the reel and a burn out of it. Call after the scenes (with transitions()).
    In: the clip plays from its peak, so frame one is the blowout and it clears into the hook within ~0.4 s (a short
    clip keeps the hook readable).
    Out: the last shot builds into a burn whose white peak is the reel's last frame, with a whoosh peaking there."""
    t0, t1 = ui.burn_clip(0.0, start)
    assert 'class="uibc"' in r.over[-1]
    r.over[-1] = r.over[-1].replace('<div class="uibc"', '<div class="uibc" id="fkbook_in"', 1)
    s = max(t1 - tail, 0.1)
    ui.js(f'tl.fromTo("#fkbook_in", {{opacity: 1}}, {{opacity: 0, duration: {t1 - s:.3f}, ease: "none", immediateRender: false}}, {s:.3f});')
    if in_sfx:
        r.sfx(0.0, in_sfx, in_gain)
    tp = round(r.D - 1 / 29.97, 3)
    ui.burn_clip(tp, end)
    if out_sfx:
        r.sfx(round(tp - PEAK.get(out_sfx, 0.3), 3), out_sfx, out_gain)
    return tp
