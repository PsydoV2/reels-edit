        /* 05 profile: Add your description, your policies, and a product feed with prices and stock.
           Pass the ID check and you get a blue check. */
        {
          const s = scene("profile", W[64] - 0.12, null, { g: "light" }), g = grp(s);
          say([[64, 65, [66, "k"]], [67, 68]]);
          const c = card(g, CX, 1080, 900, 700);                       /* left 90, top 730 */
          txt(c, 50, 46, "Business profile", "font:700 40px Inter;letter-spacing:-0.025em");
          const F = [["Description", "Small-batch coffee, roasted every morning.", W[66] - 0.05, 0.75], ["Return policy", "Free returns within 30 days.", W[68] - 0.05, 0.55], ["Delivery policy", "", 0, 0]];
          F.forEach(([lab, v, t, d], i) => { const fw = mk(c, "abs", `left:0;top:0;width:900px;height:700px`); field(fw, 50, 130 + i * 160, 800, lab, v, t, d);
            fly(fw, W[64] - 0.04 + i * 0.09, { dy: 90, rot: 0, z: 0, s: 1, d: 0.5, sfx: i ? false : "swish" }); });
          ring(c, 50, 168, 800, 70, W[66] - 0.12, { r: 18 });
          const r2 = ring(c, 50, 328, 800, 70, W[67] - 0.06, { r: 18 });
          const saved = mk(c, "abs", `left:50px;top:612px;display:flex;align-items:center;gap:12px;font:600 26px Inter;color:${TH().sub}`, `<span style="width:30px;height:30px;border-radius:50%;background:${TH().ink};display:inline-block"></span>Saved`);
          rise(saved, WE[68] - 0.1, { y: 12, sfx: "tick", gain: -10 });
          cam(W[64], { y: 90, z: 60 }, 0.01);
          cam(W[67] - 0.12, { y: -40, z: 30, rx: 2, ry: -3 }, 0.8);
        }
        {
          const s = scene("feed", W[69] - 0.06, null), g = grp(s);
          say([[69, 70, 71, [72, "H"]], [73, 74, 75, 76]], { hold: 0.55 });
          /* The storefront sends the feed: its tile, wired down into the card */
          const sh = tile(g, 860, 650, 120, ico("store", 64));
          fly(sh, W[69] - 0.02, { dx: 260, dy: -200, rot: 30, z: 300, s: 1.4, d: 0.58, land: "pop", bits: true });
          link(g, [[860, 712], [860, 800]], W[70], { d: 0.25, dot: false, period: 0.9 });
          const c = card(g, CX, 1150, 900, 700);                       /* left 90, top 800 */
          txt(c, 50, 46, "Product feed", "font:700 40px Inter;letter-spacing:-0.025em");
          mk(c, "abs", `right:48px;top:50px;display:flex;align-items:center;gap:12px;font:600 26px Inter;color:${TH().sub}`, "From your storefront");
          const hy = 136; sub(c, 70, hy, "Product", "font-size:24px"); sub(c, 520, hy, "Price", "font-size:24px"); sub(c, 680, hy, "Stock", "font-size:24px");
          const rows = [["House blend, 1 lb", 18, "In stock"], ["Dark roast, 1 lb", 19, "In stock"], ["Pour-over kit", 42, "Low"], ["Gift card", 25, "In stock"]];
          rows.forEach((r, i) => { const y = 186 + i * 124, row = mk(c, "abs", `left:40px;top:${y}px;width:820px;height:110px;border-top:2px solid ${TH().line}`);
            mk(row, "abs", `left:24px;top:28px;width:56px;height:56px;border-radius:14px;background:#f4f0ec;${flexc}`, ico(i === 3 ? "tag" : i === 2 ? "package" : "coffee", 30));
            txt(row, 100, 36, r[0], "font:600 30px Inter");
            const pr = txt(row, 480, 36, "", "font:700 30px Inter"); roll(pr, r[1], W[74] + i * 0.08, 0.45, { prefix: "$", sfx: i ? false : undefined });
            const st = txt(row, 640, 30, r[2], `font:600 24px Inter;padding:6px 16px;border-radius:12px;background:${r[2] === "Low" ? "#efe3d9" : TH().track};color:${TH().ink}`);
            pixelIn(row, W[71] + i * 0.12, { from: 34, d: 0.42 }); gsap.set(st, { opacity: 0 }); pop(st, W[76] + i * 0.08, { sfx: i ? false : "tick", gain: -8 }); });
          autoSfx(W[71], "pop", -8);
          scan(c, 900, 700, W[72] + 0.05, { d: 0.8 });
          cam(W[69], { x: -60, y: 120, ry: -5 }, 0.01);
          cam(W[71] - 0.1, { x: 0, y: -10, ry: 2, z: 40 }, 1.0);
        }
        {
          const s = scene("idcheck", W[77] - 0.06, null), g = grp(s);
          say([[77, 78, [79, "bar"], 80], [81, 82, 83, 84, [85, "k"], [86, "k"]]]);
          const c = card(g, CX, 1100, 900, 760);                       /* left 90, top 720 */
          avatar(c, 110, 110, 110, "Y");
          txt(c, 190, 64, "Your business", "font:700 44px Inter;letter-spacing:-0.025em");
          sub(c, 192, 126, "Shop Desk", "font-size:28px");
          mk(c, "abs", `left:40px;right:40px;top:210px;height:2px;background:${TH().line}`);
          sub(c, 52, 246, "Identity check", "font-size:28px;color:" + TH().ink + ";font-weight:700");
          [["id-card", "Government ID"], ["file-text", "Business registration"], ["badge-check", "Proof of authority"]].forEach(([ic, t], i) => { const y = 310 + i * 136;
            const r = mk(c, "abs", `left:0;top:${y}px;width:900px;height:110px`);
            mk(r, "abs", `left:48px;top:0;width:76px;height:76px;border-radius:18px;background:#f4f0ec;${flexc}`, ico(ic, 38));
            txt(r, 150, 18, t, "font:600 32px Inter"); fly(r, W[77] + i * 0.08, { dx: -140, dy: 0, rot: 0, z: 0, s: 0.97, d: 0.45, sfx: false });
            const k = tick(r, 820, 38, 48); pop(k, W[79 + i] + 0.05, { sfx: "tick", gain: -6 }); });
          scan(c, 900, 760, W[79] - 0.15, { dir: "y", d: 1.0 });
          /* "a blue check": the badge flies in and stamps down beside the name */
          const vb = bx(g, 90 + 560, 720 + 90, 56, 56, "", verified(56));
          fly(vb, W[85] - 0.28, { dx: 300, dy: -340, rot: 220, z: 320, s: 2.4, d: 0.6, land: "ding", bits: { cols: ["#2f80ed", ORANGE, TH().ink], n: 14, speed: 460 } });
          ring(c, 180, 50, 420, 120, W[86] - 0.04, { r: 24, sfx: false });
          cam(W[85] - 0.32, { z: 170, y: 210, x: 40, rx: -3 }, 0.8);
        }
