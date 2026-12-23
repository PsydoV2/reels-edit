"""scenes_example.py: the takeovers of one tutorial. Copy to <work>/scenes.py and rewrite; takeover.py imports it.

Each function returns one takeover. T(i) is the edit time of word i (number the words of the transcript first), so every
move lands on the word it belongs to. Screen's moves (enter, flat, zoom, box, circle, highlight, reset, tilt_to, exit) are in
reference/screens.md. This one: "The price list is on example.com slash menu, and the flat white is right there."
"""
import os
from screenkit import Screen

HERE = os.path.dirname(os.path.abspath(__file__))


def menu(T, CX, CY):
    t0 = T(0)                                              # the takeover starts on this word
    L = lambda i: T(i) - t0                                # a word's time on the takeover's own clock
    s = Screen("menu", f"{HERE}/screens/menu.png", 0, None, w=1220, h=760, frame="browser",
               url="example.com/menu", tilt=(6, -12, -1), dark=True)
    s.enter(0.3, "tilt")
    s.flat(L(4))                                           # level it to read
    s.zoom(L(6), rect=[208, 836, 592, 368], pad=.16)       # into the part being named (capture px)
    s.circle(L(8), rect=[300, 856, 404, 300])
    s.reset(L(11), dur=0.9)
    end = L(14)
    s.exit(end - 0.55)
    # the address typed out on its words, big enough to read and copy
    url = dict(parts=[("example.com", L(4)), ("/menu", L(6))], show=L(4) - 0.15, mark=L(6) + 0.55, hide=L(9))
    sfx = [(url["show"], "pop", -30), (L(6), "tick", -33), (url["mark"], "marker", -31)]
    return dict(name="menu", t0=t0, D=end + 0.1, screens=[(s, CX, CY + 10)], url=url, sfx=sfx)


TAKEOVERS = [menu]
