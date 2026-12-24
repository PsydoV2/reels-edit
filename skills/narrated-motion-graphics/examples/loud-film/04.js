        /* ============ 4 + 5 · You don't draw anything. You just write what you need. For example: "Make a friendly explainer…" ============ */
        {
          const t0 = W[22] - 0.2, t1 = W[47] - 0.12, s = scene(4, t0, t1 + 0.3);
          label(t0, "04 · THE INPUT"); label(W[32] - 0.1, "05 · THE REQUEST");
          const cam = mk(s, "abs", "inset:0;transform-style:preserve-3d");
          /* a: the refusal */
          const sz = Math.min(372, Math.floor(Math.min(1320 / meas("YOU DON'T"), 1320 / meas("ANYTHING.")) * 100));
          const hA = hero(cam, [{ t: "YOU DON'T", c: "w", at: W[22] - 0.03 }, { t: "DRAW", c: "b", at: W[24] - 0.03 }], { size: sz });
          const hB = hero(cam, [{ t: "YOU DON'T", c: "w" }, { t: "ANYTHING.", c: "b", at: W[25] - 0.03, sy: 3.6 }], { size: sz });
          gsap.set(hB.lines[0].el, { opacity: 0 }); tl.to(hA.lines[1].el, { y: 500, rotation: 9, opacity: 0, duration: 0.2, ease: "power2.in" }, W[25] - 0.12);
          cometTo(t0 + 0.05, 330, 300, 0.3); cometTo(W[25] - 0.1, 1590, 830, 0.16, { ease: EI }); splat(W[25] + 0.06, 1590, 830, 34, 1.3, BLUE); shake(cam, W[25] + 0.04, 12);
          const ta = W[26] - 0.14;
          dropOut(hA.box, ta, -7, 0.3); dropOut(hB.box, ta + 0.03, 8, 0.3);
          /* b: the composer · a real place to type */
          const CX = 340, CY = 420, CW = 1240, CH = 290;
          const greet = mk(cam, "abs", `left:0;top:${CY - 150}px;width:1920px;text-align:center;font:400 78px "Helvetica Neue", Helvetica, Arial, sans-serif;color:#fff;letter-spacing:-0.01em`, "What should it show?"); tl.fromTo(greet, { opacity: 0, y: 30, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "power3.out" }, ta + 0.2);
          const glg = logo(cam, 960 - 37, CY - 250, 74); tl.fromTo(glg, { scale: 0, rotation: -160 }, { scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)" }, ta + 0.12);
          const card = mk(cam, "cream", `left:${CX}px;top:${CY}px;width:${CW}px;height:${CH}px`); flyIn(card, ta + 0.06, 0.5);
          const ph = mk(card, "abs", "left:52px;top:40px;font:500 58px Inter;color:#a8a294;letter-spacing:-0.02em", "Write what you need…");
          const txt = mk(card, "abs", "left:52px;top:40px;right:52px;font:500 58px Inter;color:#201d18;line-height:80px;letter-spacing:-0.02em");
          tl.set(ph, { opacity: 0 }, W[28] - 0.04);
          const t1s = []; ["Write", " what", " you", " need."].forEach((wd, k) => t1s.push(...typeInto(txt, wd, W[28 + k] - 0.03, Math.min(0.2, (W[29 + k] || W[28 + k] + 0.3) - W[28 + k] - 0.04))));
          const caret = mk(txt, "", `display:inline-block;width:6px;height:62px;background:${ACC};vertical-align:-12px;margin-left:6px`); for (let k = 0; k < 40; k++) tl.set(caret, { opacity: k % 2 ? 0 : 1 }, ta + 0.5 + k * 0.26);
          mk(card, "abs", "left:44px;bottom:30px;width:60px;height:60px;border-radius:50%;border:2px solid #d9d3c4;color:#6f6a5f;font:400 40px Inter;text-align:center;line-height:52px", "+");
          mk(card, "abs", "left:122px;bottom:30px;height:60px;border-radius:30px;border:2px solid #d9d3c4;color:#6f6a5f;font:500 26px Inter;line-height:56px;padding:0 26px", "HTML  ·  video");
          mk(card, "abs", "right:132px;bottom:30px;height:60px;color:#6f6a5f;font:500 28px Inter;line-height:60px", "Draft&nbsp; ⌄");
          const send = mk(card, "abs", `right:44px;bottom:28px;width:66px;height:66px;border-radius:50%;background:${ACC};box-shadow:0 6px 24px rgba(255,95,26,.5)`, '<svg width="66" height="66" viewBox="0 0 66 66"><path d="M33 47V21M21 32l12-12 12 12" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>');
          cometTo(ta + 0.1, 250, 540, 0.4); lens.push([ta + 0.3, t1, 960, 560, 620]);
          /* 5: the same box grows; the full request goes in */
          const tb = W[32] - 0.14, PX = 210, PY = 330, PW = 1500, PH = 420;
          tl.to([greet, glg], { opacity: 0, y: -40, duration: 0.2, ease: "power2.in" }, tb);
          tl.to(card, { left: PX, top: PY, width: PW, height: PH, duration: 0.45, ease: "power3.inOut" }, tb + 0.04);
          tl.set(txt, { backgroundColor: "rgba(75,123,255,0.28)" }, tb + 0.04); tl.set(t1s, { display: "none" }, tb + 0.2); tl.set(txt, { backgroundColor: "rgba(0,0,0,0)" }, tb + 0.2);
          line(cam, PX + 4, PY - 118, 104, [{ t: "FOR EXAMPLE:", c: "w", at: W[32] - 0.03 }]);
          tl.set(txt, { fontSize: 66, lineHeight: "94px" }, tb + 0.2);
          const groups = { 36: 37, 39: 40, 41: 42, 44: 46 }; let cur = txt, endAt = -1;
          for (let i = 34; i <= 46; i++) {
            if (i > 34) { const sp = document.createElement("span"); sp.textContent = " "; sp.style.cssText = "display:none;white-space:pre"; (groups[i] || cur === txt ? txt.insertBefore(sp, caret) : cur.appendChild(sp)); tl.set(sp, { display: "inline" }, W[i] - 0.03); }
            if (groups[i]) { cur = document.createElement("span"); cur.style.cssText = "border-radius:12px;padding:0 12px 4px;margin:0 -12px"; txt.insertBefore(cur, caret); endAt = groups[i]; const gq = cur; tl.set(gq, { backgroundColor: ACC, color: "#170800", boxShadow: "0 0 34px rgba(255,95,26,.5)" }, WE[endAt] + 0.02); }
            const holder = document.createElement("span"); (cur === txt ? txt.insertBefore(holder, caret) : cur.appendChild(holder));
            typeInto(holder, TX[i], W[i] - 0.03, Math.min(0.24, (W[i + 1] - W[i]) * 0.7));
            if (i === endAt) cur = txt;
          }
          /* what each phrase means, shown as it is typed */
          const tile = (k, at) => { const e = mk(cam, "win wire", `left:${PX + k * 520}px;top:${PY + PH + 46}px;width:460px;height:190px;border-radius:26px`); pop(e, at - 0.05, 0.36, 0.4); tl.to(e, { borderColor: ACC, boxShadow: "0 0 40px rgba(255,95,26,.7)", duration: 0.12 }, at); tl.to(e, { borderColor: "#fff", boxShadow: "0 0 26px rgba(255,255,255,.3)", duration: 0.5 }, at + 0.7); cometTo(at - 0.2, PX + k * 520 + 460, PY + PH + 46, 0.2); splat(at, PX + k * 520 + 460, PY + PH + 46, 18, 0.8); return e; };
          const k1 = tile(0, W[39]), aa = mk(k1, "hero", "left:74px;top:6px;font-size:168px;text-transform:none"); const A = letters(aa, "Aa");
          tl.to(A[0], { scaleY: 1.5, scaleX: 0.72, duration: 0.3, ease: "sine.inOut", yoyo: true, repeat: 11 }, W[39] + 0.1); tl.to(A[1], { scaleX: 1.6, scaleY: 0.7, duration: 0.36, ease: "sine.inOut", yoyo: true, repeat: 9 }, W[39] + 0.2);
          mk(k1, "abs mono", "left:250px;top:76px;font:700 24px 'JetBrains Mono';letter-spacing:.14em;color:#fff", "DANCING<br>LETTERS");
          const k2 = tile(1, W[41]); const dg = svg(k2, 0, 0, 454, 184, '<path class="o" d="M110,92 H196 M286,92 H344 V50 M344,92 V134"/>');
          [[40, 62, 70], [196, 62, 90], [344, 20, 80], [344, 104, 80]].forEach(([x, y, w], i) => { const n = mk(k2, "abs", `left:${x}px;top:${y}px;width:${w}px;height:60px;border-radius:16px;border:3px solid ${i ? "#fff" : ACC};background:${i ? "#000" : ACC}`); pop(n, W[41] + 0.08 + i * 0.09, 0.3); tl.to(n, { boxShadow: "0 0 30px rgba(255,95,26,.9)", borderColor: ACC, duration: 0.3, yoyo: true, repeat: 7 }, W[41] + 0.3 + i * 0.2); });
          stroke(dg.firstChild, W[41] + 0.1, 0.5);
          const k3 = tile(2, W[44]); const vf = mk(k3, "abs", "left:60px;top:28px;width:330px;height:130px");
          mk(vf, "abs", `left:0;top:0;width:34px;height:34px;border:4px solid ${ACC};border-right:0;border-bottom:0`); mk(vf, "abs", `right:0;top:0;width:34px;height:34px;border:4px solid ${ACC};border-left:0;border-bottom:0`); mk(vf, "abs", `left:0;bottom:0;width:34px;height:34px;border:4px solid ${ACC};border-right:0;border-top:0`); mk(vf, "abs", `right:0;bottom:0;width:34px;height:34px;border:4px solid ${ACC};border-left:0;border-top:0`);
          const subj = mk(k3, "abs", "left:196px;top:62px;width:64px;height:64px;border:4px solid #fff;border-radius:14px");
          tl.fromTo(vf, { x: -44, scale: 0.86 }, { x: 44, scale: 1.08, duration: 0.9, ease: "sine.inOut", yoyo: true, repeat: 3 }, W[44]); tl.to(subj, { rotation: 180, duration: 3, ease: "none" }, W[44]);
          /* the band comes in on "dancing" */
          flash(W[39] - 0.04, 0.14); shake(cam, W[39] - 0.02, 10); ring(W[39] - 0.03, PX + 460, PY + PH + 46, 520, 0.5);
          /* "gentle camera moves": the whole set glides */
          tl.fromTo(cam, { rotationY: 0, rotationX: 0, scale: 1 }, { rotationY: -9, rotationX: 4, scale: 1.05, duration: W[44] - W[39], ease: "sine.inOut", immediateRender: false }, W[39]);
          tl.to(cam, { rotationY: 8, rotationX: -3, scale: 1.1, duration: t1 - W[44] - 0.1, ease: "sine.inOut" }, W[44]);
          /* send */
          const ts = t1 - 0.12;
          cometTo(ts - 0.26, 1640, 716, 0.24, { ease: EI }); tl.fromTo(send, { scale: 1 }, { scale: 0.74, duration: 0.07, yoyo: true, repeat: 1, immediateRender: false }, ts - 0.04);
          tl.set(capEl, { opacity: 0 }, ts + 0.1); tl.set(capEl, { opacity: 1 }, W[52] - 0.1);
          tl.set("#f-flood", { display: "block" }, ts); tl.fromTo("#f-flood", { clipPath: "circle(0px at 1640px 716px)" }, { clipPath: "circle(2400px at 1640px 716px)", duration: 0.24, ease: "power2.in" }, ts);
        }
