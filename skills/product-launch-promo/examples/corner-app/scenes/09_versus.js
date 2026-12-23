        /* 09 versus: You've got current prices and a blue check. They've got whatever Corner found online.
           The camera sits on your side first, then turns across to theirs. */
        {
          const s = scene("versus", W[127] - 0.12, null, { g: "light" }), g = grp(s);
          say([[127, 128, [129, "k"], 130], [131, 132, 133, 134]]);
          say([[135, 136, [137, "H"]], [138, 139, 140]]);
          const col = (cx, title, ltr) => { const c = card(g, cx, 1080, 430, 700); avatar(c, 74, 74, 80, ltr); txt(c, 132, 50, title, "font:700 34px Inter"); mk(c, "abs", `left:28px;right:28px;top:142px;height:2px;background:${TH().line}`); return c; };
          const you = col(305, "You", "Y");                             /* left 90, top 730 */
          [["House blend", 18], ["Dark roast", 19], ["Pour-over kit", 42]].forEach((r, i) => { const y = 180 + i * 120; txt(you, 34, y, r[0], "font:600 28px Inter");
            const p = txtR(you, 34, y, "", "font:700 30px Inter"); roll(p, r[1], W[129] + i * 0.1, 0.5, { prefix: "$", sfx: i ? false : undefined }); });
          const up = mk(you, "abs", `left:0;top:540px;width:430px;height:60px`); sub(up, 34, 10, "Updated today", "font-size:26px");
          rise(up, W[130], { y: 14, sfx: "tick" }); scan(you, 430, 700, W[130] + 0.05, { d: 0.6, sfx: false });
          const vb = bx(g, 90 + 262, 730 + 70, 42, 42, "", verified(42));
          fly(vb, W[133] - 0.24, { dx: 200, dy: -260, rot: 200, z: 300, s: 2.6, d: 0.55, land: "ding", bits: { cols: ["#2f80ed", ORANGE, TH().ink], n: 12 } });
          const them = col(775, "Competitor", "C");
          fly(them, W[135] - 0.12, { dx: 380, dy: 40, ry: 50, rot: 6, z: 220, s: 0.85, d: 0.62 });
          [["House blend", "$15"], ["Hours", "?"], ["Returns", "?"]].forEach((r, i) => { const y = 180 + i * 120, row = mk(them, "abs", `left:0;top:${y - 10}px;width:430px;height:60px`);
            txt(row, 34, 10, r[0], "font:600 28px Inter;color:" + TH().sub); txtR(row, 34, 10, r[1], "font:700 30px Inter;color:" + TH().faint);
            pixelIn(row, W[136] + i * 0.14, { from: 30, d: 0.6 }); });
          strike(them, 300, 196, 410, 196, W[139], { w: 6 });
          tag(them, 215, 580, "Found online", W[140], { fs: 24 });
          cam(W[127], { x: 160, ry: 8, z: 130, y: 40 }, 0.01);
          cam(W[135] - 0.2, { x: -120, ry: -6, z: 50, y: 20 }, 1.0);
        }
