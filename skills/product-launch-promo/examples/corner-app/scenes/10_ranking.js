        /* 10 end: Claiming won't buy you a higher ranking. It makes sure Corner gets your details right. */
        {
          const s = scene("ranking", W[141] - 0.12, null, { g: "dark" }), g = grp(s);
          say([[[141, "H"], 142, 143, 144], [145, 146, 147]]);
          const L = listCard(g, CX, 1080, 900, [
            { icon: ico("store", 34), title: "Competitor", sub: "Recommended by Corner" },
            { icon: ico("store", 34), title: "You", sub: "Claimed, verified" },
            { icon: ico("store", 34), title: "Competitor", sub: "Recommended by Corner" } ], { head: "Ranking", rowH: 128, rank: true });
          L.enter(W[141] - 0.1, 0.08);
          ring(L.rows[1], 0, 0, 900 - 36 - 60, 128, W[141] + 0.25, { pad: -4, r: 20, sfx: false });
          /* "won't buy you a higher ranking": your row lifts toward the top and settles back where it was */
          L.order([1, 0, 2], W[142] - 0.02, 0.42);
          L.order([0, 1, 2], W[144] + 0.04, 0.45);
          gsap.set(tag(g, 790, 1123, "Not for sale", W[147], { fs: 30 }), { z: 8 });
          cam(W[142] - 0.1, { z: 90, rx: -3, ry: 3 }, 0.8);
        }
        {
          const s = scene("right", W[148] - 0.06, null), g = grp(s);
          say([[148, 149, 150, 151], [152, 153, 154, [155, "k"]]]);
          /* your details, each wired into Corner as it's named */
          const gpt = logo(g, 820, 1090, 220, "corner.svg", 0.52); gpt.querySelector("img").style.filter = "invert(1)";
          fly(gpt, W[148] - 0.04, { dy: 0, rot: -20, z: 400, s: 0.5, d: 0.6, sfx: false });
          [["file-text", "Description", 151], ["package", "Policies", 152], ["tag", "Prices and stock", 154], ["badge-check", "Blue check", 155]].forEach(([ic, t, w], i) => {
            const y = 790 + i * 200, d = card(g, 290, y, 440, 150);
            mk(d, "abs", `left:28px;top:39px;width:72px;height:72px;border-radius:18px;background:#26272b;${flexc}`, ico(ic, 38));
            txt(d, 122, 52, t, "font:700 32px Inter;letter-spacing:-0.02em");
            fly(d, W[w] - 0.16, { dx: -260, dy: 0, rot: -6, ry: -30, z: 160, s: 0.9, d: 0.5, sfx: i ? false : "swish" });
            link(g, [[510, y], [600, y], [600, 1090], [710, 1090]], W[w] - 0.06, { d: 0.32, dot: false, start: false });
            const k = tick(d, 400, 75, 42, ORANGE); pop(k, W[w] + 0.12, { sfx: "tick", gain: -7 }); });
          /* "right": Corner has it all */
          const ok = tick(g, 820 + 82, 1090 - 82, 64, ORANGE); pop(ok, WE[155] - 0.05, { sfx: "ding", gain: -5, from: 0.3 });
          bits(g, 820, 1090, WE[155] - 0.02, { n: 20, speed: 640 });
          ring(g, 710, 980, 220, 220, WE[155] - 0.06, { r: 58, pad: 10, sfx: false });
          cam(W[148], { x: 30, y: 30, z: -40 }, 0.01);
          cam(W[149], { x: 0, y: 0, z: 90, ry: -4 }, 2.4);
        }
