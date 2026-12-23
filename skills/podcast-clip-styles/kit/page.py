"""kit/page.py: writes a film's index.html. A project's film.py describes the film with it, in order:

    f = Film(__file__)                       # reads project.json (fps, size, length) next to it
    f.css(''' the look: colours, type, and the CSS of every drawn thing ''')
    f.scene("A", html)                       # no ground: the speaker's footage shows through
    f.move(1.72, "right")                    # the camera slides to the next scene, fastest at 1.72 s
    f.scene("B", html, ground="ledger")      # a painted ground (look.json, clip.py grounds)
    ...
    f.sfx("tick-1", 2.50, .4); f.burn("burn-02", peak=13.7); f.close(16.22); f.write()

film.js (same folder) holds the timing: how the footage is framed, and what every drawn thing does on which word.
docs/KIT.md lists every helper on both sides.
"""
import json, pathlib, shutil, sys, wave

REPO = pathlib.Path(__file__).resolve().parent.parent
SHARED = next((p for p in (REPO.parent / "reels-shared", pathlib.Path.home() / ".claude" / "skills" / "reels-shared") if p.exists()), REPO.parent / "reels-shared")      # sounds, burns, music
# The renderer swaps any font whose family is named like a system font, so the snapshot and the render disagree. Keep names unique.
GENERIC = {"serif", "sans", "sans-serif", "sansserif", "mono", "monospace", "hand", "cursive", "fantasy", "system-ui", "display", "script", "ui"}
DIRS = {"right": (1, 0), "down": (0, 1), "left": (-1, 0), "up": (0, -1)}


def die(m): print("!! " + m); sys.exit(1)


def ink(t, d, x, y, size, txt, cls="", extra=""):
    """small words that arrive letter by letter: t = when the first word is said, d = how long the line takes to say"""
    return f'<span class="ink lead {cls}" data-t="{t}" data-d="{d}" style="left:{x}px;top:{y}px;font-size:{size}px;{extra}">{txt}</span>'


def hero(id, x, y, size, txt, cls="", extra=""):
    """a big word, hidden until film.js brings it in (rise, decode, on, pop)"""
    return f'<span class="hero {cls}" id="{id}" style="left:{x}px;top:{y}px;font-size:{size}px;{extra}">{txt}</span>'


def heroline(x, y, size, words, cls="", extra=""):
    """big words that each rise on the frame they are said: words = [("break", 9.56), ("even?", 9.84)]"""
    return f'<span class="hero {cls}" style="left:{x}px;top:{y}px;font-size:{size}px;opacity:1;{extra}">' + " ".join(f'<span class="rw" data-t="{t}">{w}</span>' for w, t in words) + "</span>"


def pencil(id, d, w=9, extra=""):
    """a hand-drawn mark in the accent colour that keeps boiling; film.js draws it with draw()"""
    return f'<path class="pencil" id="{id}" d="{d}" pathLength="1" stroke-width="{w}" {extra}/>'


def wav_dur(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()


class Film:
    def __init__(self, here, end=None):
        self.d = pathlib.Path(here).resolve().parent
        pj = json.loads((self.d / "project.json").read_text())
        self.fps = pj["fps"]; self.W, self.H = pj["size"]; self.end = end or pj["end"]
        self.ox, self.oy = round(self.W * 0.0844), round(self.H * 0.0944)         # spare picture past every edge, so a moving scene never shows its end
        self.phase = float(sys.argv[1]) if len(sys.argv) > 1 else 0
        self.scenes, self.moves, self._css, self._fonts, self._sfx, self._over, self._under = [], [], [], [], [], [], []
        self._close = None; self._music = True; self.opening = "flash"; self.plate_pos = "50% 50%"
        self.sfxmeta = json.loads((REPO / "kit" / "sfx.json").read_text())
        look = self.d / "look.json"; self.look = json.loads(look.read_text()) if look.exists() else {"grounds": {}}
        for sub in ("assets/audio", "assets/fonts", "assets/img", "assets/v"): (self.d / sub).mkdir(parents=True, exist_ok=True)

    # ---- the look
    def font(self, family, file, style="normal", weight=None):
        if family.lower() in GENERIC or family.lower().startswith(("serif", "sans")): die(f'font family "{family}": name it something a system font is not called (MyGrotesk). Generic names get swapped in the render.')
        dst = self.d / "assets" / "fonts" / file
        if not dst.exists():
            src = REPO / "assets" / "fonts" / file
            if not src.exists(): die(f"no font file {file} in the project's assets/fonts or the skill's assets/fonts")
            shutil.copy(src, dst)
        self._fonts.append(f"@font-face{{font-family:{family};src:url(assets/fonts/{file});font-style:{style}" + (f";font-weight:{weight}" if weight else "") + "}")

    def css(self, text): self._css.append(text)

    # ---- the board
    def scene(self, id, html, ground=None, origin="50% 50%", base=1, drift=0.015):
        """ground=None: the speaker's footage. ground="name": a ground from look.json. drift: slow push-in per second, so nothing sits still."""
        if len(self.scenes) != len(self.moves): die(f"scene {id}: put a f.move() between two scenes")
        if ground and not (self.d / "assets" / "img" / f"{ground}0.jpg").exists(): die(f"ground {ground!r} is not painted yet: python3 clip.py grounds {self.d.name}")
        if not ground and self.scenes and not self.scenes[-1]["ground"]: die(f"scene {id}: two footage scenes in a row. Put a ground scene between them, or keep it one scene and punch in with K.shot().")
        self.scenes.append({"id": id, "html": html, "ground": ground, "origin": origin, "base": base, "drift": drift})

    def move(self, t, direction, settle=12, leave=20, sfx="whoosh_soft", vol=0.28):
        """the camera slides to the next scene and is fastest at t. Put t in a breath between sentences. Higher settle/leave = snappier."""
        if len(self.moves) != len(self.scenes) - 1: die("f.move() goes between two scenes")
        dx, dy = DIRS[direction]; self.moves.append({"t": t, "dx": dx, "dy": dy, "settle": settle, "leave": leave})
        if sfx: self.sfx(sfx, t, vol)

    def under(self, html): self._under.append(html)      # inside the footage's own frame, above the picture (washes, a still that covers a source cut)
    def over(self, html): self._over.append(html)        # above everything, fixed to the screen

    def close(self, t): self._close = t                  # two black bars shut the frame; fully shut at t

    # ---- sound and light
    def sfx(self, name, at, vol=0.3):
        """a sound placed so its loudest moment lands on `at` (not its first sample)"""
        if name not in self.sfxmeta: die(f"no sound {name!r}: " + ", ".join(self.sfxmeta))
        self._sfx.append((name, at, vol))

    def burn(self, name, peak, opacity=0.6):
        """a film-burn clip (reels-shared/kit/burns) as a light leak; its brightest frame lands on `peak`. One or two per film, on a turn in the story."""
        bdir = SHARED / "kit" / "burns" / ("h" if self.W >= self.H else "v"); meta = json.loads((bdir / "burns.json").read_text())
        fn = name if name.endswith(".mp4") else name + ".mp4"
        if fn not in meta: die(f"no burn {name!r}: " + ", ".join(k[:-4] for k in meta))
        if not (self.d / "assets" / "v" / fn).exists(): shutil.copy(bdir / fn, self.d / "assets" / "v" / fn)
        m = meta[fn]; n = len(self._over)
        self._over.append(f'<video id="burn{n}" class="clip burn" style="opacity:{opacity}" src="assets/v/{fn}" muted playsinline data-start="{max(0, peak - m["peak_frame"] / 29.97):.3f}" data-duration="{m["frames"] / 29.97 - 0.004:.3f}" data-media-start="0" data-track-index="{3 + n}"></video>')

    def music(self, until=None): self._music = until if until else True      # until: the bed is cut off there (it should already fade in the file)

    # ---- write index.html
    def write(self):
        if not self.scenes: die("no scenes")
        W, H, OX, OY, END = self.W, self.H, self.ox, self.oy, self.end
        body = []
        for s in self.scenes:
            tex = ""
            if s["ground"]:
                n = len(list((self.d / "assets" / "img").glob(f'{s["ground"]}[0-9].jpg')))
                tex = f'<div class="tex" data-scene="{s["id"]}" data-step="3">' + "".join(f'<img src="assets/img/{s["ground"]}{i}.jpg" alt="">' for i in range(n)) + "</div>"
            body.append(f'<div class="sc" id="{s["id"]}" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion>{tex}<div class="z" id="{s["id"]}z" style="transform-origin:{s["origin"]}">\n{s["html"]}\n</div></div>')
        au = self.d / "assets" / "audio"; audio = []
        if (au / "voice.wav").exists(): audio.append(f'<audio id="vo" class="clip" src="assets/audio/voice.wav" data-start="0" data-duration="{min(END, wav_dur(au / "voice.wav")) - 0.01:.3f}" data-track-index="20" data-volume="1"></audio>')
        if self._music and (au / "music.wav").exists():
            md = min(END, wav_dur(au / "music.wav")) - 0.01
            if self._music is not True: md = min(md, self._music)
            audio.append(f'<audio id="mu" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="{md:.3f}" data-track-index="21" data-volume="1"></audio>')
        end = {}
        for n, (name, t, v) in enumerate(sorted(self._sfx, key=lambda s: s[1])):
            if not (au / f"{name}.wav").exists(): shutil.copy(SHARED / "kit" / "sfx" / f"{name}.wav", au / f"{name}.wav")
            st = max(0, t - self.sfxmeta[name]["peak"]); d = self.sfxmeta[name]["dur"]; k = 30
            while end.get(k, -1) > st: k += 1
            end[k] = st + d
            if st < END - 0.05: audio.append(f'<audio id="fx{n:02d}" class="clip" src="assets/audio/{name}.wav" data-start="{st:.3f}" data-duration="{min(d, END - st - 0.01):.3f}" data-track-index="{k}" data-volume="{v}"></audio>')
        film = {"fps": self.fps, "end": END, "W": W, "H": H, "ox": OX, "oy": OY, "sub": 4, "phase": self.phase, "close": self._close, "open": self.opening,
                "scenes": [{"id": s["id"], "ground": s["ground"], "base": s["base"], "drift": s["drift"]} for s in self.scenes], "moves": self.moves}
        bars = '<div class="bar" id="ct" style="bottom:100%"></div><div class="bar" id="cb" style="top:100%"></div>' if self._close else ""
        html = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width={W}, height={H}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
:root{{--W:{W}px;--H:{H}px;--OX:{OX}px;--OY:{OY}px;--plate-pos:{self.plate_pos}}}
{chr(10).join(self._fonts)}
{(REPO / "kit" / "kit.css").read_text()}
{chr(10).join(self._css)}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="{W}" data-height="{H}">
<svg width="0" height="0" style="position:absolute"><defs id="kitdefs"><filter id="mb" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feGaussianBlur id="mbg" stdDeviation="0 0"/></filter>
<filter id="rough" x="-10%" y="-60%" width="120%" height="220%"><feTurbulence id="rt" type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="1" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="10" xChannelSelector="R" yChannelSelector="G"/></filter></defs></svg>
<div id="world" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion>
<div id="camw" data-layout-allow-overflow><div id="cam" data-layout-allow-overflow>
  <video id="plate" class="clip" src="assets/v/plate.mp4" muted playsinline data-start="0" data-duration="{END}" data-media-start="0" data-track-index="1"></video>
  {chr(10).join(self._under)}</div></div>
{chr(10).join(body)}
</div>
{chr(10).join(self._over)}
{bars}
{chr(10).join(audio)}
</div>
<script>
window.FILM = {json.dumps(film)};
{(REPO / "kit" / "kit.js").read_text()}
(function () {{
{(self.d / "film.js").read_text()}
}})();
</script></body></html>'''
        (self.d / "index.html").write_text(html)
        (self.d / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": True}, "authoringSkill": "hyperframes"}, indent=1))
        (self.d / "meta.json").write_text(json.dumps({"id": self.d.name, "name": self.d.name}))
        print(f"index.html: {len(self.scenes)} scenes, {len(self.moves)} moves, {len(audio)} sounds, {END} s at {self.fps} fps")
