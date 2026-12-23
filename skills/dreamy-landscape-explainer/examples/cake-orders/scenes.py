"""Worked example: an invented app called Counter learns to answer a bakery's cake orders. Every time comes from the narration (R.w, R.line).
Counter, the people, the prices and the screens are made up."""
L = "assets/logos/"
CSS = """
.pg{position:absolute;inset:0;background:#fff;color:#1c1c1c;letter-spacing:-.02em}
.pg .sheet{position:absolute;left:0;right:0;top:620px;bottom:0;background:#fff;border-radius:70px 70px 0 0}.pg h3{position:absolute;left:84px;right:60px;top:90px;font-size:104px;line-height:1.08;font-weight:700}
.pg .lg{position:absolute;left:80px;top:96px;height:110px}.pg .nm{position:absolute;left:262px;top:126px;font-size:62px;font-weight:600;color:#5a5a5a}
.pg p{position:absolute;left:84px;right:70px;font-size:62px;line-height:1.38;color:#4a4a4a;font-weight:450}
.pg .row{position:absolute;left:84px;right:84px;height:150px;border-top:4px solid #e7e7e7;font-size:66px;line-height:150px;font-weight:550}.pg .row b{position:absolute;right:0;font-weight:700}
.ml{position:absolute;left:78px;right:60px;font-size:79px;line-height:1.38;font-weight:470;color:#222}
.ml .hi{position:relative;white-space:nowrap}.ml .hi i{position:absolute;left:-10px;right:-10px;top:6px;bottom:2px;border-radius:14px;transform-origin:0 50%;z-index:-1}
.rail{position:absolute;left:36px;font-size:36px;font-weight:550;height:76px;line-height:76px;padding:0 30px}
"""


def page(icon, name, title, body, world):
    return (f'<div class="pg"><img src="assets/worlds/{world}.jpg" style="position:absolute;left:0;top:0;width:1080px;height:760px;object-fit:cover;object-position:50% 40%"><div class="app" style="position:absolute;left:84px;top:80px;width:230px;height:230px;border-radius:52px"><img src="{L}{icon}.svg"></div>'
            f'<div class="sheet"><h3>{title}</h3>{body}</div></div>')


def reel(R):
    # 1 hook -------------------------------------------------------------
    s = R.scene("hook", "mailbox-hill", 0, R.line(1)[1] + .1)
    s.headline("teach counter", "how you work.", .04, y=438, out=2.62)
    s.pill("new in Counter", 540, 307, .02, "lime", size=36, h=74)
    s.icon(L + "app.svg", 540, 640, .30, size=96, ripple=False, rise=False)
    rows = "".join(f'<div class="row" style="top:{280 + k * 170}px">{a}<b>{b}</b></div>' for k, (a, b) in enumerate((("6 inch", "$38"), ("8 inch", "$52"), ("10 inch", "$68"), ("Lettering", "$6"))))
    skill = f'<img src="assets/worlds/peach-valley.jpg" style="position:absolute;left:-14px;top:-25px;width:1108px;height:1970px;object-fit:cover"><div class="app" style="position:absolute;left:390px;top:560px;width:300px;height:300px;border-radius:68px"><img src="{L}app.svg"></div><div style="position:absolute;width:100%;top:930px;text-align:center;font:italic 250px Lora;letter-spacing:-.03em;color:#fff;text-shadow:0 6px 40px rgba(10,20,50,.45)">recipes</div>'
    f = s.fan([page("mail", "Mail", "New cake order", '<p style="top:400px">Hi, how much is a lemon cake for ten people on Saturday?</p>', "door-dusk"),
               page("notes", "Notes", "How we talk to customers", '<p style="top:400px">Plain words. First names. Price up front. Offer a pickup time.</p>', "cream-valley"), skill,
               page("files", "Files", "Price list", rows, "petrol-silk")], 1090, .42)
    s.fill(f[2], R.w("It's", 1) - .02, .36)

    # 2 what a skill is ----------------------------------------------------
    a = R.line(2)[0] - .09; m = R.line(3)[0]; s = R.scene("what it is", "peach-valley", a, R.line(3)[1] + .35)
    s.headline("a recipe is", "instructions + files.", a + .06, out=m - .1)
    f1 = s.folder("instructions", 315, 700, a + .15); f2 = s.folder("your files", 765, 700, a + .28)
    c = s.prompt("Cake orders", L + "app.svg", 1180, "", tag="recipe", h=360, plus=False, send=False).rise(a + .5)
    k1 = s.chip("How we reply", 315, 640, L + "notes.svg"); k2 = s.chip("Price list", 765, 640, L + "files.svg")
    t1, t2 = R.w("instructions", 2), R.w("files", 2); k1.lift(t1 - .28, 60, .25); k2.lift(t2 - .16, 60, .25)
    cu = s.cursor(330, 655, t1 - .1, d=.32); s.drag(cu, k1, 300, 1190, t1 + .24, .3); s.goto(cu, 780, 655, t1 + .56, .22); s.drag(cu, k2, 700, 1190, t2 + .27, .3)
    cu.out(m + .1); [e.fall(m - .02 + i * .05, .34) for i, e in enumerate((f1, f2))]; [e.label.out(m - .04, .12) for e in (f1, f2)]
    s.headline("counter uses it", "where you work.", m + .12)
    c.to(m + .34, y=740, d=.5); k1.to(m + .34, y=750, d=.5, blur=.4); k2.to(m + .34, y=750, d=.5, blur=.4)
    for i, (w, ic) in enumerate((("Mail", "mail"), ("Notes", "notes"), ("Slides", "slides"), ("Files", "files"), ("Chat", "chat"))):
        s.icon(f"{L}{ic}.svg", 172 + i * 184, 1150, R.w(w, 3) - .05, size=144, label=w)

    # 3 step one -------------------------------------------------------------
    a = R.line(4)[0] - .15; s = R.scene("step one", "door-dusk", a, R.line(4)[1] + .12)
    s.headline("step one.", "create a recipe.", a + .08)
    rail = "".join(f'<div class="rail txt" style="top:{128 + i * 88}px">{n}</div>' for i, n in enumerate(("Today", "Orders", "Recipes", "Team")))
    g = s.glass(f'<div class="abs head txt"><span>Counter Studio</span></div><div class="abs" style="right:34px;top:28px;height:58px;border-radius:29px;background:#fff;padding:0 24px 0 16px;display:flex;align-items:center;gap:10px;color:#1c1c1c;font-size:28px;font-weight:650"><img src="{L}app.svg" style="height:36px">Counter</div>{rail}<div class="abs" style="left:290px;top:112px;bottom:36px;width:2px;background:rgba(255,255,255,.28)"></div><div class="abs txt" style="left:344px;top:140px;font-size:48px;font-weight:650">Recipes</div><div class="abs txt" style="left:344px;top:212px;font-size:32px;color:rgba(255,255,255,.75)">Teach Counter a job once.</div>', 900, h=510)
    g.rise(R.w("Open", 4) - .1); y0 = 900 - 255
    t = R.w("Recipes", 4) + .06; p = s.pill("Recipes", 100 + 36 + 92, y0 + 128 + 176 + 38, t, "lime", size=36, h=76, snd="pop")
    b = s.button("Create", 100 + 344 + 130, y0 + 380, 260, 96); b.lift(R.w("Counter", 4), 40)
    cu = s.cursor(240, y0 + 346, t - .5, d=.42); s.click(cu, t - .02); q = R.w("Create", 4) + .1; s.goto(cu, 590, y0 + 392, q - .5, .4); s.click(cu, q); s.pressb(b, q)

    # 4 step two -----------------------------------------------------------------
    a = R.line(5)[0] - .1; s = R.scene("step two", "cream-valley", a, R.line(6)[1] + .27)
    s.headline("step two.", "describe the job.", a + .08)
    c = s.prompt("Counter", L + "app.svg", 1000, "Describe your recipe...", tag="new recipe").rise(a + .3)
    e = s.typing(c, "Answer cake orders like we would", R.w("answer", 5) - .05, 20); snd = R.line(5)[1] - .02
    cu = s.cursor(*c.at(364, 154), snd - .42, d=.36); s.click(cu, snd); s.send(c, snd); cu.out(snd + .3)
    c.to(snd + .22, y=712, s=.82, d=.6); w = R.line(6)[0]
    s.terminal("cake orders: counter is writing", [["writing the instructions", w + .2, R.w("writes", 6) + .3], ["matching your tone", R.w("writes", 6) + .34, R.w("instructions", 6) + .3], ["adding your price rules", R.w("instructions", 6) + .34, R.w("and", 6)], ["draft ready. tweak it.", R.w("you", 6) + .05, "end"]], 1190, snd + .28, h=440)

    # 5 step three -------------------------------------------------------------------
    a = R.line(7)[0] - .13; on = R.w("Turn", 7) + .1; cut = R.line(7)[1] - .02; s = R.scene("step three", "petrol-silk", a, cut)
    s.headline("step three.", "test it. turn it on.", a + .06)
    s.progress("Test run", L + "app.svg", [["lemon cake, ten people", a + .3, R.w("it", 7) + .1], ["your voice, your prices", R.w("it", 7) + .16, R.w("click", 7) + .02]], 960, a + .12, bar=False, h=500)
    b = s.button("Turn on", 540, 1120, 320, 104); b.lift(a + .5, 40); cu = s.cursor(560, 1130, on - .5, d=.42); s.click(cu, on); s.pressb(b, on)

    # 6 in mail ------------------------------------------------------------------------
    p = s; s = R.scene("mail", "mailbox-hill", cut, R.line(8)[1] + .42); s.iris(p, 540, 1120, cut, .36)
    s.headline("now in mail.", "tag your recipe.", cut + .3)
    g = s.glass(f'<div class="abs head txt"><img src="{L}mail.svg"><span>Order: lemon cake</span></div><div class="abs txt" style="left:48px;top:112px;font-size:32px;font-weight:600;color:rgba(255,255,255,.8)">Dana</div><div class="abs txt" style="left:48px;top:172px;font-size:36px;line-height:1.42;font-weight:450">Hi! How much is a lemon cake for ten<br>people, for Saturday?</div>', 735, h=320).rise(cut + .4)
    c = s.prompt("Counter", L + "app.svg", 1180, "Ask Counter", tag="in Mail", h=400).rise(R.w("Mail", 8) + .1)
    s.typing(c, "@Cake orders write back", R.w("and", 8) - .22, 26); q = R.line(8)[1] + .04; s.send(c, q)

    # 7 the payoff -----------------------------------------------------------------------
    a = R.line(9)[0] - .12; s = R.scene("payoff", "peach-valley", a, R.line(9)[1] + .22)
    s.headline("same email.", "now it sounds like you.", a + .06)
    mail = lambda body: f'<div class="pg" style="height:1674px"><img class="lg" src="{L}mail.svg" style="top:110px"><div class="nm" style="top:138px;font-size:74px">Reply</div><div class="ml" style="top:330px;z-index:0">{body}</div></div>'
    h = lambda i, t, c: f'<span class="hi"><i id="{i}" style="background:{c};transform:scaleX(0)"></i>{t}</span>'
    s.phones(mail("Hello,<br><br>Thank you for reaching out. Pricing depends on many factors. Please share more details."),
             mail(f'{h("hv1", "Hi Dana,", "#ffd2c0")}<br><br>{h("hv2", "Happy to help.", "#ffd2c0")} A lemon cake for ten is {h("hp", "$52", "#d3f56b")}.<br><br>Is Saturday at 10 good for pickup?<br><br>Sam, the corner bakery'), "no recipe", "your recipe", 1040, a + .2, R.w("reply", 9) - .05)
    v = R.w("wrote", 9); s.mark("hv1", v - .05); s.mark("hv2", v + .12); s.mark("hp", R.w("prices", 9) + .05)
    s.small("example replies", 1400, a + .8, 28)

    # 8 end card -----------------------------------------------------------------------------
    a = s.b; R.end = a + 2.0; s = R.scene("end", None, a, R.end, cream=True, hold=True)
    s.icon(L + "app.svg", 540, 720, a + .06, size=140, rise=False)
    s.headline("teach it once.", "let it answer.", a + .16, y=960, size=112)
    s.small("Recipes in Counter", 1160, a + .7, 34)
