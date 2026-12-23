        /* ============ 9 · After that, everything is drawn, frame by frame, thirty frames a second, into one film. ============ */
        {
          const t0 = W[75] - 0.2, t1 = W[90] - 0.2, tv = W[87] - 0.14, s = scene(9, t0, t1 + 0.1);
          label(t0, "09 · THE RENDER");
          const rows = mk(s, "abs", "inset:0;transform-style:preserve-3d");
          /* a: the render job */
          const rh = mk(rows, "abs", "left:0;top:0;width:1920px;height:1080px;transform-style:preserve-3d"); const rc = win(rh, 300, 150, 1320, 216, "render · scene.html"); flyIn(rc, t0 + 0.04, 0.45);
          /* the job starts big and centred, then moves up to make room for the frames */
          tl.fromTo(rh, { y: 250, scale: 1.4, transformOrigin: "960px 258px" }, { y: 0, scale: 1, duration: 0.42, ease: "power3.inOut" }, W[78] + 0.02);
          mk(rc, "abs", "left:44px;top:76px;font:700 46px Inter;color:#fff;letter-spacing:-0.02em", "Rendering");
          const cnt = mk(rc, "abs mono", `right:44px;top:80px;font:700 38px 'JetBrains Mono';color:${ACC};text-shadow:0 0 20px rgba(255,95,26,.6)`, "frame 0000 / 1890");
          const trk = mk(rc, "abs", "left:44px;top:156px;width:1232px;height:20px;border-radius:10px;background:rgba(255,255,255,.12);overflow:hidden"), pf = bar(trk, 0, 0, 1232, 20);
          const ra = W[75] + 0.12, rd = W[89] - 0.1 - ra; tl.to(pf, { scaleX: 1, duration: rd, ease: "none" }, ra);
          ticks.push((T) => { const u = clamp((T - ra) / rd); cnt.textContent = "frame " + String(Math.round(u * 1890)).padStart(4, "0") + " / 1890"; });
          cometTo(t0 + 0.05, 98, 589, 0.4); cometTo(ra, 500, 589, W[78] - ra, { ease: LIN }); cometTo(W[78] + 0.02, 760, 316, 0.42); cometTo(W[78] + 0.44, 1000, 316, W[82] - W[78] - 0.44, { ease: LIN });
          /* b: frame by frame */
          const strip = mk(rows, "abs", "left:0;top:432px;width:0;height:230px"); const NF = 18, SP = 380;
          for (let k = 0; k < NF; k++) { const f = mk(strip, "win wire", `left:${795 + (k - 1) * SP}px;top:0;width:330px;height:200px;border-radius:20px;border-width:3px`); const u = k / (NF - 1);
            mk(f, "hero", `left:0;top:14px;width:324px;font-size:72px;transform:scaleY(${1 + 1.2 * Math.max(0, 1 - u * 5)})`, "MOTION");
            mk(f, "abs", `left:${60 + u * 150}px;top:112px;width:60px;height:60px;border:5px solid ${ACC};border-radius:${50 - 44 * Math.min(1, u * 2.2)}%;transform:rotate(${u * 300}deg)`);
            mk(f, "abs mono", "left:0;top:206px;width:330px;text-align:center;font:500 18px 'JetBrains Mono';letter-spacing:.14em;color:rgba(255,255,255,.55)", "F " + String(412 + k).padStart(4, "0")); }
          tl.fromTo(strip, { opacity: 0, rotationY: 40, x: 600 }, { opacity: 1, rotationY: 0, x: 0, duration: 0.45, ease: "power3.out" }, W[78] + 0.12);
          const gate = mk(rows, "abs", `left:787px;top:424px;width:346px;height:216px;border-radius:26px;border:5px solid ${ACC};box-shadow:0 0 40px rgba(255,95,26,.7), inset 0 0 30px rgba(255,95,26,.2)`); pop(gate, W[79] - 0.1, 0.3, 1.5);
          const steps = [W[79], W[80], W[81], W[81] + 0.24]; let pos = 0;
          steps.forEach((t) => { pos += 1; tl.to(strip, { x: -pos * SP, duration: 0.15, ease: "power3.inOut" }, t - 0.05); tl.fromTo(gate, { scale: 1.1 }, { scale: 1, duration: 0.2, ease: "power2.out", immediateRender: false }, t + 0.08); });
          tl.to(strip, { x: -(pos + 11) * SP, duration: 1.05, ease: "power1.inOut" }, W[83] - 0.02); tl.to(strip, { filter: "blur(6px)", duration: 0.2, yoyo: true, repeat: 1, repeatDelay: 0.55 }, W[83]);
          /* c: thirty a second */
          const H30 = 290, od = mk(rows, "hero a", `left:150px;top:690px;height:${H30 * 0.93}px;font-size:${H30}px;text-align:left;clip-path:inset(2px -140px 2px -140px)`);
          [[3, 4], [0, 11]].forEach(([d, n], c) => { const col = mk(od, "", "display:inline-block;vertical-align:top"); for (let k = 0; k < n; k++) mk(col, "", `height:${H30 * 0.93}px`, String((d - (n - 1 - k) + 100) % 10)); tl.fromTo(col, { y: 0 }, { y: -(n - 1) * H30 * 0.93, duration: 0.5 + c * 0.14, ease: "power3.out" }, W[83] - 0.06); });
          gsap.set(od, { opacity: 0 }); tl.set(od, { opacity: 1 }, W[83] - 0.06);
          const fps = line(rows, 478, 716, 118, [{ t: "FRAMES", c: "w", at: W[84] - 0.03 }, { t: " A", c: "w", at: W[85] - 0.03 }, { t: " SECOND", c: "w", at: W[86] - 0.03 }]);
          const tks = []; for (let k = 0; k < 30; k++) { const tk = mk(rows, "abs", `left:${482 + k * 41}px;top:858px;width:14px;height:84px;border-radius:5px;background:#fff;transform-origin:50% 100%`); tks.push(tk); tl.fromTo(tk, { scaleY: 0, backgroundColor: ACC }, { scaleY: 1, backgroundColor: "#ffffff", duration: 0.18, ease: "power3.out" }, W[83] + k / 30); }
          splat(W[83], 330, 840, 30, 1.2); shake(rows, W[83], 10);
          /* d: into a video */
          [rc, strip, gate, od, fps.box, ...tks].forEach((e, k) => tl.to(e, { x: "-=900", scaleX: 1.4, opacity: 0, filter: "blur(20px)", duration: 0.16, ease: "power2.in" }, tv + Math.min(k, 5) * 0.012));
          const VX = 400, VY = 170, VW = 1120, VH = 740;
          const vp = win(s, VX, VY, VW, VH, "film.mp4"); tl.fromTo(vp, { scale: 0.4, rotationX: 40, opacity: 0, filter: "blur(16px)" }, { scale: 1, rotationX: 0, opacity: 1, filter: "blur(0px)", duration: 0.4, ease: "back.out(1.5)" }, tv + 0.1);
          const st = mk(vp, "abs", "left:0;top:54px;right:0;bottom:96px;overflow:hidden;background:#000"); mk(st, "abs", "inset:0;background-image:radial-gradient(rgba(255,255,255,.3) 2px,transparent 2.5px);background-size:46px 46px");
          const vm = hero(st, [{ t: "MOTION", c: "w" }], { size: 250, x: VW / 2, y: 190 });
          const vs = mk(st, "abs", `left:260px;top:360px;width:170px;height:170px;border:9px solid ${ACC};border-radius:50%;box-shadow:0 0 40px rgba(255,95,26,.8)`), vc = mk(st, "abs", "left:700px;top:386px;width:120px;height:120px;border:8px solid #fff;border-radius:50%");
          const pb = mk(vp, "abs", `left:36px;bottom:20px;width:60px;height:60px;border-radius:50%;background:${ACC};box-shadow:0 0 30px rgba(255,95,26,.6)`, '<svg width="60" height="60" viewBox="0 0 60 60"><path id="pl" d="M23 17 L44 30 L23 43 Z" fill="#fff"/></svg>');
          const vt = mk(vp, "abs", "left:126px;bottom:46px;width:760px;height:8px;border-radius:8px;background:rgba(255,255,255,.2)"), vf = bar(vt, 0, 0, 760, 8); mk(vp, "abs mono", "right:36px;bottom:34px;font:500 26px 'JetBrains Mono';color:rgba(255,255,255,.8)", "0:00 / 1:03");
          const tp = W[89] - 0.1;
          cometTo(tv + 0.1, 1500, 300, 0.3); cometTo(tp - 0.2, VX + 66, VY + VH - 50, 0.2, { ease: EI });
          tl.fromTo(pb, { scale: 1 }, { scale: 0.7, duration: 0.07, yoyo: true, repeat: 1, immediateRender: false }, tp - 0.03); tl.set(pb.querySelector("#pl"), { attr: { d: "M20 17 H27 V43 H20 Z M33 17 H40 V43 H33 Z" } }, tp + 0.02);
          splat(tp, VX + 66, VY + VH - 50, 40, 1.4); ring(tp, VX + 66, VY + VH - 50, 700, 0.5); flash(tp, 0.14); shake(s, tp + 0.02, 12);
          tl.to(vf, { scaleX: 0.3, duration: t1 - tp, ease: "none" }, tp);
          vm.lines[0].ls.forEach((l, i) => tl.fromTo(l, { scaleY: 1 }, { scaleY: 1.9, duration: 0.2, ease: "sine.inOut", yoyo: true, repeat: 3, immediateRender: false }, tp + 0.04 + i * 0.05));
          tl.to(vs, { borderRadius: "10%", rotation: 135, x: 80, duration: 0.6, ease: "power2.inOut" }, tp + 0.05); tl.to(vc, { x: -120, scale: 1.3, duration: 0.6, ease: "power2.inOut" }, tp + 0.05);
          tl.to(vp, { scale: 1.7, opacity: 0, filter: "blur(26px)", duration: 0.17, ease: "power2.in" }, t1 - 0.15); glitch(t1 - 0.03, 0.1);
        }
