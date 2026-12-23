        /* ============ E · And when it wanted a picture, it used footage. ============ */
        /* ============ F · The sky at dawn. One quiet desk. One paper plane. ============ */
        /* ============ G · And the stills started to drift. ============ */
        {
          const t0 = W[33] - 0.45, tf = WE[41] + 0.25, tg = W[52] - 0.3, tm = W[55] - 0.1, tx = WE[57] + 0.15, t1 = W[58] - 0.5, s = scene("efg", t0, W[58] + 0.5);
          /* E: the ask */
          const h1 = line(s, "", "left:150px;top:250px;font-size:60px", [33, 34, 35, 36, 37, 38], { maxW: 820 });
          const h2 = line(s, "", "left:150px;top:334px;font-size:60px", [39, 40]);
          const h3 = line(s, "em ac", "left:146px;top:408px;font-size:150px", [41], { d: 0.9, y: 22, blur: 18, maxW: 820 });
          const chip = mk(s, "glass", "left:150px;top:688px;width:760px;height:104px;border-radius:26px"); rise(chip, W[36] - 0.1, 0.9, { y: 40 });
          mk(s, "lbl", "left:154px;top:646px", "page → footage").id = "lb-e"; blurIn(s.querySelector("#lb-e"), W[36] + 0.1, 0.6, { y: 8, blur: 6 });
          const ct = mk(chip, "t mono", "left:36px;top:32px;font-size:28px;color:#3a352f"); typeInto(ct, 'clip("a sky at dawn, soft clouds")', W[37], W[41] - W[37]);
          /* the picture arrives the way a photograph develops */
          const SK = P.skyCard, DK = P.deskCard, PL = P.plane;
          put(SK, 1010, 262, 760, 428, 30); gsap.set(SK, { boxShadow: SHADOW });
          tl.fromTo(SK, { opacity: 0, scale: 1.06, filter: "blur(36px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 1.7, ease: "power2.out" }, W[40] - 0.1);
          const lg = mk(s, "lbl", "left:1012px;top:716px", "footage · one still"); blurIn(lg, W[41] + 0.25, 0.45, { y: 8, blur: 6 });
          [h1, h2, h3, chip, s.querySelector("#lb-e"), lg].forEach((e, k) => blurOut(e, tf + k * 0.02, 0.38));
          /* F: three stills, side by side */
          const slot = [[105, 356], [690, 356], [1275, 356]], CW = 540, CH = 304;
          tl.to(SK, { left: slot[0][0], top: slot[0][1], width: CW, height: CH, borderRadius: 26, rotationY: 9, duration: 0.85, ease: "power3.inOut" }, tf);
          [[DK, 1, 46, 0], [PL, 2, 49, -9]].forEach(([el, k, w, ry]) => { put(el, slot[k][0], slot[k][1], CW, CH, 26); gsap.set(el, { boxShadow: SHADOW, rotationY: ry }); tl.fromTo(el, { opacity: 0, y: 70, filter: "blur(14px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 1.0, ease: "power3.out" }, W[w] - 0.25); });
          const caps = [[42, 45], [46, 48], [49, 51]].map(([a, z], k) => { const items = []; for (let i = a; i <= z; i++) items.push(i); return line(s, "", `left:${slot[k][0] + 6}px;top:${slot[k][1] + CH + 36}px;font-size:46px;font-weight:500`, items, { d: 0.7 }); });
          [SK, DK, PL].forEach((el, k) => tl.fromTo(el, { y: 0 }, { y: k % 2 ? 10 : -12, duration: tx - tf, ease: "sine.inOut", immediateRender: false }, tf + 1.2 + k * 0.3));
          /* G: and then they move */
          const g1 = line(s, "c", "top:156px;font-size:72px", [52, 53, 54, 55, 56, [57, "em ac"]]);
          ["#i-sky-card", "#i-desk-card", "#i-plane"].forEach((q) => tl.to(q, { opacity: 0, duration: 0.6, ease: "power1.inOut" }, tm));
          /* the plane's frame opens up to the whole screen */
          [g1, ...caps].forEach((e, k) => blurOut(e, tx + k * 0.02, 0.36));
          [SK, DK].forEach((el, k) => tl.to(el, { opacity: 0, x: k ? -40 : -90, filter: "blur(18px)", duration: 0.5, ease: "power2.in" }, tx));
          tl.to(PL, { left: 0, top: 0, width: VW, height: VH, borderRadius: 0, rotationY: 0, y: 0, duration: 1.1, ease: "power3.inOut" }, tx);
        }
