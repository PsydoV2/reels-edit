"""Five coffee fixes: a made-up reel. Every picture is drawn, so nothing has to be replaced before it builds. img/ goes in assets/img/."""
from parts import *

BEANS = [("light", "#c79a63"), ("medium", "#99683c"), ("dark", "#5f3a20"), ("decaf", "#7d7f5a")]
roast = "".join(tile("assets/img/bean.svg", 113 + 158 * i, 219, 138, c) + f'<div class="words" style="left:{34 + 158 * i}px;width:158px;top:302px;font-size:28px;letter-spacing:-.01em;font-weight:600">{n}</div>' for i, (n, c) in enumerate(BEANS))
# a paper filter: a cone with a ribbed edge
CONE = lambda x, c: f'<svg viewBox="0 0 170 180" width="170" height="180" style="left:{x}px;top:156px;filter:drop-shadow(0 8px 14px rgba(0,0,0,.16))"><path d="M8 20h154l-60 144a18 18 0 0 1-34 0z" fill="{c}"/><path d="M8 20c26 16 128 16 154 0" fill="none" stroke="#fff" stroke-width="6" opacity=".7"/><path d="M52 34l24 118M118 34 94 152M85 36v118" stroke="#000" stroke-width="3" opacity=".12"/></svg>'

CARDS = [
    card(words('buy it <span class="box">whole</span>', 30, 82, "pop") + roast, "#121110", "grind it yourself"),
    levels([("15", "G COFFEE"), ("25", "CL WATER"), ("3", "MINUTES")], '<span style="color:#ffd83a">weigh</span> it once', tag="one mug"),
    card(words('new filter, <span class="serif">every cup</span>', 36, 78, css="color:#141414") + CONE(76, "#e9d8bd") + CONE(265, "#d8b98d") + CONE(454, "#c39a66"), "#fff", "rinse it first"),
    split(["BOIL", "REST", "30 SEC"], '<img src="assets/img/kettle.svg" style="left:410px;top:46px;width:270px">', size=92, box=2),
    halo('pour in <span style="color:#ff8a5c">circles</span>', "assets/img/cup.svg", [("assets/img/drop.svg", "#fff"), ("assets/img/bean.svg", "#fff"), ("assets/img/clock.svg", "#fff")], bg="linear-gradient(160deg,#3a1d14,#1b1014)", w=390, y=126, tag="slow and even"),
]
