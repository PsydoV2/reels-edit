"""fxkit: entrances, shared cards and the comment CTA for board reels.

Plain white cards that only rise in are not much of a graphic. Give each one its own entrance (flip, deal, drop,
stamp, iris, wipe, bloom, draw), and picture what is being said instead of repeating one card.

    from fxkit import FXKit
    K = FXKit(r, ui, bd)              # after PaperReel, UI, Flow and Board
    K.fx("deal", "#s1_card", t, x=260, y=120, rot=12)
    K.count("#s1_n", 0, 38000, t0, t1)
    t = K.A("free", 0.57)             # the onset of the word "free" nearest 0.57 s
    K.cta(C[-1], word="GUIDE", url="example.com/guide", t_word=..., t_word_end=..., t_send=...)

Scene coordinates are the board's scene px (a 1080 x 1200 box): keep content in x 60-1020, y 250-700. K.R is the framing
rect that shows all of it under the split view.
"""
import json
import re

from uikit import E, ico

OR = "#D97757"
GR = "#2F8F5B"
RED = "#C2412D"
INK = "#1F1E1C"

FX_JS = """
const FX = (() => {
  const land = AE.ease("kit.land"), heavy = AE.ease("kit.heavy");
  const sp = (r, d) => AE.spring({ response: r, damping: d });
  function on(sel, t) { tl.set(sel, {opacity: 0}, 0); tl.fromTo(sel, {opacity: 0}, {opacity: 1, duration: .06, ease: "none", immediateRender: false}, t); }
  // flips in on its own axis: y like a book cover opening from its spine, x like a scoreboard flap
  function flip(sel, t, o = {}) {
    const ax = o.axis === "x" ? "rotationX" : "rotationY", s = sp(o.r ?? .5, o.damp ?? .7);
    on(sel, t);
    tl.set(sel, {transformPerspective: o.persp ?? 1400, transformOrigin: o.origin ?? "50% 50%"}, 0);
    tl.fromTo(sel, {[ax]: o.from ?? -100}, {[ax]: 0, duration: s.duration, ease: s.ease, immediateRender: false}, t);
  }
  // dealt like a card: flies in from (x, y) turning, lands with a small overshoot
  function deal(sel, t, o = {}) {
    on(sel, t);
    const s = sp(o.r ?? .48, o.damp ?? .7);
    tl.fromTo(sel, {x: o.x ?? 0, y: o.y ?? 380, rotation: o.rot ?? -12, scale: o.s ?? 1.06},
                   {x: 0, y: 0, rotation: o.to ?? 0, scale: 1, duration: s.duration, ease: s.ease, immediateRender: false}, t);
  }
  function drop(sel, t, o = {}) { deal(sel, t, {x: o.x ?? 0, y: o.y ?? -300, rot: o.rot ?? 7, s: 1, r: .5, damp: .6, to: o.to ?? 0}); }
  // a rubber stamp: comes down big and tilted, hits, settles
  function stamp(sel, t, o = {}) {
    const r0 = o.rot ?? -9;
    on(sel, t);
    tl.fromTo(sel, {scale: o.s ?? 2.3, rotation: r0 - 12}, {scale: .93, rotation: r0, duration: .15, ease: "power3.in", immediateRender: false}, t);
    tl.fromTo(sel, {scale: .93}, {scale: 1, duration: .25, ease: land, immediateRender: false}, t + .15);
  }
  // revealed through a circle that grows from (cx, cy), in the element's own px
  function iris(sel, t, o = {}) {
    const d = o.d ?? .7, a = `circle(0px at ${o.cx}px ${o.cy}px)`, b = `circle(${o.r ?? 1200}px at ${o.cx}px ${o.cy}px)`;
    tl.set(sel, {clipPath: a}, 0);
    tl.fromTo(sel, {clipPath: a}, {clipPath: b, duration: d, ease: heavy, immediateRender: false}, t);
  }
  // wiped on from one side
  function wipe(sel, t, o = {}) {
    const d = o.d ?? .45, a = {left: "inset(0% 100% 0% 0%)", right: "inset(0% 0% 0% 100%)", up: "inset(100% 0% 0% 0%)", down: "inset(0% 0% 100% 0%)"}[o.dir ?? "left"];
    on(sel, t);
    tl.set(sel, {clipPath: a}, 0);
    tl.fromTo(sel, {clipPath: a}, {clipPath: "inset(0% 0% 0% 0%)", duration: d, ease: land, immediateRender: false}, t);
  }
  // a quick pulse (something just happened to it)
  function bump(sel, t, o = {}) { tl.fromTo(sel, {scale: o.s ?? 1.12}, {scale: 1, duration: .38, ease: land, immediateRender: false}, t); }
  // grows from nothing on a spring (dots, badges, tiles)
  function bloom(sel, t, o = {}) {
    const s = sp(o.r ?? .4, o.damp ?? .62);
    on(sel, t);
    tl.fromTo(sel, {scale: 0}, {scale: 1, duration: s.duration, ease: s.ease, immediateRender: false}, t);
  }
  // fades down (a thing set aside)
  function dim(sel, t, o = {}) { tl.fromTo(sel, {opacity: 1}, {opacity: o.to ?? .22, duration: o.d ?? .3, ease: "power1.out", immediateRender: false}, t); }
  // leaves: drops away and fades (make room for the next thing in the same spot)
  function away(sel, t, o = {}) { tl.to(sel, {opacity: 0, y: o.y ?? 30, scale: o.s ?? 1, duration: o.d ?? .18, ease: "power2.in"}, t); }
  // a card turns over: front (a) away on X, back (b) in
  function turn(a, b, t, o = {}) {
    const ax = o.axis === "y" ? "rotationY" : "rotationX";
    tl.set([a, b], {transformPerspective: 1400, transformOrigin: "50% 50%"}, 0);
    tl.fromTo(a, {[ax]: 0}, {[ax]: 90, duration: .16, ease: "power2.in", immediateRender: false}, t - .16);
    tl.set(a, {opacity: 0}, t);
    tl.set(b, {opacity: 0}, 0); tl.set(b, {opacity: 1}, t);
    tl.fromTo(b, {[ax]: -90}, {[ax]: 0, duration: .4, ease: land, immediateRender: false}, t);
  }
  return { on, flip, deal, drop, stamp, iris, wipe, bump, bloom, dim, away, turn };
})();
"""

CSS = f"""
.bc{{position:absolute;background:#fff;border-radius:24px;color:{INK};font-family:"Inter",sans-serif;box-shadow:0 22px 44px -28px rgba(0,0,0,.38),0 0 0 1.5px #E6E1D6}}
.bc.cr{{background:#FAF9F5}}
.bc.dk{{background:#1F1E1C;color:#F2EFE8;box-shadow:0 26px 48px -26px rgba(0,0,0,.6)}}
.anc{{position:absolute;width:0;height:0}}
.anc>.ac{{position:absolute;left:0;top:0;transform:translate(-50%,-50%)}}
.ahsvg{{position:absolute;left:0;top:0;width:1080px;height:1200px;overflow:visible}}
.picd{{overflow:hidden}}
.picd img{{width:100%;height:100%;object-fit:cover;display:block}}
.rpn{{font-size:31px;font-weight:700;letter-spacing:-.01em;color:#1F2328;white-space:nowrap}}
.rps{{display:flex;align-items:center;gap:8px;font-size:20px;color:#59636E;margin-top:6px;white-space:nowrap}}
.fstamp{{position:absolute;width:210px;height:96px}}
.fstamp>div{{position:absolute;inset:0;border:6px solid __ACC__;border-radius:18px;background:#fff;color:__ACC__;font-weight:800;font-size:50px;letter-spacing:.06em;
  display:flex;align-items:center;justify-content:center;box-shadow:0 22px 40px -22px rgba(0,0,0,.45);font-family:"Inter",sans-serif}}
.hbc{{position:absolute;width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:38px;display:flex;flex-direction:column;align-items:center;justify-content:center;
  gap:6px;font-weight:800;font-size:23px;letter-spacing:-.01em}}
.rth{{height:62px;padding:0 22px;display:flex;align-items:center;gap:12px;font-size:21px;font-weight:600;color:#6B6860;white-space:nowrap}}
.mn2{{font-family:"JetBrains Mono",monospace;font-weight:600}}
.pch{{height:44px;padding:0 14px;border-radius:12px;background:#FBEEE8;color:#B5532F;font-size:20px;font-weight:800;display:flex;align-items:center;white-space:nowrap}}
.qlb{{font-size:17px;font-weight:700;color:#8C897F;white-space:nowrap}}
.big{{font-size:54px;font-weight:800;letter-spacing:-.035em;line-height:1;white-space:nowrap;display:flex;align-items:baseline;gap:14px}}
.big small{{font-size:24px;font-weight:700;color:#6B6860;letter-spacing:-.01em}}
.simc{{height:40px;padding:0 14px;border-radius:11px;background:#EFECE4;color:#6B6860;font-size:18px;font-weight:700;display:flex;align-items:center;gap:8px;white-space:nowrap}}
.tile{{position:absolute;width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:36px;background:#fff;display:flex;align-items:center;justify-content:center;
  box-shadow:0 22px 40px -24px rgba(0,0,0,.45),0 0 0 1.5px #E6E1D6}}
.lbl{{position:absolute;transform:translateX(-50%);font-family:"Inter",sans-serif;font-size:22px;font-weight:800;color:{INK};white-space:nowrap;letter-spacing:-.01em}}
.cpb{{position:absolute;right:16px;top:50%;margin-top:-21px;height:42px;padding:0 14px;border-radius:9px;background:#fff;box-shadow:0 0 0 1.5px #D1D9E0;display:flex;align-items:center;gap:7px;
  font-family:"Inter",sans-serif;font-size:16px;font-weight:600;color:#3D444D;overflow:hidden}}
.cpb .dn{{position:absolute;inset:0;background:{GR};color:#fff;display:flex;align-items:center;justify-content:center;gap:6px;opacity:0}}
.trm{{background:#1F1E1C;color:#F2EFE8;padding:16px 26px}}
.trm .tmh{{display:flex;align-items:center;gap:12px;font-size:22px;font-weight:700;padding-bottom:10px;border-bottom:1.5px solid #3A3833;margin-bottom:8px}}
.tml{{display:flex;align-items:center;gap:12px;height:50px;font-family:"JetBrains Mono",monospace;font-size:21px;white-space:nowrap}}
.tml b{{color:{OR};font-weight:700}}
.tml i{{font-style:normal;color:#A8A397}}
.cmb{{display:flex;align-items:center;gap:18px;padding:0 30px 0 18px;border-radius:48px}}
.cmb .cav{{width:60px;height:60px;border-radius:50%;background:#C9CED6;display:flex;align-items:center;justify-content:center;flex:none}}
.cmb .cmt{{position:relative;flex:1;font-size:36px;font-weight:700;letter-spacing:.03em;color:#14161A;height:48px;display:flex;align-items:center}}
.cmb .cph{{position:absolute;left:0;font-weight:500;letter-spacing:0;color:#8A909A;font-size:30px}}
.cmb .cpo{{font-size:28px;font-weight:700;color:#B6D9F6}}
.dmc{{padding:22px 26px}}
.dmc .dmh{{display:flex;align-items:center;gap:16px}}
.dmc .nm{{font-weight:700;font-size:24px;display:flex;align-items:center;gap:9px;white-space:nowrap}}
.dmc .ms{{font-size:22px;color:#4A4A4A;margin-top:3px;white-space:nowrap}}
.dmc .dnow{{margin-left:auto;font-size:19px;color:#8A909A;align-self:flex-start;margin-top:6px}}
.lnk{{display:flex;align-items:center;gap:14px;height:76px;margin-top:20px;padding:0 20px;border-radius:16px;background:#F3F4F6;box-shadow:0 0 0 1.5px #E4E7EC;
  font-family:"JetBrains Mono",monospace;font-size:21px;font-weight:600;color:#1F2328;white-space:nowrap}}
"""

CHK = lambda s=16, c="#fff", w=3.2: f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
XX = lambda s=16, c="#fff", w=3.2: f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"><path d="M7 7l10 10M17 7L7 17"/></svg>'
STAR = lambda s=24, c="#E3A72F": f'<svg width="{s}" height="{s}" viewBox="0 0 24 24"><path fill="{c}" d="M12 2.6l2.85 5.9 6.5.85-4.75 4.5 1.2 6.45L12 17.2l-5.8 3.1 1.2-6.45-4.75-4.5 6.5-.85z"/></svg>'
COPY = lambda s=18, c="#59636E": f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h8"/></svg>'
PERSON = '<svg width="34" height="34" viewBox="0 0 24 24" fill="#fff"><circle cx="12" cy="9" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7z"/></svg>'


class FXKit:
    R = (40, 236, 1000, 464)        # every scene's framing (scene px): content in x 60-1020, y 250-700

    def __init__(self, r, ui, bd=None):
        self.r, self.ui, self.bd = r, ui, bd
        self.J = ui.js
        self.J(FX_JS)
        r.css.append(CSS)

    # ---- sound
    def tick(self, t, g=-37): self.r.sfx(t, "tick", g)
    def pop(self, t, g=-35): self.r.sfx(t, "pop", g)
    def ding(self, t, g=-36): self.r.sfx(t, "ding", g)
    def thud(self, t, g=-37): self.r.sfx(t, "impact", g)
    def swish(self, t, g=-40): self.r.sfx(t, "swish", g)

    # ---- timing: the onset of `word` nearest `near` (asserts it's within 0.6 s)
    def A(self, word, near):
        nrm = lambda w: re.sub(r"[^a-z0-9%$']", "", w.lower())
        c = [w["s"] for w in self.r.W if nrm(w["w"]) == nrm(word)]
        assert c, (word, near)
        best = min(c, key=lambda s: abs(s - near))
        assert abs(best - near) < 0.6, (word, near, best)
        return best

    # ---- animation helpers
    def fx(self, name, sel, t, **o): self.J(f'FX.{name}("{sel}", {t:.3f}, {json.dumps(o)});')
    def turn(self, a, b, t, **o): self.J(f'FX.turn("{a}", "{b}", {t:.3f}, {json.dumps(o)});')
    def count(self, sel, a, b, t0, t1, **o): self.J(f'UIK.count("{sel}", {a}, {b}, {t0:.3f}, {t1:.3f}, {json.dumps(o)});')
    def setat(self, sel, t, to, frm): self.J(f'UIK.setAt("{sel}", {t:.3f}, {to}, {frm});')
    def typ(self, sel, text, t0, t1): self.J(f'UIK.type("{sel}", {json.dumps(text)}, {t0:.3f}, {t1:.3f});')
    def draw(self, sel, t, d=0.45): self.J(f'UIK.draw("{sel}", {t:.3f}, {d});')
    def show_at(self, sel, t): self.J(f'tl.set("{sel}", {{opacity: 0}}, 0); tl.set("{sel}", {{opacity: 1}}, {t:.3f});')

    @staticmethod
    def ac(x, y, inner_id, cls, inner, style=""):
        """An element centred on (x, y): the outer centres it, the inner (id) is free to animate."""
        return f'<div class="anc" style="left:{x}px;top:{y}px"><div class="ac"><div class="{cls}" id="{inner_id}" style="{style}">{inner}</div></div></div>'

    @staticmethod
    def fit(x, y, w, h):
        """A camera rect around (x, y, w, h) at the shape of the split view with the head breakout."""
        a = 880 / 370
        W, H = max(w, h * a), max(h, w / a)
        return (round(x + w / 2 - W / 2), round(y + h / 2 - H / 2), round(W), round(H))

    @staticmethod
    def lean(cy):
        return (83, round(cy - 219), 914, 438)

    # ---- frame one: the repo card is there, FREE stamps on "free", a line draws to the Claude tile on "turns"
    def repo_hook(self, pfx, logo_svg, owner, name, stars, claude_mark, tile_y=602, card_y=300):
        """a hook for a free GitHub repo: the repo card, a FREE stamp, a line and a Claude tile (ids <pfx>_rp/_free/_ln/_c).
        stars: the repo's real count, as text."""
        return (f'<div class="bc" id="{pfx}_rp" style="left:160px;top:{card_y}px;width:760px;height:150px;padding:0 34px;display:flex;align-items:center;gap:26px">'
                f'{logo_svg("github", 74)}<div><div class="rpn" style="font-size:36px"><span style="font-weight:500;color:#59636E">{owner} /</span> {name}</div>'
                f'<div class="rps" style="font-size:24px;margin-top:8px">{STAR(24)}{stars} stars<span style="color:#C3C8CE">·</span>Public</div></div></div>'
                f'<div class="fstamp" id="{pfx}_free" style="left:844px;top:{card_y - 38}px"><div>FREE</div></div>'
                f'<svg class="ahsvg"><path id="{pfx}_ln" d="M470,{card_y + 152} C470,{card_y + 200} 540,{tile_y - 126} 540,{tile_y - 78}" pathLength="1" stroke="{OR}" '
                f'stroke-width="5" stroke-linecap="round" fill="none"/></svg>'
                f'<div class="bc cr hbc" id="{pfx}_c" style="left:540px;top:{tile_y}px">{claude_mark(62)}<span>Claude</span></div>')

    def repo_hook_anim(self, pfx, t_free, t_turns, t_claude):
        self.fx("stamp", f"#{pfx}_free", t_free - 0.05, rot=-9); self.thud(t_free + 0.08, -36)
        self.draw(f"#{pfx}_ln", t_turns - 0.02, 0.45)
        self.fx("flip", f"#{pfx}_c", t_claude - 0.08, axis="y", **{"from": -110}); self.pop(t_claude - 0.05)

    # ---- the comment CTA: the comment bar deals in, the keyword types, Post turns blue, the DM flips in with the link
    def cta(self, t0, word, url, t_word, t_word_end, t_send, message="Here\u2019s the link", logo="link", pfx="sc"):
        """The DM comes from ui.IG_PROFILE. logo: a logo name from the library, or "link" for a plain link icon."""
        lg = self.r.logo_svg
        mark = ico("link", 32, "#1F2328", 2.2) if logo == "link" else lg(logo, 34)
        try:
            ig = lg("instagram", 22)
        except SystemExit:                    # no logo in the library yet (fetch_logo.py instagram)
            ig = ico("dm", 22, "#8A909A", 2)
        html = (f'<div class="bc cmb" id="{pfx}_cb" style="left:60px;top:304px;width:960px;height:96px"><span class="cav">{PERSON}</span>'
                f'<span class="cmt"><span class="cph" id="{pfx}_ph">Add a comment&#8230;</span><span id="{pfx}_t"></span></span><span class="cpo" id="{pfx}_po">Post</span></div>'
                f'<div class="bc dmc" id="{pfx}_dm" style="left:60px;top:418px;width:960px;height:242px"><div class="dmh">{self.ui.avatar(64)}'
                f'<div><div class="nm">{E(self.ui.IG_PROFILE["name"])}{ig}</div><div class="ms">{E(message)}</div></div><span class="dnow">now</span></div>'
                f'<div class="lnk" id="{pfx}_ln">{mark}{E(url)}</div></div>')
        i = self.bd.scene(t0, html, rect=self.R)
        self.fx("deal", f"#{pfx}_cb", t0 + 0.1, x=0, y=240, rot=0, s=1.0)
        self.setat(f"#{pfx}_ph", t_word - 0.02, "{opacity: 0}", "{opacity: 1}")
        self.typ(f"#{pfx}_t", word, t_word - 0.02, t_word_end + 0.3)
        self.setat(f"#{pfx}_po", t_word_end + 0.36, "{color: '#0095F6'}", "{color: '#B6D9F6'}"); self.tick(t_word_end + 0.42, -38)
        self.fx("flip", f"#{pfx}_dm", t_send - 0.08, axis="x", origin="50% 0%", **{"from": -90}); self.pop(t_send - 0.04, -36)
        self.fx("wipe", f"#{pfx}_ln", t_send + 0.26, d=0.35); self.tick(t_send + 0.26, -39)
        self.setat(f"#{pfx}_ln", t_send + 0.62, "{boxShadow: '0 0 0 3px __ACC__'}", "{boxShadow: '0 0 0 1.5px #E4E7EC'}"); self.ding(t_send + 0.62, -37)
        return i
