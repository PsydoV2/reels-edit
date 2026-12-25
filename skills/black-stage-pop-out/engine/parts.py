"""Pieces for scenes.py. Everything is plain HTML; stage.js moves it."""
import os
SK = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def logo(n, w): return f'<img src="assets/logos/{n}.svg" width="{w}" height="{w}" style="display:block" alt="">'


def _line(parts, mark):
    h = ""
    for q in parts:
        it = isinstance(q, tuple); s = q[0] if it else q
        cs = "".join(f'<span class="c">{" " if c == " " else c}</span>' for c in s)
        h += f"<i>{cs}</i>" if it else cs
    return f'<span class="ln {mark}"><span class="t">{h}</span>{"<span class=m></span>" if mark else ""}</span>'


def lock(i, lines, style="", cls=""):
    """A lockup. lines: [[parts], mark]; a part is "Bold words " or ("Italic word",); mark is "", "under" or "bar"."""
    return f'<div class="lock {cls}" id="{i}" style="{style}" data-layout-allow-overlap>' + "".join(_line(p, m) for p, m in lines) + "</div>"


def title(i, *lines): return lock(i, lines, cls="title")
def label(i, x, y, *lines, size=46): return lock(i, lines, f"left:{x}px;top:{y}px;font-size:{size}px", "lab")


def burst(i, x, y, s):
    """Claude's mark on a tile with loose rays around it, centred on x, y. s is the tile."""
    import math
    n = 13; R = ""
    for k in range(n):
        a = 360 / n * k + (k * 37 % 11 - 5); l = [1, .72, .9, .64, 1.02, .8, .7, .95, .66, .88, 1, .74, .84][k]; w = [15, 11, 14, 10, 15, 12, 11, 14, 10, 13, 14, 11, 12][k]
        R += f'<rect class="ray" x="{-w / 2 * s / 130:.1f}" y="{-s * (.62 + .62 * l):.1f}" width="{w * s / 130 * 1.15:.1f}" height="{s * .62 * l + s * .2:.1f}" rx="{w * s / 230:.1f}" transform="rotate({a:.1f})" fill="#c46a50"/>'
    return (f'<div class="abs glow" id="{i}" style="left:{x}px;top:{y}px"><svg class="abs rays" style="left:{-s * 1.5}px;top:{-s * 1.5}px" width="{3 * s}" height="{3 * s}" viewBox="{-1.5 * s} {-1.5 * s} {3 * s} {3 * s}"><g class="spin">{R}</g></svg>'
            f'<div class="tile" style="left:{-s / 2}px;top:{-s / 2}px;width:{s}px;height:{s}px;border-radius:{s * .1:.0f}px;background:#d97757"><img src="assets/logos/claude-white.svg" width="{s * .66:.0f}" height="{s * .66:.0f}" alt=""></div></div>')


def tile(i, x, y, s, inner, bg="#161616", name="", cls=""):
    return f'<div class="abs {cls}" id="{i}" style="left:{x}px;top:{y}px"><div class="tile" style="left:{-s / 2}px;top:{-s / 2}px;width:{s}px;height:{s}px;background:{bg}">{inner}</div>' + (f'<div class="name" style="left:-150px;top:{s / 2 + 16}px">{name}</div>' if name else "") + "</div>"


def phone(i, x, y, w, inner, h=None):
    h = h or round((w - 30) * 16 / 9 + 30); return f'<div class="phone" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="scr">{inner}</div><div class="isl"></div></div>'


def composer(i, x, y, w, h, inner="", model="Opus 5.6"):
    return (f'<div class="comp" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{inner}<div class="plus">+</div><div class="model">{model}</div>'
            '<div class="send"><svg width="34" height="34" viewBox="0 0 34 34"><path d="M17 29V6M7 15L17 5L27 15" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg></div></div>')


def wordmark(i, x, y, s): return f'<div class="word" id="{i}" style="left:{x}px;top:{y}px;font-size:{s}px">{logo("claude", round(s * .95))}<span>Claude</span></div>'


EYE = '<svg width="{w}" height="{w}" viewBox="0 0 60 60"><path d="M5 33C11 18 21 12 30 12S49 18 55 33" fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round"/><circle cx="30" cy="35" r="14" fill="#fff"/></svg>'
def eye(w): return EYE.format(w=w)
