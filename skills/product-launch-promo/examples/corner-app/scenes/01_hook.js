        /* 01 hook: Corner just opened its doors to businesses, and most of your competitors haven't noticed. */
        mark("corner.svg", "Corner", { invert: true });
        {
          const s = scene("app", 0, null, { g: "light" }), g = grp(s);
          say([[[0, "H"], 1, 2], [3, 4, 5, 6]], { icon: img(LG("corner.svg"), 100) });
          /* the Corner app (card: left 80, top 710): the camera stands it up out of the dark of the first frame */
          const c = card(g, CX, 1090, 920, 760);
          const side = panel(c, 20, 20, 330, 720);
          [["globe", "Explore"], ["search", "Search"], ["tag", "Saved"]].forEach(([ic, t], i) => {
            const r = mk(side, "abs", `left:16px;top:${30 + i * 92}px;width:300px;height:70px;display:flex;align-items:center;gap:18px`, ico(ic, 36) + `<span style="font:600 30px Inter;color:${TH().ink}">${t}</span>`);
            fly(r, 0.25 + i * 0.1, { dx: -120, dy: 0, rot: 0, z: 0, s: 0.96, d: 0.5, sfx: false }); });
          mk(side, "abs", `left:22px;right:22px;top:318px;height:2px;background:${TH().line}`);
          const hi = txt(c, 400, 250, "", "font:700 44px Inter;letter-spacing:-0.025em"); typeInto(hi, "What are you after?", 0.5, 0.6, { gain: -12 });
          const box = mk(c, "abs", `left:400px;top:340px;width:480px;height:96px;border-radius:24px;border:2px solid ${TH().line}`); skel(box, 28, 38, 260, 18); rise(box, 0.95, { y: 20, sfx: false });
          [[500, 420], [540, 360], [580, 300]].forEach(([y, w], i) => rise(skel(c, 400, y, w), 1.05 + i * 0.08, { y: 14, sfx: false }));
          /* "opened its doors": Shop Desk arrives. Its tile flies in from outside the app and docks in the sidebar. */
          const lab = mk(side, "abs", `left:96px;top:346px;height:84px;display:flex;align-items:center;font:700 31px Inter;color:${TH().ink};white-space:nowrap`, "Shop Desk");
          rise(lab, W[4] + 0.12, { y: 0, sfx: false });
          const hub = tile(g, 80 + 20 + 50, 710 + 20 + 388, 64, ico("store", 36));
          fly(hub, W[4] - 0.3, { dx: 560, dy: -420, rot: 38, z: 320, s: 2.2, d: 0.6, land: "pop", bits: { n: 12, speed: 460 } });
          ring(side, 10, 346, 310, 84, W[6] - 0.05);
          cam(W[4] - 0.25, { x: 160, y: -30, z: 150, ry: 6 }, 0.9);
        }
        {
          const s = scene("unclaimed", W[7] - 0.06, null), g = grp(s);
          say([[7, 8, 9, 10], [11, 12, [13, "k"]]]);
          const status = (t) => `<span style="font:600 26px Inter;color:${TH().sub}">${t}</span>`;
          const L = listCard(g, CX, 1090, 900, [
            { icon: ico("store", 34), title: "Your business", sub: "On Corner", right: status("Not claimed") },
            { icon: ico("store", 34), title: "Competitor", sub: "On Corner", right: status("Not claimed") },
            { icon: ico("store", 34), title: "Competitor", sub: "On Corner", right: status("Not claimed") },
            { icon: ico("store", 34), title: "Competitor", sub: "On Corner", right: status("Not claimed") },
          ], { head: "Shop Desk", rowH: 112 });
          L.enter(W[7] - 0.04, 0.08);
          L.focus(1, W[11] - 0.05); L.focus(2, W[12] - 0.05); L.focus(3, W[13] - 0.05);
          L.scan(W[12], 0.7);
          /* "haven't noticed": the competitors go quiet and the outline comes back to you */
          tl.to(L.rows.slice(1), { opacity: 0.42, duration: 0.3, ease: "power2.out" }, WE[13] - 0.1);
          L.focus(0, WE[13] - 0.02);
          cam(W[11] - 0.1, { ry: -5, x: -30, y: 20 }, 1.4);
        }
