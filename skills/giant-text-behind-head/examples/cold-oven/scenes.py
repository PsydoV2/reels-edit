"""Cold oven: a made-up 19 s reel about a bakery. NOTE.md lists the scenes, words.json has the words it is timed to."""
from parts import *

TRAY = lambda name, want: f'''<div style="width:150px;height:150px;border-radius:50%;background:#2b3338;display:flex;align-items:center;justify-content:center;color:#8fd6f4;flex:none"><div style="width:84px">{ICON["leaf"]}</div></div>
<div><div style="font:400 50px/1.1 EchoHeavy;letter-spacing:-.04em">{name}</div><div style="font-size:32px;color:#9aa4aa;margin-top:12px;letter-spacing:-.02em">{want}</div></div>'''


def film(f):
    a = f.at
    # 1  hook: a line, then the blue one
    t2 = a("they'll") - .06
    f.cam(0, t2 + .7, 1.0, 1.05)
    f.lead("If your oven is not hot", [0] + f.run("If", 1, 6)[1:], t2, y=396, size=74)
    f.lead("by six", [a("by"), a("six")], t2, y=476, size=128, style="heavy", color="blue")
    f.label("sticker", "Still cold", 176, 578, a("six") + .16, t2, size=33, icon="🧊", rot=-5)
    # 2  the speaker shrinks into the middle of the street
    t3 = a("Of") - .03
    f.lead("they'll buy their morning bread from", f.run("they'll", 1, 6), t3, y=288, size=70, color="ink")
    f.lead("next door", f.run("next", 1, 2), t3, y=358, size=112, style="heavy", color="ink")
    f.orbit(t2, t3, [("Florist", "leaf", "#2f6b52"), ("Bakery 2", "home", "#33475b"), ("Courier", "truck", "#7a4a35"), ("Bike shop", "tool", "#5a6b3c"), ("Electrician", "bolt", "#6a5a2c"), ("Painter", "brush", "#5b4270")], lit=1, lit_at=a("next"), cy=960)
    # 3  stacked headline from both sides
    t4 = f.take("ask")
    f.line_cut(t3, "v"); f.cam(t3, t4, 1.10, 1.15)
    f.lead("Of course they will", f.run("Of", 1, 4), t4, y=292, size=72)
    f.headline("Pop next door", a("pop") - .02, t4, y=372, heights=(268, 288), flicker=True)
    f.sticker("👋", 118, 742, 150, a("door", 2) + .04, t4, rot=-10)
    # 4  the question
    t5 = a("you") - .05
    f.blur_cut(t4); f.cam(t4, t5, 1.0, 1.05)
    f.tall("So what happens", t4 + .03, t5, y=322, h=132, w=690)
    f.lead("when the timer goes off?", f.run("when", 1, 5), t5, y=474, size=80)
    f.sticker("⏰", 150, 600, 160, a("timer") + .1, t5, rot=-9)
    # 5  phone: timer set, phone rings
    t6 = f.take("again"); ring = a("ping") + .05
    f.blur_cut(t5)
    p = f.phone(f'''<div style="font:400 50px/1.05 EchoHeavy;letter-spacing:-.045em;margin:52px 40px 44px">New timer</div>
<div class="fld"><span>Dough</span><div>Country loaf</div></div><div class="fld"><span>Rise</span><div>90 minutes</div></div>
<div class="fld"><span>Note</span><div id="need" data-text="Top oven, two trays"></div></div><div class="btn" id="send">Start</div>
<div class="ringing" id="ring"><div style="margin-top:150px;width:210px;height:210px;border-radius:50%;background:#23503f;display:flex;align-items:center;justify-content:center;color:#8df0bd"><div style="width:104px">{ICON["phone"]}</div></div>
<div style="font:400 62px/1 EchoHeavy;letter-spacing:-.045em;margin-top:52px">Country loaf</div><div style="font-size:36px;color:#a9d8c2;margin-top:20px">ready to bake</div>
<div style="display:flex;gap:150px;margin-top:250px"><div class="rb" style="background:#d2364a">{ICON["x"]}</div><div class="rb" style="background:#22b466" id="ans">{ICON["phone"]}</div></div></div>''', t5, t6)
    f.do(f'type("#need",{t5 + .02:.4f},.32);tl.fromTo("#send",{{scale:1}},{{scale:.94,duration:.07,yoyo:true,repeat:1,immediateRender:false}},{ring - .16:.4f});')
    f.do(f'tl.fromTo("#ring",{{opacity:0,y:300}},{{opacity:1,y:0,duration:.3,ease:"power3.out",...IN}},fr({ring:.4f}));tl.fromTo("#ans",{{boxShadow:"0 0 0 0px rgba(34,180,102,.6)"}},{{boxShadow:"0 0 0 56px rgba(34,180,102,0)",duration:.62,repeat:2,immediateRender:false}},{ring + .1:.4f});tl.fromTo("#{p}",{{x:-5}},{{x:5,duration:.045,yoyo:true,repeat:9,ease:"none",immediateRender:false}},{ring:.4f}).set("#{p}",{{x:0}},{ring + .5:.4f}).fromTo("#{p}",{{x:-4}},{{x:4,duration:.045,yoyo:true,repeat:7,ease:"none",immediateRender:false}},{ring + 1:.4f}).set("#{p}",{{x:0}},{ring + 1.4:.4f});')
    [f.sound("tick2" if k % 2 else "tick1", t5 + .05 + k * .075, .16) for k in range(4)]; f.sound("pop2", ring - .14, .25); f.tint(ring, "gn", .20); f.sound("ring", ring, .34); f.sound("ring", ring + 1, .28)
    f.label("sticker", "4 seconds later", 372, 1010, a("seconds"), t6, size=36, rot=-5)
    # 6  red wipe, three lines
    t7 = a("when", 3) - .03
    f.line_cut(t6, "h"); f.cam(t6, t7, 1.0, 1.04)
    f.headline(["When you miss that"], a("when", 2), t7, y=290, heights=(136,), enter="wipe")
    f.headline("Second bell", a("second"), t7, y=440, heights=(235, 300), enter="wipe", dim=0)
    f.sticker("🔔", 806, 500, 150, a("bell") + .02, t7, rot=9)
    # 7  negative flash, then the block wipe
    t8 = f.take("dough")
    f.flash_cut(t7 - 2 * FR); f.cam(t7, t8, 1.10, 1.15)
    f.lead("When you miss those", t7 + 2 * FR, t8, y=292, size=72, flicker=True)
    f.headline("Big lights", a("big"), t8, y=372, enter="cells")
    v = a("blink")
    f.label("corner", "BELL", 110, 640, v, t8, size=34, w=186); f.label("corner", "BELL 2", 110, 728, v + .17, t8, size=34, w=186); f.label("corner", "LIGHTS", 766, 688, v + .34, t8, size=30, w=212)
    # 8  three trays waiting
    t9 = f.take("birds")
    f.line_cut(t8, "h")
    f.panels([("TRAY 1", TRAY("Sourdough", "12 loaves")), ("TRAY 2", TRAY("Milk rolls", "24 rolls")), ("TRAY 3", TRAY("Focaccia", "2 slabs"))], t8, t9, dim_at=a("nobody") - .04, bar=[f"{k} MIN" for k in range(1, 60)], bar_label="NOT WATCHED", every=1)
    # 9  the last line
    f.blur_cut(t9); f.cam(t9, f.dur, 1.09, 1.14)
    f.lead("you're baking bricks", f.run("you're", 1, 3), f.dur, y=292, size=74)
    f.headline("For the birds", a("for"), f.dur, y=376, enter="goo")
    f.sticker("🐦", 806, 752, 150, a("birds") + .02, f.dur, rot=-10)
