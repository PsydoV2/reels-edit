        /* ============ 11 · And since it's text, you can simply ask: Make this movement softer. Swap the color. Slow that bit down. And everything updates itself. ============ */
        {
          const t0 = W[103] - 0.2, t1 = W[126] - 0.2, s = scene(11, t0, t1 + 0.25);
          label(t0, "11 · CHANGES");
          const tX = [Math.min(WE[114] + 0.08, W[115] - 0.1), Math.min(WE[117] + 0.08, W[118] - 0.1), Math.min(WE[121] + 0.08, W[122] - 0.1)];
          /* the chat */
          const CX = 90, CY = 186, CW = 830, CH = 790;
          const chat = mk(s, "cream", `left:${CX}px;top:${CY}px;width:${CW}px;height:${CH}px;overflow:hidden`); flyIn(chat, t0 + 0.04, 0.5);
          mk(chat, "abs", "left:34px;top:26px;width:52px;height:52px", '<img src="assets/mark.svg" alt="" style="width:52px;height:52px" />'); mk(chat, "abs", "left:102px;top:18px;font:400 54px 'Helvetica Neue', Helvetica, Arial, sans-serif;color:#201d18", "Assistant"); mk(chat, "abs", "left:0;right:0;top:102px;height:1px;background:#e0dacb");
          const reqs = [[111, 114, "Softened the movement."], [115, 117, "Swapped the color."], [118, 121, "Slowed that bit down."]];
          const hi0 = mk(chat, "abs", "left:38px;top:128px;width:40px;height:40px", '<img src="assets/mark.svg" alt="" style="width:40px;height:40px" />'); pop(hi0, t0 + 0.45, 0.3);
          const m0 = mk(chat, "abs", "left:94px;top:120px;font:500 38px Inter;color:#201d18;line-height:54px;letter-spacing:-0.02em;white-space:pre"); typeInto(m0, "Here’s the first cut.\nAnything to change?", t0 + 0.55, 0.9);
          const fc = mk(chat, "abs", "left:94px;top:244px;height:64px;border-radius:16px;border:2px solid #dcd5c5;background:#fffdf7;font:600 26px 'JetBrains Mono',monospace;color:#3a362f;line-height:60px;padding:0 22px 0 60px;white-space:nowrap", `<span style="position:absolute;left:18px;top:17px;width:28px;height:28px;border-radius:7px;background:${ACC}"></span>scene.html`); pop(fc, t0 + 1.25, 0.3, 0.6);
          /* the preview it changes */
          const PX = 970, PY = 186, PW = 860, PH = 790;
          const pv = win(s, PX, PY, PW, PH, "preview"); flyIn(pv, t0 + 0.12, 0.5);
          const st = mk(pv, "abs", "left:0;top:54px;right:0;height:330px;overflow:hidden;background:#000"); mk(st, "abs", "inset:0;background-image:radial-gradient(rgba(255,255,255,.28) 2px,transparent 2.5px);background-size:44px 44px");
          mk(st, "abs", "left:90px;top:276px;width:680px;height:5px;border-radius:5px;background:rgba(255,255,255,.3)");
          const gh = [0, 1, 2].map((k) => mk(st, "abs", `left:90px;top:100px;width:150px;height:150px;border-radius:20px;background:#fff;opacity:${k ? 0 : 1}`));
          let t = t0 + 0.6, dir = 1; const runs = [];
          while (t < t1 + 0.2) { const d = t >= tX[2] ? 1.7 : t >= tX[0] ? 0.72 : 0.6, ease = t >= tX[0] ? "power3.inOut" : "steps(5)"; runs.push([t, d, dir, ease]); t += d + (t >= tX[0] ? 0.03 : 0.1); dir = -dir; }
          gh.forEach((q, k) => runs.forEach(([tt, d, dr, ease]) => tl.to(q, { x: dr > 0 ? 530 : 0, duration: d, ease }, tt + k * 0.045)));
          tl.to(gh[1], { opacity: 0.32, duration: 0.2 }, tX[0]); tl.to(gh[2], { opacity: 0.14, duration: 0.2 }, tX[0]);
          tl.to(gh, { backgroundColor: ACC, boxShadow: "0 0 50px rgba(255,95,26,.9)", duration: 0.16 }, tX[1]);
          const slow = mk(st, "abs mono", `right:26px;top:22px;height:50px;border-radius:25px;border:3px solid ${ACC};color:${ACC};font:700 26px 'JetBrains Mono';line-height:44px;padding:0 20px;box-shadow:0 0 24px rgba(255,95,26,.5)`, "0.4×"); pop(slow, tX[2], 0.3);
          const chips = [["ease", "steps(5)", "power3.inOut"], ["fill", "#ffffff", "#ff6a1f"], ["speed", "1.0×", "0.4×"]].map(([k, a, b], i) => {
            const c = mk(pv, "abs mono", `left:44px;top:${414 + i * 98}px;width:772px;height:78px;border-radius:18px;border:2px solid rgba(255,255,255,.18);background:rgba(255,255,255,.04);font:500 34px 'JetBrains Mono';line-height:74px`);
            mk(c, "abs", "left:28px;top:0;color:rgba(255,255,255,.5)", k); const va = mk(c, "abs", "right:28px;top:0;color:#fff", a), vb = mk(c, "abs", `right:28px;top:0;color:${ACC};text-shadow:0 0 20px rgba(255,95,26,.7);font-weight:700`, b);
            gsap.set(vb, { opacity: 0 }); tl.to(va, { rotationX: 90, opacity: 0, duration: 0.12, ease: "power2.in" }, tX[i]); tl.fromTo(vb, { rotationX: -90, opacity: 0 }, { rotationX: 0, opacity: 1, duration: 0.2, ease: "back.out(2)" }, tX[i] + 0.1);
            tl.to(c, { borderColor: ACC, boxShadow: "0 0 40px rgba(255,95,26,.6)", duration: 0.1 }, tX[i]); tl.to(c, { borderColor: "rgba(255,95,26,.5)", boxShadow: "0 0 0 rgba(255,95,26,0)", duration: 0.5 }, tX[i] + 0.3); return c; });
          cometTo(t0 + 0.1, CX + CW + 26, CY + 60, 0.4);
          reqs.forEach(([a, z, rep], k) => {
            const y = 334 + k * 152;
            const bub = mk(chat, "abs", `right:30px;top:${y}px;height:78px;border-radius:39px;background:#e8e2d3;font:500 40px Inter;color:#201d18;line-height:76px;padding:0 30px;white-space:nowrap;letter-spacing:-0.025em`); gsap.set(bub, { opacity: 0 });
            tl.fromTo(bub, { opacity: 0, scale: 0.6, transformOrigin: "100% 100%" }, { opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2.2)" }, W[a] - 0.1);
            for (let i = a; i <= z; i++) typeInto(bub, (i > a ? " " : "") + TX[i], W[i] - 0.03, Math.min(0.2, ((W[i + 1] || W[i] + 0.3) - W[i]) * 0.7));
            const sp = mk(chat, "abs", `left:38px;top:${y + 92}px;width:36px;height:36px`, '<img src="assets/mark.svg" alt="" style="width:36px;height:36px" />'); gsap.set(sp, { opacity: 0 }); tl.set(sp, { opacity: 1 }, WE[z] - 0.15); tl.fromTo(sp, { rotation: 0 }, { rotation: 540, duration: 1.2, ease: "power2.out", immediateRender: false }, WE[z] - 0.15);
            const rp = mk(chat, "abs", `left:90px;top:${y + 88}px;font:500 34px Inter;color:#5d584e;white-space:nowrap`, rep + ` <span style="color:${ACC};font-weight:800">✓</span>`); tl.fromTo(rp, { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: 0.2, ease: "power3.out" }, tX[k] + 0.08);
            /* the comet carries each request across to the setting it changes */
            cometTo(W[a] - 0.14, CX + CW - 16, CY + y + 39, 0.14); cometTo(tX[k] - 0.2, PX + PW - 60, PY + 414 + k * 98 + 39, 0.2, { c: [960, CY + y - 120], ease: EI }); splat(tX[k], PX + PW - 60, PY + 414 + k * 98 + 39, 26, 1.1); shake(pv, tX[k] + 0.01, 8);
          });
          /* "And everything updates itself." */
          const scan = mk(pv, "abs", `left:30px;top:404px;width:800px;height:6px;border-radius:6px;background:${ACC};box-shadow:0 0 30px ${ACC}, 0 0 80px ${ACC}`); gsap.set(scan, { opacity: 0 }); tl.set(scan, { opacity: 1 }, W[123] - 0.05); tl.fromTo(scan, { y: 0 }, { y: 300, duration: 0.5, ease: "power2.inOut", immediateRender: false }, W[123] - 0.05); tl.to(scan, { opacity: 0, duration: 0.15 }, W[123] + 0.45);
          tl.to(chips, { x: 14, duration: 0.07, yoyo: true, repeat: 3, stagger: 0.05 }, W[123]);
          const rw = line(s, PX + 40, PY + PH - 150, 118, [{ t: "UPDATED", c: "a", at: W[124] - 0.03 }, { t: " ✓", c: "w", at: W[124] + 0.2 }], { css: ";z-index:3" });
          splat(W[124] + 0.02, PX + 300, PY + PH - 90, 34, 1.3); cometTo(W[124] - 0.18, PX + 40, PY + PH - 40, 0.16);
          dropOut(chat, t1 - 0.2, -11, 0.4); dropOut(pv, t1 - 0.16, 12, 0.4); dropOut(rw.box, t1 - 0.18, 6, 0.4); cometTo(t1 - 0.2, 300, 300, 0.3);
        }
