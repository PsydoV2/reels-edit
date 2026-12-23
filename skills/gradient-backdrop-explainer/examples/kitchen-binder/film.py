"""What is a kitchen binder: a made-up 25 s film. The words it is timed to are in README.md."""
from kit import *

f = Film("navy"); w, e = f.w, f.e
END = f.dur

# ---- 1. opener: rust paper, "number one", the dive
OUT = f.cut(w("bakeries") - .03)
f.view(0, "room", "still")
f.card(OUT, "number", "one", up=.26, dive=w("thing") - .10, k=2.3, aim=(0, .22), land=600)
f.ink(545, 512, 820, w("thing") + .10, where="card", width=24, h=390)
f.stack([("hv", "the thing"), ("it", "that gives"), ("hv", "you")], [w("thing") + .16, w("that") + .2, w("gives") - .1], x=540, y=1060, size=165)

# ---- 2. the real room: a hand of papers, then the app tile
T = f.cut(w("is") - .03); A = f.cut(w("So") - .15)
f.view(OUT, "room", "reveal", till=T - .3)
def card(top, color, lines, big="", ink="#1d1c20"):
    return f'<div style="height:100%;background:{color};color:{ink};padding:14px 13px;font:600 17px/1.2 UI"><div style="opacity:.62;font-size:13px">{top}</div><div style="font:800 25px/1.05 Heavy;margin:8px 0 12px">{big}</div>' + "".join(f'<div style="height:6px;border-radius:3px;margin:9px 0;width:{q}%;background:{ink};opacity:.2"></div>' for q in lines) + "</div>"
P, B, G, S, K = "#f4efe4", "#2456c9", "#2f7a52", "#c9512a", "#dcae45"
f.fan([card("Invoice", P, [90, 70, 82, 40], "$2,480"), card("Calendar", B, [80, 60, 86, 50], "Tue 9:30", "#fff"), card("Review", P, [88, 92, 60], "★★★★★"), card("Quote", S, [70, 84, 50, 76], "Birthday cake", "#fff"), card("New order", K, [84, 64, 40], "2 dozen"),
       card("Payroll", P, [92, 60, 80, 70], "Friday"), card("Missed call", G, [60, 82, 44], "2 min ago", "#fff"), card("Receipt", P, [50, 82, 66, 90], "$318.40"), card("Report", B, [88, 70, 52], "Week 50", "#fff")], w("bakeries"), w("every") + .05, radius=432)
f.cy.append((OUT, w("most"), 370))
f.lockup([("hv", "most"), ("it", "calm")], y=382, size=155, at=[w("most"), w("calm")], out=w("every") - .02)
f.cy.append((w("every") - .03, w("is"), 470))
f.tile("notion", w("morning") - .22, T)

# ---- 3. the backdrop: the thing itself, picked up in the editor
f.view(T, "stage", till=A)
f.cam(T - .3, 540, 480, 1.0, 0); f.drift(T - .26, 540, 470, 1.05, A - T + .5)
f.lockup([("hv", "good"), ("it", "kitchen"), ("hv", "binder")], y=412, size=182, at=[w("good"), w("kitchen"), w("binder")], out=A + .4, where="world")
f.box("good", 540, 412, 182, w("keeping") + .12, out=w("binder"))
f.box("binder", 540, 412 + (.56 + .66) * 182, 182, w("binder") + .34, out=A + .4)
f.cursor([(T - .28, 640, 560), (w("keeping") + .12, 880, 440), (w("good") + .5, 862, 470), (w("binder") + .32, 930, 676)], out=A + .4)

# ---- 4. the question, back in the room
Z = f.cut(w("A", 3) - .05); Y = f.cut(w("your") - .04)
f.view(A, "room", till=Z)
f.lockup([("it", "what is a"), ("hv", "binder?")], y=385, size=176, at=[w("what"), w("binder", 2)], enter="drop", out=Z + .02)

# ---- 5. the canvas: one gradient board in the middle, a screen for every word round it
f.view(Z, "stage", till=Y)
f.put('<svg class="lk" viewBox="0 0 1080 1920" stroke="#45434c" stroke-width="2">' + "".join(f'<path d="M{-196 - (18 if i % 5 == 0 else 0)} {-80 + i * 40}H-176"/>' for i in range(38)) + "".join(f'<path d="M{-150 + i * 40} {-126 - (18 if i % 5 == 0 else 0)}V-106"/>' for i in range(36)) + "</svg>")
f.cam(Z - .3, 540, 440, .60, 0); f.drift(Z - .26, 540, 440, .645, w("recipes") - Z + .04)
f.lockup([("hv", "binder"), ("it", "is simply")], y=380, size=300, at=[w("binder", 3), w("simply") - .2], out=w("recipes") + .3, where="world")
f.box("binder", 540, 380, 300, w("binder", 3) + .3, out=w("recipes") + .3)

PW, PH = 820, 424
at = dict(recipes=(-870, -1100), shifts=(130, -1100), apps=(1130, -1100), lists=(-1470, 40), rules=(1730, 40))
TOP = [f.panel(*at["recipes"], PW, PH, bar("binder / recipes") + row("breads", FOLDER) + row("sourdough", right="24 hours", id="r1") + row("milk rolls", right="3 hours") + row("oat cookies", right="40 minutes"))]
TOP += [f.panel(*at["shifts"], PW, PH, bar("binder / shifts") + row("early bake", right="4:00", id="r2") + row("shop front", right="7:30") + row("afternoon", right="12:00") + row("clean down", right="17:00"))]
on = '<span style="display:inline-block;width:62px;height:36px;border-radius:18px;background:#3f8f63;padding:4px"><i style="display:block;width:28px;height:28px;border-radius:50%;background:#fff;margin-left:26px"></i></span>'
TOP += [f.panel(*at["apps"], PW, PH, bar("binder / apps") + row("Gmail", img("gmail"), on) + row("Google Drive", img("google-drive"), on) + row("Slack", img("slack"), on) + row("Notion", img("notion", True), on))]
LISTS = f.panel(*at["lists"], PW, PH, bar("Opening checklist") + row("Heat the oven", check("k1")) + row("Feed the starter", check("k2")) + row("Count the trays", check("k3")) + row("Unlock the door", check("k4")))
no = lambda t: f'<div class="row"><span style="color:#ff7b6b;width:120px">Never</span><span>{t}</span></div>'
RULES = f.panel(*at["rules"], PW, PH, bar("binder / rules") + no("guess the flour") + no("skip the salt") + no("rush the proof") + no("leave the oven on"))
def go(k, t, z=1.16, d=.36): x, y = at[k]; f.cam(t, x + PW / 2, y + 345, z, d)
go("recipes", w("recipes")); go("shifts", w("shifts")); go("apps", w("apps")); go("lists", w("opening")); go("rules", w("rules"))
for i, t in enumerate((w("opening") + .1, w("closing") + .1, w("checklists") + .1, w("checklists") + .4)): f.tick(f"k{i + 1}", t)
x, y = at["rules"]; f.LOOP = f.ink(x + 302, y + 212, 320, w("rules") + .22, color="#d6c72c", width=11, h=104)
f.cam(w("gathered"), 540, 69, .30, .5, tilt=-2)
for q in TOP: f.js("move", q, w("gathered") - .12, 0, 560, .6, "expo.inOut")
[f.js("move", q, w("gathered") - .12, d, 0, .6, "expo.inOut") for q, d in ((LISTS, 400), (RULES, -400), (f.LOOP, -400))]      # everything slides in round the board
f.cy.append((w("recipes") - .2, w("gathered") - .05, 676)); f.cy.append((w("gathered") - .05, w("given") - .2, 585))
f.cam(w("given") + .02, 540, 480, 1.0, .5)

# ---- 6. what it does for the new baker
f.lockup([("hv", "new"), ("it", "baker")], y=420, size=250, at=[w("new"), w("baker")], out=w("so", 2) - .04, where="world")
f.lockup([("sm", "so they bake it"), ("it", "correctly")], y=360, size=235, at=[w("so", 2), w("correctly")], out=Y + .4, where="world", enter="drop")
f.drift(w("new") - .1, 540, 474, 1.05, w("your") - w("new"))

# ---- 7. back to the speaker
f.view(Y, "room", till=END)
f.lockup([("hv", "better"), ("it", "over & over")], y=395, size=188, at=[w("better"), w("over")])

big = lambda a, b: (a, b)
f.caps(skip=[(0, OUT), big(w("the", 2) - .02, w("every") - .02), big(w("good") - .02, A), big(w("what") - .02, w("recipes") - .02), big(w("new") - .02, Y), big(w("better") - .02, END)], big=("gathered",), heavy=("recipes", "shifts", "apps", "opening", "closing", "checklists", "rules"))
f.save()
