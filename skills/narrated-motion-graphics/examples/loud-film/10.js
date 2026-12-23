        /* ============ 10 · So rather than layers, keyframes, curve tweaking, export, it's words, code, film. Done. ============ */
        {
          const t0 = W[90] - 0.2, t1 = W[103] - 0.2, tx = W[98] - 0.02, s = scene(10, t0, t1 + 0.1);
          label(t0, "10 · THE OLD WAY"); label(tx, "10 · THE NEW WAY");
          const hd1 = line(s, 110, 168, 150, [{ t: "THE OLD WAY", c: "b", at: W[90] - 0.03 }]);
          /* a tower of steps that gets taller and less steady */
          const tower = mk(s, "abs", "left:150px;top:0;width:720px;height:1080px"); const items = [["LAYERS", 93], ["KEYFRAMES", 94], ["CURVE TWEAKING", 95], ["EXPORT", 97]], rws = [];
          items.forEach(([nm, i], k) => { const r = mk(tower, "row", `left:${[0, 16, -12, 24][k]}px;top:${862 - k * 124}px;width:700px;height:108px;font-size:68px;line-height:104px;padding-left:96px`, nm);
            mk(r, "abs mono", `left:26px;top:0;font:700 24px 'JetBrains Mono';color:${BLUE};line-height:102px`, "0" + (k + 1)); mk(r, "abs mono", `right:22px;top:32px;height:40px;border-radius:20px;border:2px solid ${BLUE};color:${BLUE};font:700 18px 'JetBrains Mono';letter-spacing:.14em;line-height:36px;padding:0 16px`, "BY HAND");
            gsap.set(r, { opacity: 0 }); tl.set(r, { opacity: 1 }, W[i] - 0.22); tl.fromTo(r, { y: -1000, rotation: k % 2 ? 9 : -8 }, { y: 0, rotation: [0, -2, 1.6, -3.2][k], duration: 0.46, ease: "bounce.out", immediateRender: false }, W[i] - 0.22); rws.push(r); });
          tl.to(tower, { rotation: 2.2, transformOrigin: "50% 90%", duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: 3 }, W[97]);
          shake(s, W[94] - 0.06, 16); ring(W[94] - 0.06, 500, 790, 520, 0.5, BLUE); splat(W[94] - 0.06, 500, 800, 30, 1.2, BLUE);
          const kl = mk(s, "abs mono", "left:1010px;top:330px;font:700 28px 'JetBrains Mono';letter-spacing:.18em;color:rgba(255,255,255,.75)", "KEYFRAMES SET BY HAND"); fade(kl, W[92], 0.2);
          const kn = mk(s, "hero b", "left:1000px;top:372px;font-size:360px;text-align:left", "0"); fade(kn, W[92], 0.2);
          const marks = [[W[92], 0], [W[93] - 0.05, 48], [W[94] - 0.05, 212], [W[95] - 0.05, 460], [W[97] - 0.05, 640]];
          ticks.push((T) => { if (T < t0 || T > t1 + 0.2) return; let v = 0; for (let k = 1; k < marks.length; k++) if (T >= marks[k][0]) v = marks[k - 1][1] + (marks[k][1] - marks[k - 1][1]) * EO(clamp((T - marks[k][0]) / 0.36)); kn.textContent = String(Math.round(v)); });
          cometTo(t0 + 0.05, 930, 240, 0.35); items.forEach(([nm, i], k) => cometTo(W[i] - 0.2, 890, 862 - k * 124 + 54, 0.18));
          /* "it's": one cut */
          cometTo(tx - 0.2, 40, 1010, 0.18); slash(tx, 40, 1010, 1010, 230); flash(tx + 0.05, 0.16); shake(s, tx + 0.06, 20);
          rws.forEach((r, k) => tl.to(r, { keyframes: [{ x: (k % 2 ? 1 : -1) * 120, y: -90, rotation: (k % 2 ? 1 : -1) * 16, duration: 0.14, ease: "power2.out" }, { x: (k % 2 ? 1 : -1) * 420, y: 1100, rotation: (k % 2 ? 1 : -1) * 70, duration: 0.5, ease: "power2.in" }] }, tx + 0.07 + (3 - k) * 0.025));
          dropOut(kn, tx + 0.1, 14, 0.4); dropOut(kl, tx + 0.08, -8, 0.4); dropOut(hd1.box, tx + 0.06, -6, 0.4);
          const grp = mk(s, "abs", "inset:0");
          const hd2 = line(grp, 110, 168, 150, [{ t: "THE NEW WAY", c: "a", at: tx + 0.14 }]);
          const pills = [["WORDS", 99, 130, 500], ["CODE", 100, 740, 390], ["FILM", 101, 1240, 540]].map(([nm, i, x, w], k) => { const p = mk(grp, "pill", `left:${x}px;top:470px;width:${w}px;height:196px;font-size:136px;line-height:186px;border-radius:40px`, nm); pop(p, W[i] - 0.06, 0.34, 0.2); splat(W[i] - 0.02, x + w, 568, 26, 1.1); shake(grp, W[i] - 0.02, 8);
            if (k) { const x0 = [0, 630, 1130][k]; const a = svg(grp, 0, 0, 1920, 1080, `<path class="o" d="M${x0 + 8},568 H${x - 14} m-26,-24 l26,24 l-26,24" style="stroke-width:10"/>`); stroke(a.firstChild, W[i] - 0.2, 0.14, "none"); cometTo(W[i] - 0.2, x - 10, 568, 0.14, { ease: LIN }); }
            else cometTo(W[i] - 0.22, x, 568, 0.16); cometTo(W[i] - 0.02, x + w, 568, 0.12); return p; });
          /* Done. */
          const td = W[102] - 0.03;
          tl.to(grp, { y: -180, scale: 0.6, transformOrigin: "960px 380px", duration: 0.28, ease: "power3.inOut" }, td - 0.2);
          const dn = hero(s, [{ t: "DONE.", c: "a", at: td, sy: 3.6, stagger: 0.028 }], { maxW: 1340, maxH: 520, y: 700 });
          cometTo(td - 0.2, 960, 720, 0.2, { ease: EI }); splat(td + 0.04, 960, 720, 70, 1.8); ring(td + 0.04, 960, 720, 860, 0.6); flash(td + 0.02, 0.24); shake(s, td + 0.05, 22); lens.push([td, t1, 960, 700, 520]);
          const wd = (meas("DONE.") * dn.size) / 100; cometTo(td + 0.4, 960 - wd / 2, 700 + dn.size * 0.52, 0.16); const ul = bar(s, 960 - wd / 2, 700 + dn.size * 0.5, wd, 14); cometTo(td + 0.56, 960 + wd / 2, 700 + dn.size * 0.52, 0.3, { ease: EO }); tl.to(ul, { scaleX: 1, duration: 0.3, ease: "power3.out" }, td + 0.56);
          /* out: straight through the O */
          tl.to([grp, ul], { opacity: 0, duration: 0.1 }, t1 - 0.2); tl.to(dn.box, { scale: 22, duration: 0.24, ease: "power3.in", transformOrigin: "33.5% 52%" }, t1 - 0.2); tl.to(dn.box, { opacity: 0, duration: 0.06 }, t1 - 0.02);
        }
