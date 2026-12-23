"""STARTER: a short silent reel that shows the parts. Replace it with your own scenes (see docs/style.md and examples/).
R.line(i) = (start, end) of line i. R.w("word", i) = when that word is said in line i. Never type a time by hand if a word can give it."""
L = "assets/logos/"
CSS = ""


def reel(R):
    # 1 hook: a hand of cards, one grows to the full frame
    a, b = R.line(0); s = R.scene("hook", "mailbox-hill", 0, b)
    s.headline("the result", "in five words.", .04, y=438, out=2.3); s.pill("one small fact", 540, 307, .02, "lime", size=36, h=74)
    pic = lambda w, t: f'<img src="assets/worlds/{w}.jpg" style="position:absolute;left:-14px;top:-25px;width:1108px;height:1970px;object-fit:cover"><div style="position:absolute;width:100%;top:860px;text-align:center;font:italic 200px Lora;color:#fff">{t}</div>'
    f = s.fan([pic("door-dusk", "one"), pic("cream-valley", "two"), pic("peach-valley", "three"), pic("petrol-silk", "four")], 1090, .4); s.fill(f[2], 2.4, .36)

    # 2 a step: type, send, the card steps back, a terminal works
    a, b = R.line(1); s = R.scene("step", "peach-valley", a, b); s.headline("step one.", "type the job.")
    c = s.prompt("Your app", L + "app.svg", 1000, "Ask anything", tag="tag").rise(a + .25); e = s.typing(c, "One short line of real words", a + 1); cu = s.cursor(*c.at(364, 154), e, d=.36); s.click(cu, e + .45); s.send(c, e + .45); cu.out(e + .8)
    c.to(e + .7, y=712, s=.82, d=.6); s.terminal("what it is doing", [["first thing", e + 1.2, e + 1.6], ["second thing", e + 1.65, e + 2.1], ["done.", e + 2.3, "end"]], 1190, e + .75, h=370)

    # 3 a choice: the wheel, on silk
    a, b = R.line(2); s = R.scene("choice", "petrol-silk", a, b); s.headline("three ways.", "pick yours.")
    s.wheel(["Short and plain", "Warm and friendly", "Straight to price"], [a + 1.3, a + 2.1], 960, a + .5)

    # 4 a curve, then the end card
    a, b = R.line(3); s = R.scene("curve", "door-dusk", a, b); s.headline("it runs", "by itself."); s.curve("less typing", 940, a + .4)
    R.end = b + 1.8; s = R.scene("end", None, b, R.end, cream=True, hold=True); s.icon(L + "app.svg", 540, 720, b + .06, size=140, rise=False)
    s.headline("one last line.", "that lands.", b + .16, y=960, size=112); s.small("a quiet fact", 1160, b + .7, 34)
