        /* 03 million: One point two million people use Corner every week, and more of them ask it what to buy. */
        {
          const s = scene("million", W[27] - 0.12, null, { g: "light" }), g = grp(s);
          say([[27, 28, 29, [30, "H"]], [31, 32, 33, 34, 35]]);
          const c = card(g, CX, 790, 900, 320);                        /* left 90, top 630 */
          sub(c, 56, 44, "People using Corner", "font-size:30px");
          const n = txt(c, 52, 96, "0", "font:800 112px 'Inter Tight';letter-spacing:-0.045em");
          roll(n, 1200000, W[27], W[31] - W[27] + 0.15);
          sub(c, 58, 246, "every week", `font-size:30px;color:${TH().ink};font-weight:600`);
          /* the week: seven days that light up in turn on "every week" */
          ["M", "T", "W", "T", "F", "S", "S"].forEach((d, i) => { const x = 486 + i * 56, dot = bx(c, x, 262, 40, 40, `border-radius:12px;background:${TH().track};${flexc};font:700 20px Inter;color:${TH().sub}`, d);
            tl.to(dot, { background: TH().ink, color: "#ffffff", duration: 0.12, ease: "none" }, W[34] + i * 0.05); });
          autoSfx(W[34], "tick", -10);
          sub(c, 58, 286, "Example number", "font-size:20px;opacity:.8");
          /* the people: a fan of real questions, standing in depth */
          const Q = [["A", "Best running shoes for flat feet?"], ["J", "Plumber open now near me"], ["M", "Gift ideas for my mom"], ["R", "Cheap flights to Rome in May"], ["K", "Coffee subscription worth it?"]];
          fan(g, CX, 1330, 5, 250, 320, (k, i) => { avatar(k, 56, 58, 60, Q[i][0]);
            mk(k, "abs", `left:26px;top:112px;width:200px;font:600 27px/1.3 Inter;color:${TH().ink};letter-spacing:-0.01em`, Q[i][1]);
            skel(k, 26, 252, 170, 14); skel(k, 26, 280, 110, 14); }, W[31] - 0.08, { spread: 21, R: 720, gap: 0.08 });
          cam(W[31] - 0.1, { ry: -8, y: -70, rx: 4 }, 1.4);
          cam(W[34] - 0.1, { ry: 5, y: -50, z: 50 }, 1.3);
        }
        {
          const s = scene("ask", W[36] - 0.06, null), g = grp(s);
          say([[36, 37, 38, 39], [40, 41, 42, 43, [44, "k"]]]);
          const c = card(g, CX, 1090, 900, 820);                       /* left 90, top 680 */
          bubble(c, 300, 50, 560, "Best espresso machine under $500?", { me: true, t: W[36] - 0.02 });
          pop(txt(c, 44, 200, ico("sparkles", 34), ""), W[37], { sfx: false });
          const rows = [["Linden One", 449], ["Moka Mini", 389], ["Harbor Classic", 499]].map(([t, pr], i) => {
            const r = panel(c, 40, 270 + i * 165, 820, 145);
            mk(r, "abs", `left:22px;top:22px;width:100px;height:100px;border-radius:18px;background:${TH().card};${flexc}`, ico("coffee", 50));
            txt(r, 150, 30, t, "font:700 30px Inter;letter-spacing:-0.015em");
            txt(r, 150, 78, "★★★★★", `font:500 22px Inter;color:${TH().ink};letter-spacing:2px`);
            const p = txtR(r, 30, 26, "", "font:700 38px Inter"); roll(p, pr, W[38] + 0.16 + i * 0.08, 0.5, { prefix: "$", sfx: i ? false : undefined });
            pixelIn(r, W[38] + i * 0.1, { from: 40, d: 0.4 });
            return r; });
          autoSfx(W[38], "pop", -8);
          /* "buy": the top result gets the outline and the cart button is pressed */
          const buy = button(rows[0], 600, 82, 190, 50, ico("shopping-cart", 24).replace("display:block", "display:block;margin-right:8px;filter:invert(1)") + "Buy", { });
          gsap.set(buy, { opacity: 0 }); tl.to(buy, { opacity: 1, duration: 0.2 }, W[42]);
          ring(c, 40, 270, 820, 145, W[44] - 0.08);
          const cu = cursor(g, 900, 1500, W[42] - 0.2); cu.to(90 + 40 + 600 + 120, 680 + 270 + 82 + 30, W[42] - 0.15, 0.36); cu.click(W[44] + 0.06);
          buy.press(W[44] + 0.06, "Added");
          cam(W[40] - 0.12, { z: 100, y: 40, rx: -2 }, 1.0);
        }
