        /* ============ 11 · Picture someone asking Marlo to compare you with a competitor. ============ */
        {
          vanish(HUB, W[117] - 0.4, 0.1); tl.to(HUBI, { backgroundColor: "rgba(0,0,0,0)", duration: 0.1 }, W[117] - 0.4); appear(PG2, W[117] - 0.3, 0.1, { y: 0 });
          camFly(W[117] - 0.3, 960, 650, 0.86, 1.1, 0.36);
          const h = txt(PG2, 0, 470, 52, "What can I help with?", "width:1200px;text-align:center;font-weight:600;letter-spacing:-0.02em");
          const c = composer(PG2, 80, 570, 1040);
          tl.set(c.ph, { opacity: 0 }, W[119] - 0.05); typeWrap(c.q, "Compare Paper Kite Toys and Corner Street Toys", W[119] - 0.03, WE[125] - W[119]);
          tl.fromTo(c.send, { scale: 1 }, { scale: 0.85, duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, W[126]);
          vanish(h, W[126] + 0.05, 0.2); tl.to(c.q, { opacity: 0, duration: 0.1 }, W[126] + 0.05); tl.set(c.ph, { opacity: 1 }, W[126] + 0.2);
          tl.to(c.el, { y: 580, duration: 0.45, ease: EZ.heavy }, W[126] + 0.05);
          const ub = mk(PG2, "ub", "right:40px;top:120px;max-width:760px", "Compare Paper Kite Toys and Corner Street Toys"); appear(ub, W[126] + 0.12, 0.35, { y: 30 });
          Object.assign(window, { PG2_C: c });
        }
        /* ============ 12 · You've got current prices and a blue check. They've got whatever Marlo found online. ============ */
        {
          const an = txt(PG2, 40, 264, 34, "", "width:1100px"); typeWrap(an, "Here's how they compare:", W[127] - 0.05, 0.4);
          camTo(W[127] - 0.1, 960, 700, 0.92, 0.7);
          /* you */
          const L = bizCard(PG2, 40, 330, 540, { cover: R + "shop-cover.svg", logo: R + "shop-logo.svg", name: "Paper Kite Toys", cat: "Toy shop · Claimed", h: 580, badgeX: 330 });
          gsap.set(L.badge, { opacity: 0 });
          [["Pocket sketch kit", "$16.00"], ["Paint box set", "$22.00"]].forEach(([n, p], k) => { const r = mk(L.c, "abs", `left:28px;top:${320 + k * 70}px;width:484px;height:60px;border-top:1.5px solid #eeeeee`);
            txt(r, 0, 12, 28, n); const pe = txt(r, 340, 12, 28, p, "width:144px;text-align:right;font-weight:700"); popIn(pe, W[129] + k * 0.15, 0.35); });
          const upd = txt(L.c, 28, 480, 26, `<span style="color:#16a34a">●</span>&nbsp;Updated by the business`, "color:#16a34a;font-weight:600"); appear(upd, W[130] + 0.1);
          appear(L.c, W[127] + 0.05, 0.45, { y: 40 });
          cutOn(L.badge, W[133] - 0.08); { const sp = spring({ response: 0.34, damping: 0.68 }); tl.fromTo(L.badge, { scale: 2.4 }, { scale: 1, duration: sp.duration, ease: sp.ease, immediateRender: false }, W[133] - 0.08); }
          const hubchip = mk(PG2, "tag", `left:150px;top:990px;background:#e8f1ff;color:${BLUE2};font-size:26px`, "From your Shop Desk"); appear(hubchip, W[131]);
          wire(`M${360 + 310},${988} L${360 + 310},${912}`, W[131] + 0.2, 0.3, { col: BLUE2, w: 5 });
          /* them */
          camTo(W[135] - 0.3, 1250, 760, 1.05, 0.5);
          const Rc = bizCard(PG2, 620, 330, 540, { name: "Corner Street Toys", cat: "Toy store · Not claimed", h: 580 });
          [["Prices", "not listed"], ["Hours", "may be out of date"]].forEach(([n, v], k) => { const r = mk(Rc.c, "abs", `left:28px;top:${320 + k * 70}px;width:484px;height:60px;border-top:1.5px solid #eeeeee`);
            txt(r, 0, 12, 28, n); txt(r, 170, 12, 28, v, "width:314px;text-align:right;color:#8e8e8e"); });
          const web = txt(Rc.c, 28, 480, 26, "Pieced together from the web", "color:#6b7a90;font-weight:600");
          appear(Rc.c, W[135] - 0.1, 0.45, { y: 40 }); appear(web, W[139]);
          camTo(W[137] - 0.05, 1000, 840, 0.86, 0.7);
          [[700, 1010], [820, 1050], [940, 1000], [1060, 1050], [1160, 1005]].forEach(([x, y], k) => {
            const pg = mk(PG2, "abs", `left:${x}px;top:${y}px;width:64px;height:76px;border-radius:12px;background:#fff;border:1.5px solid #d5dbe3;box-shadow:0 6px 16px rgba(0,0,0,.06)`, `<div style="position:absolute;left:12px;top:16px">${ic(I.page, 40, "#9aa3ae", 1.6)}</div>`);
            popIn(pg, W[137] + k * 0.08, 0.35);
            wire(`M${360 + x + 32},${y} L${360 + 890},${912}`, W[138] + k * 0.06, 0.4, { col: "#9aa3ae", w: 3, dash: "8 10" });
          });
        }
        /* ============ 13 · Claiming won't buy you a higher ranking. It makes sure Marlo gets your details right. ============ */
        {
          camFly(W[141] - 0.3, 2400, 3830, 1.0, 1.0);
          const rows = [["1", "Fernway Art Supply", "Art supplies", null], ["2", "Paper Kite Toys", "Toy shop", R + "shop-logo.svg"], ["3", "Corner Street Toys", "Toy store", null]];
          const rs = rows.map(([n, name, cat, lg], k) => { const r = cardEl(WORLD, 1940, 3560 + k * 180, 920, 150);
            txt(r, 34, 46, 44, n, "font-weight:700;color:#9b9b9b");
            if (lg) img(r, lg, 100, 30, 90, 90, "border-radius:22px"); else mk(r, "abs", "left:100px;top:30px;width:90px;height:90px;border-radius:22px;background:#e9ecf0;font:700 40px/90px Inter;color:#9aa1ab;text-align:center", name[0]);
            txt(r, 220, 30, 38, name, "font-weight:700;white-space:nowrap"); txt(r, 220, 82, 28, cat, "color:#6b6b6b");
            if (lg) mk(r, "abs", "left:540px;top:34px", BADGE(40));
            appear(r, W[141] + k * 0.1, 0.4, { y: 30 }); return r; });
          const ar = mk(WORLD, "abs", "left:2790px;top:3760px;width:70px;height:70px", ic(I.up, 70, BLUE2, 2.6)); popIn(ar, W[143] - 0.05, 0.3);
          tl.to(rs[1], { y: -90, duration: 0.35, ease: EZ.land }, W[144]); tl.to(ar, { y: -90, duration: 0.35, ease: EZ.land }, W[144]);
          tl.to(rs[1], { y: 0, duration: 0.45, ease: MK.withBounce("kit.leave", 0.45, { freq: 3, decay: 7 }) }, W[146]); tl.to(ar, { opacity: 0, y: 0, duration: 0.25 }, W[146]);
          const no = mk(WORLD, "abs", "left:2770px;top:3750px;width:96px;height:96px;border-radius:50%;background:#ef4444;display:flex;align-items:center;justify-content:center", ic(I.x, 54, "#fff", 3)); popIn(no, W[147] - 0.05, 0.35);
          const fq = imgCard(WORLD, R + "help-quote.svg", 1080, 1940, 4120, 920, 345, [0, 0, 1080, 405]); appear(fq, W[145], 0.45, { y: 40 });
          const fs = mk(WORLD, "src", "left:1944px;top:4485px", "Marlo help center"); appear(fs, W[145] + 0.2);
          cutOff(fq, W[148] + 0.2); cutOff(fs, W[148] + 0.2);
          /* what claiming does do */
          camTo(W[148] - 0.25, 2400, 4880, 1.0, 0.9);
          const ck = cardEl(WORLD, 1940, 4560, 920, 660);
          img(ck, R + "shop-logo.svg", 36, 36, 90, 90, "border-radius:22px"); txt(ck, 150, 44, 40, "Paper Kite Toys", "font-weight:700"); mk(ck, "abs", "left:500px;top:50px", BADGE(40));
          txt(ck, 150, 94, 26, "What Marlo gets from you", "color:#6b6b6b");
          const items = [["Products", "2 items"], ["Prices", "$16.00 · $22.00"], ["Delivery", "Free over $60"], ["Returns", "Within 30 days"], ["Website", "paperkitetoys.example"]];
          const tt = [W[151], W[152], W[153], W[154], W[155]];
          items.forEach(([a, b], k) => { const y = 170 + k * 94, r = mk(ck, "abs", `left:36px;top:${y}px;width:848px;height:84px;border-top:1.5px solid #eeeeee`);
            txt(r, 0, 22, 32, a, "font-weight:600"); txt(r, 260, 22, 30, b, "color:#6b6b6b;white-space:nowrap"); const t = mk(r, "abs", "right:0;top:16px", TICK(50)); popIn(t, tt[k] - 0.05, 0.3); });
          appear(ck, W[148] - 0.1, 0.45, { y: 40 });
          camTo(W[148] + 0.7, 2400, 4910, 1.05, W[156] - W[148] - 1.05, EZ.drift);
        }
        /* ============ 14 · Comment CLAIM and I'll send you the setup steps. ============ */
        {
          camFly(W[156] - 0.3, 540, 4120, 1.0, 1.0);
          const lg = img(WORLD, "assets/app-k.svg", 90, 3900, 80, 80), t = txt(WORLD, 196, 3908, 52, "Shopfronts in Marlo", "font-weight:700;letter-spacing:-0.03em;white-space:nowrap");
          appear(lg, W[156] - 0.2); appear(t, W[156] - 0.1);
          const cm = mk(WORLD, "abs", "left:60px;top:4060px;width:960px;height:130px;border-radius:65px;background:#fff;border:1.5px solid #dcdcdc;box-shadow:0 10px 30px rgba(0,0,0,.08)");
          mk(cm, "abs", "left:22px;top:21px;width:88px;height:88px;border-radius:50%;background:linear-gradient(135deg,#ff6a1f,#ffb347)");
          const ph = txt(cm, 136, 40, 40, "Add a comment…", "color:#9b9b9b"); const tx = txt(cm, 136, 34, 50, "", "font-weight:700;letter-spacing:.02em");
          tl.set(ph, { opacity: 0 }, W[157] - 0.05); typeWrap(tx, "CLAIM", W[157] - 0.03, 0.3);
          const pst = txt(cm, 820, 38, 42, "Post", "font-weight:700;color:#0095f6"); tl.fromTo(pst, { scale: 1 }, { scale: 0.85, duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, W[159]);
          appear(cm, W[156], 0.45, { y: 40 });
          const hd = txt(WORLD, 0, 4240, 32, HANDLE, "width:1080px;text-align:center;color:#6b6b6b;font-weight:600"); appear(hd, W[160]);
          camTo(W[156] + 0.75, 540, 4110, 1.12, DUR - W[156] - 0.8, EZ.drift);
        }
