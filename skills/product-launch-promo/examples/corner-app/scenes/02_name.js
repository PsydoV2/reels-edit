        /* 02 name: It's called Businesses in Corner. It went live last Tuesday, and it's free.
           One product header, wired down to two fact cards that fly in on their words. */
        {
          const s = scene("name", W[14] - 0.12, null, { g: "dark" }), g = grp(s);
          say([[14, 15], [[16, "H"], 17, 18]]);
          say([[19, 20, 21], [22, 23, 24, 25, [26, "bar"]]]);
          const c = card(g, CX, 800, 900, 300);                         /* left 90, top 650 */
          const lg = logo(g, 90 + 110, 800, 132, "corner.svg", 0.5); lg.querySelector("img").style.filter = "invert(1)";
          fly(lg, W[14] - 0.1, { dx: -260, dy: -160, rot: -40, z: 300, s: 1.5, d: 0.6, land: "pop", bits: true });
          const name = txt(c, 220, 82, "", "font:700 46px Inter;letter-spacing:-0.03em"); typeInto(name, "Businesses in Corner", W[16] - 0.08, 0.62, { gain: -12 });
          rise(sub(c, 222, 148, "Shop Desk", "font-size:30px"), W[17], { y: 14, sfx: false });
          tag(c, 450, 166, "Beta", W[18], { fs: 22 });
          /* the two facts */
          const fact = (cx, ic, label) => { const f = card(g, cx, 1290, 420, 300); mk(f, "abs", `left:34px;top:34px;width:70px;height:70px;border-radius:18px;background:#26272b;${flexc}`, ico(ic, 36));
            sub(f, 124, 52, label, "font-size:30px"); return f; };
          const live = fact(305, "calendar", "Live"), price = fact(775, "tag", "Price");
          link(g, [[540, 950], [540, 1060], [305, 1060], [305, 1140]], W[19] - 0.05, { d: 0.4 });
          fly(live, W[20] - 0.12, { dx: -220, dy: 240, rot: -9, z: 240, d: 0.62 });
          const nov = txt(live, 36, 150, "Tue&nbsp;", "font:800 92px 'Inter Tight';letter-spacing:-0.04em;line-height:1.08em");
          const day = mk(nov, "", "display:inline-block;vertical-align:top"); roll(day, 10, W[20] + 0.3, W[23] - W[20] - 0.2, { sep: "", from: 1 });
          link(g, [[540, 950], [540, 1060], [775, 1060], [775, 1140]], W[23] - 0.05, { d: 0.4 });
          fly(price, W[24] - 0.1, { dx: 220, dy: 240, rot: 9, z: 240, d: 0.6 });
          const fr = txt(price, 36, 150, "Free", "font:800 92px 'Inter Tight';letter-spacing:-0.04em;color:" + ORANGE);
          pop(fr, W[26] - 0.04, { from: 1.5, sfx: "ding", gain: -6, d: 0.3 });
          bits(g, 775 - 210 + 36 + 100, 1290 - 150 + 200, W[26] + 0.02, { n: 14, speed: 520 });
          /* the camera starts on the header, then tips down to the facts as they arrive */
          cam(W[14], { y: 170, z: 90 }, 0.01);
          cam(W[19] - 0.15, { y: -40, z: 0, rx: 3 }, 1.0);
          cam(W[24] - 0.1, { ry: -3 }, 1.0);
        }
