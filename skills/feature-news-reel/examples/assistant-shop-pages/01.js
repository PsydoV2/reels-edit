        /* ================= THE APP WINDOW (world 0,0 · 1560 × 1300): reused in scenes 1, 3-7, 10-11 ================= */
        camSet(780, 650, 0.68);
        const AW = gw(0, 0, 1560, 1300), SB = mk(AW, "gsb");
        const MAIN = mk(AW, "abs", "left:360px;top:0;width:1200px;height:1300px");
        const M = (x, y) => [360 + x, y];                       /* main-area coords → world */
        img(SB, "assets/app-k.svg", 32, 32, 48, 48);
        ["New chat|pen", "Search chats|search", "Library|book", "Projects|file", "Apps|grid"].forEach((s, k) => { const [t, i] = s.split("|"); mk(SB, "gi", `top:${110 + k * 70}px`, ic(I[i], 32) + t); });
        const HUBI = mk(SB, "gi", "top:480px", ic(I.store, 32) + "Shop Desk");
        const NEW = mk(HUBI, "tag", `left:256px;top:14px;padding:2px 10px;font-size:22px;background:#e8f1ff;color:${BLUE2}`, "New");
        mk(SB, "lbl", "left:36px;top:600px;font-size:26px;color:#8e8e8e", "Chats");
        ["Easy hikes near town", "Pottery class ideas", "Plants for a shady porch", "Weeknight dinner plan"].forEach((t, k) => txt(SB, 36, 650 + k * 58, 28, t, "white-space:nowrap;color:#3a3a3a"));
        /* pages in the main area */
        const PG1 = mk(MAIN, "abs", "inset:0"), HUB = mk(MAIN, "abs", "inset:0"), PG2 = mk(MAIN, "abs", "inset:0");
        gsap.set([HUB, PG2], { opacity: 0 });
        txt(PG1, 40, 34, 34, "Marlo <span style='color:#9b9b9b'>⌄</span>", "font-weight:600");
        txt(PG2, 40, 34, 34, "Marlo <span style='color:#9b9b9b'>⌄</span>", "font-weight:600");

        /* ============ 1 · Marlo just opened its doors to shops, and most of your competitors haven't noticed. ============ */
        {
          appear(AW, 0, 0.6, { y: 80, scale: 0.94 });
          const h1 = txt(PG1, 0, 470, 52, "What can I help with?", "width:1200px;text-align:center;font-weight:600;letter-spacing:-0.02em");
          const c1 = composer(PG1, 80, 570, 1040);
          Object.assign(window, { PG1_H: h1, PG1_C: c1 });
          gsap.set(HUBI, { opacity: 0 });
          camTo(0.85, 300, 470, 1.3, 0.9);
          appear(HUBI, W[2] - 0.05, 0.4, { x: -60 }); popIn(NEW, W[3]);
          tl.to(HUBI, { backgroundColor: "#ececec", duration: 0.2 }, W[6] - 0.05);
          tl.fromTo(NEW, { scale: 1 }, { scale: 1.18, duration: 0.18, yoyo: true, repeat: 1, immediateRender: false }, W[6]);
          /* most of your competitors haven't noticed: a wall of listings, none claimed */
          camFly(W[7] - 0.3, 2400, 700, 0.95, 1.0);
          txt(WORLD, 1940, 160, 28, "Example listings in Marlo", "color:#8e8e8e");
          const biz = [["Corner Street Toys", "Toy store"], ["Oat & Rye Bakery", "Bakery"], ["Fifth Row Dental", "Dentist"], ["Lantern Gym", "Gym"], ["Tulip & Twine", "Florist"], ["Slow Pour Coffee", "Café"]];
          biz.forEach(([n, c], k) => {
            const x = 1940 + (k % 2) * 480, y = 230 + Math.floor(k / 2) * 330, card = cardEl(WORLD, x, y, 440, 290);
            mk(card, "abs", "left:30px;top:30px;width:84px;height:84px;border-radius:22px;background:#e9ecf0;font:700 40px/84px Inter;color:#9aa1ab;text-align:center", n[0]);
            txt(card, 30, 136, 34, n, "font-weight:700;white-space:nowrap"); txt(card, 30, 184, 28, c, "color:#6b6b6b");
            appear(card, W[7] + 0.1 + k * 0.06, 0.45, { y: 40 });
            const tg = mk(card, "tag", "left:30px;top:228px;background:#f1f1f1;color:#6b6b6b;padding:4px 14px;font-size:24px", "Not claimed");
            stamp(tg, W[12] + react(k, 1.1));
          });
          camTo(W[7] + 0.75, 2400, 720, 1.0, W[14] - W[7] - 1.1, EZ.drift);
        }
        /* ============ 2 · It's called Shopfronts in Marlo. ============ */
        {
          camFly(W[14] - 0.3, 2290, 1800, 1.0, 0.9);
          const lg = img(WORLD, "assets/app-k.svg", 1960, 1560, 100, 100); popIn(lg, W[14] - 0.05);
          const l1 = txt(WORLD, 1960, 1690, 96, "Shopfronts", "font-weight:700;letter-spacing:-0.035em;line-height:1"), l2 = txt(WORLD, 1960, 1800, 96, "in Marlo", "font-weight:700;letter-spacing:-0.035em;line-height:1");
          appear(l1, W[16] - 0.05, 0.45, { y: 40 }); appear(l2, W[17] - 0.05, 0.45, { y: 40 });
          const bt = mk(WORLD, "tag", `left:2090px;top:1588px;background:#e8f1ff;color:${BLUE2};font-size:30px`, "Beta"); popIn(bt, W[18]);
          const c1 = btn(WORLD, 1960, 1950, 300, 80, "Shop Desk", "o"), c2 = btn(WORLD, 2290, 1950, 340, 80, "Shop Agents", "o");
          appear(c1, W[18] + 0.15); appear(c2, W[18] + 0.3);
          camTo(W[14] + 0.65, 2290, 1790, 1.04, W[19] - W[14] - 1.0, EZ.drift);
          [lg, l1, l2, bt, c1, c2].forEach((e) => cutOff(e, W[19] + 0.1));   /* an area that is done is hidden, so it can't peek into the next shot */
        }
        /* ============ 3 · It went live March third, and it's free. ============ */
        {
          camTo(W[19] - 0.3, 2400, 2420, 0.92, 0.8);
          const dt = cardEl(WORLD, 1960, 2120, 400, 420, "border-radius:36px");
          mk(dt, "abs", "left:0;top:0;width:400px;height:110px;background:#ef4444;font:700 54px/110px Inter;color:#fff;text-align:center;letter-spacing:.04em", "MAR");
          txt(dt, 0, 120, 210, "3", "width:400px;text-align:center;font-weight:700;letter-spacing:-0.04em;line-height:1.1");
          txt(dt, 0, 356, 34, "Tuesday", "width:400px;text-align:center;color:#6b6b6b");
          popIn(dt, W[22] - 0.1, 0.45);
          const fr = cardEl(WORLD, 2420, 2190, 440, 280, "border-radius:36px;background:#0d0d0d;border-color:#0d0d0d");
          txt(fr, 0, 50, 120, "Free", "width:440px;text-align:center;color:#fff;font-weight:700;letter-spacing:-0.03em;line-height:1");
          txt(fr, 0, 190, 32, "at launch", "width:440px;text-align:center;color:#bdbdbd");
          gsap.set(fr, { rotation: 4 }); popIn(fr, W[26] - 0.1, 0.4);
          /* the coverage, underneath (in a real film: screenshots of real headlines) */
          const n1 = imgCard(WORLD, R + "headline-1.svg", 1080, 1940, 2620, 460, 179, [0, 0, 1080, 420]);
          const n2 = imgCard(WORLD, R + "headline-2.svg", 1080, 2420, 2620, 460, 141, [0, 0, 1080, 330]);
          appear(n1, W[20] - 0.05, 0.5, { y: 60 }); appear(n2, W[21] - 0.05, 0.5, { y: 60 });
          const s1 = mk(WORLD, "src", "left:1944px;top:2815px", "The Daily Byte · 3 March"), s2 = mk(WORLD, "src", "left:2424px;top:2775px", "App Weekly · 4 March");
          appear(s1, W[20] + 0.2); appear(s2, W[21] + 0.2);
          camTo(W[19] + 0.55, 2400, 2440, 0.96, W[27] - W[19] - 0.9, EZ.drift);
        }
        /* ============ 4 · 1.2 million people use Marlo every week, and more of them ask it what to buy. ============ */
        {
          camFly(W[27] - 0.3, 550, 2590, 0.95, 1.0);
          const n = txt(WORLD, 50, 2150, 150, "0.0 million", "width:1000px;text-align:center;font-weight:800;letter-spacing:-0.045em;line-height:1");
          countTo(n, 1.2, W[27], WE[30], (v) => v.toFixed(1) + " million"); appear(n, W[27] - 0.1, 0.3);
          const sub = txt(WORLD, 50, 2330, 46, "people use Marlo every week", "width:1000px;text-align:center;color:#3a3a3a"); appear(sub, W[31] - 0.05);
          const so = mk(WORLD, "src", "left:0;width:1100px;text-align:center;top:2410px", "Marlo launch post · 3 March"); appear(so, W[33]);
          for (let r = 0; r < 9; r++) for (let c = 0; c < 17; c++) {
            const d = mk(WORLD, "abs", `left:${86 + c * 56}px;top:${2510 + r * 56}px;width:30px;height:30px;border-radius:50%;background:#e6e6e6`);
            const tt = W[31] + (c + r) * 0.045; tl.to(d, { backgroundColor: (r * 17 + c) % 5 === 0 ? BLUE2 : "#0d0d0d", duration: 0.2 }, tt);
          }
          camTo(W[27] + 0.75, 550, 2610, 0.99, W[36] - W[27] - 1.15, EZ.drift);
          /* …and more of them ask it what to buy: into a real conversation */
          camFly(W[36] - 0.35, 960, 650, 0.86, 0.9);
          const c1 = PG1_C, h1 = PG1_H;
          tl.set(c1.ph, { opacity: 0 }, W[37] - 0.05); typeWrap(c1.q, "Where can I buy a gift for a kid who paints?", W[37] - 0.03, WE[41] - W[37]);
          tl.fromTo(c1.send, { scale: 1 }, { scale: 0.85, duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, W[42]);
          vanish(h1, W[42] + 0.05, 0.2); tl.to(c1.q, { opacity: 0, duration: 0.1 }, W[42] + 0.05); tl.set(c1.ph, { opacity: 1 }, W[42] + 0.2);
          tl.to(c1.el, { y: 580, duration: 0.45, ease: EZ.heavy }, W[42] + 0.05);
          const ub = mk(PG1, "ub", "right:40px;top:120px;max-width:720px", "Where can I buy a gift for a kid who paints?"); appear(ub, W[42] + 0.12, 0.35, { y: 30 });
          const an = txt(PG1, 40, 280, 34, "", "width:1100px"); typeWrap(an, "Here are a few shops worth a look:", W[43], 0.35);
          const b1 = bizCard(PG1, 40, 350, 540, { cover: R + "shop-cover.svg", logo: R + "shop-logo.svg", name: "Paper Kite Toys", cat: "Toy shop · paint and craft kits", h: 330 });
          const b2 = bizCard(PG1, 620, 350, 540, { name: "Fernway Art Supply", cat: "Art supplies", h: 330 });
          appear(b1.c, W[44] - 0.05, 0.45, { y: 40 }); appear(b2.c, W[44] + 0.12, 0.45, { y: 40 });
        }
        /* ============ 5 · Open Shop Desk in the sidebar and claim your shop. ============ */
        const RAIL = (() => {   /* the five steps, persistent across the hub scenes */
          const g = mk(HUB, "abs", "left:40px;top:120px;width:1120px;height:110px"), names = ["Claim", "Verify", "Add info", "ID check", "Live"], nodes = [];
          mk(g, "abs", "left:24px;top:22px;width:1080px;height:4px;background:#e6e6e6;border-radius:2px");
          const fill = mk(g, "abs", `left:24px;top:22px;width:1080px;height:4px;background:${BLUE2};border-radius:2px;transform-origin:0 50%`); gsap.set(fill, { scaleX: 0 });
          names.forEach((n, k) => { const x = k * 270; const c = mk(g, "abs", `left:${x}px;top:0;width:48px;height:48px;border-radius:50%;border:3px solid #d0d0d0;background:#fff;font:600 24px/42px Inter;color:#8e8e8e;text-align:center`, String(k + 1));
            const l = mk(g, "lbl", `left:${x - 30}px;top:62px;width:108px;text-align:center;font-size:24px`, n); nodes.push({ c, l }); });
          return { done(k, t) { const { c, l } = nodes[k]; tl.to(c, { backgroundColor: BLUE2, borderColor: BLUE2, color: "#fff", duration: 0.2 }, t); tl.set(c, { innerHTML: ic(I.check, 30, "#fff", 3) }, t); tl.set(c, { paddingTop: "6px" }, t);
              tl.to(l, { color: "#0d0d0d", duration: 0.2 }, t); tl.to(fill, { scaleX: Math.min(1, (k + 0.02) / 4 + 0.0), duration: 0.35, ease: EZ.land }, t); tl.fromTo(c, { scale: 1.3 }, { scale: 1, duration: 0.3, ease: spring({ response: 0.3, damping: 0.7 }).ease, immediateRender: false }, t); } };
        })();
        const HS = mk(HUB, "abs", "left:0;top:0;width:1200px;height:1300px");   /* hub · search sub-page */
        {
          txt(HUB, 40, 34, 40, "Shop Desk", "font-weight:700");
          camTo(W[45] - 0.2, 300, 520, 1.25, 0.7);
          curShow(W[45] - 0.1, 760, 860); curTo(W[45], 190, 515, 0.6);
          click(W[47], HUBI); tl.to(HUBI, { backgroundColor: "#e3e3e3", duration: 0.15 }, W[47]);
          vanish(PG1, W[47] + 0.1, 0.2); appear(HUB, W[47] + 0.15, 0.3, { y: 0 });
          camTo(W[48], 960, 650, 0.86, 0.8);
          const sf = mk(HS, "fld", "left:40px;top:270px;width:1120px;height:96px;border-radius:48px"); mk(sf, "abs", "left:30px;top:28px", ic(I.search, 38, "#6b6b6b"));
          const sq = txt(sf, 90, 26, 34, ""); typeWrap(sq, "Paper Kite Toys", W[49], WE[50] - W[49]);
          const rc = cardEl(HS, 40, 410, 1120, 230);
          img(rc, R + "shop-logo.svg", 36, 50, 130, 130, "border-radius:28px");
          txt(rc, 196, 58, 42, "Paper Kite Toys", "font-weight:700"); txt(rc, 196, 116, 30, "Toy shop · paperkitetoys.example", "color:#6b6b6b");
          const cb = btn(rc, 860, 75, 220, 84, "Claim"); appear(rc, W[50] + 0.05, 0.4, { y: 30 });
          curTo(W[51] - 0.1, ...M(40 + 860 + 110, 410 + 75 + 42), 0.4);
          click(W[52], cb); tl.set(cb, { innerHTML: ic(I.check, 34, "#fff", 3) + "&nbsp;Claimed" }, W[52] + 0.12);
          RAIL.done(0, W[53]);
        }
        /* ============ 6 · Verify it with your phone, email, website or storefront. ============ */
        {
          const dim = mk(HS, "abs", "left:0;top:240px;width:1200px;height:1060px;background:rgba(0,0,0,.18)"); appear(dim, W[55] - 0.2, 0.3, { y: 0 });
          const md = cardEl(HUB, 120, 290, 960, 900, "border-radius:36px;box-shadow:0 40px 120px rgba(0,0,0,.25)"); appear(md, W[55] - 0.15, 0.45, { y: 60, scale: 0.96 });
          txt(md, 50, 50, 44, "Verify your business", "font-weight:700"); txt(md, 50, 116, 30, "Choose how to confirm you represent Paper Kite Toys", "color:#6b6b6b;width:860px");
          const opts = [[59, I.phone, "Business phone", "Get a code by text or call"], [60, I.mail, "Business email", "Get a code by email"], [61, I.globe, "Website domain", "Add a TXT record to your DNS"], [63, I.store, "Online store", "Connect your store"]];
          camTo(W[55] - 0.2, 960, 720, 0.9, 0.7);
          opts.forEach(([wi, icon, a, b], k) => {
            const y = 220 + k * 150, row = mk(md, "fld", `left:50px;top:${y}px;width:860px;height:126px;border-radius:24px`);
            mk(row, "abs", "left:30px;top:33px", ic(icon, 58));
            txt(row, 120, 22, 36, a, "font-weight:600"); txt(row, 120, 70, 28, b, "color:#6b6b6b");
            appear(row, W[55] + 0.1 + k * 0.08, 0.4, { y: 30 });
            tl.to(row, { borderColor: BLUE2, backgroundColor: "#f3f8ff", duration: 0.15 }, W[wi] - 0.05);
            if (k < 3) tl.to(row, { borderColor: "#e1e1e1", backgroundColor: "#ffffff", duration: 0.2 }, opts[k + 1][0] ? W[opts[k + 1][0]] - 0.05 : W[64]);
            curTo(W[wi] - 0.25, ...M(120 + 50 + 700, 290 + y + 63), 0.25);
          });
          click(W[63] + 0.15);
          RAIL.done(1, W[63] + 0.35);
          vanish(md, W[64] - 0.2, 0.25); vanish(dim, W[64] - 0.2, 0.25); vanish(HS, W[64] - 0.15, 0.2);
          Object.assign(window, { HUB_SEARCH: HS });
        }
