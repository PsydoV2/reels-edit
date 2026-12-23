        /* 07 agent: In the app, online stores can even launch an agent that answers customer questions inside Corner. */
        {
          const s = scene("agent", W[101] - 0.12, null, { g: "light" }), g = grp(s);
          say([[101, 102, 103, 104, 105], [106, 107, 108, 109, [110, "k"]]]);
          const c = card(g, CX, 1080, 900, 700);                       /* left 90, top 730 */
          const lg = logo(g, 90 + 92, 730 + 90, 84, "corner.svg", 0.5);
          fly(lg, W[101] - 0.1, { dx: -240, dy: -220, rot: -36, z: 300, s: 1.6, d: 0.58, land: "pop", bits: true });
          const ttl = txt(c, 156, 50, "", "font:700 38px Inter;letter-spacing:-0.02em"); typeInto(ttl, "Business agent", W[101], 0.45, { gain: -12 });
          rise(sub(c, 158, 100, "For online stores", "font-size:26px"), W[103] - 0.05, { y: 12, sfx: false });
          mk(c, "abs", `left:40px;right:40px;top:160px;height:2px;background:${TH().line}`);
          [["package", "Products and prices", 104], ["file-text", "Store policies", 105], ["message-square", "Preview answers", 107]].forEach(([ic, t, w], i) => {
            const r = mk(c, "abs", `left:0;top:${200 + i * 116}px;width:900px;height:96px`);
            mk(r, "abs", `left:48px;top:0;width:76px;height:76px;border-radius:18px;background:#f4f0ec;${flexc}`, ico(ic, 38));
            txt(r, 150, 20, t, "font:600 32px Inter");
            fly(r, W[w] - 0.16, { dx: -180, dy: 0, rot: 0, z: 0, s: 0.97, d: 0.45, sfx: false });
            const k = tick(r, 820, 38, 48); pop(k, W[w] + 0.12, { sfx: "tick", gain: -7 }); });
          autoSfx(W[104] - 0.16, "swish", -12);
          const pub = button(c, 50, 572, 800, 92, "Publish agent");
          const cu = cursor(g, 820, 1560, W[106] - 0.1); cu.to(560, 730 + 618, W[107] - 0.12, 0.45); cu.click(W[108] + 0.04);
          pub.press(W[108] + 0.04, "Live in Corner");
          bits(g, CX, 730 + 618, W[108] + 0.08, { n: 18, speed: 600 });
          ring(c, 50, 572, 800, 92, W[108] + 0.1, { r: 22, sfx: false });
          cam(W[104] - 0.2, { y: -20, rx: 2, ry: 3 }, 1.0);
          cam(W[107] - 0.1, { z: 120, y: -150, ry: 0 }, 0.8);
        }
        {
          const s = scene("agentchat", W[111] - 0.06, null), g = grp(s);
          say([[111, 112, 113, 114], [115, 116]]);
          const c = card(g, CX, 1080, 900, 760);                       /* left 90, top 700 */
          logo(c, 92, 90, 84, "corner.svg", 0.5);
          txt(c, 156, 50, "Your store", "font:700 38px Inter;letter-spacing:-0.02em");
          tag(c, 470, 76, "Business agent", null, { fs: 22 });
          mk(c, "abs", `left:40px;right:40px;top:150px;height:2px;background:${TH().line}`);
          bubble(c, 330, 196, 520, "Do you ship to Canada?", { me: true, t: W[112] - 0.05 });
          /* thinking, then the answer types out */
          const dots = mk(c, "abs", `left:50px;top:340px;display:flex;gap:10px`);
          [0, 1, 2].forEach((i) => { const d = mk(dots, "", `width:16px;height:16px;border-radius:50%;background:${TH().faint}`);
            tl.fromTo(d, { y: 0 }, { y: -10, duration: 0.18, ease: "power2.out", yoyo: true, repeat: 3, immediateRender: false }, W[113] + i * 0.08); });
          gsap.set(dots, { opacity: 0 }); tl.set(dots, { opacity: 1 }, W[113] - 0.05); tl.set(dots, { opacity: 0 }, W[114] - 0.1);
          const r = mk(c, "abs", `left:50px;top:330px;width:760px;font:500 34px/1.42 Inter;color:${TH().ink}`);
          typeInto(r, "Yes. Orders ship in 5 to 7 days, and returns are free within 30 days.", W[114] - 0.1, 1.1);
          /* where the answer came from: the store's own info, flying in under it */
          [["package", "Shipping info", W[115]], ["file-text", "Return policy", W[115] + 0.16]].forEach(([ic, t, at], i) => {
            const chip = mk(g, "abs", `left:${140 + i * 300}px;top:${700 + 560}px;width:280px;height:70px;border-radius:16px;background:#f4f0ec;display:flex;align-items:center;gap:12px;padding-left:18px;font:600 26px Inter;color:${TH().ink}`, ico(ic, 30) + t);
            fly(chip, at, { dy: 160, dx: i ? 80 : -80, rot: i ? 8 : -8, z: 200, s: 0.8, d: 0.5, sfx: i ? false : "swish" }); });
          sub(c, 52, 690, "Answers come from your store's own info", "font-size:24px");
          cam(W[112] - 0.1, { ry: -5, x: -20, y: 20 }, 2.4);
        }
