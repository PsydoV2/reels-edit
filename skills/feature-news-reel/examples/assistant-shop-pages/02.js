        /* ============ 7 · Add your description, your policies, and a product feed with prices and stock. ============ */
        const ED = mk(HUB, "abs", "left:0;top:0;width:1200px;height:1300px"); gsap.set(ED, { opacity: 0 });
        {
          appear(ED, W[64] - 0.15, 0.35, { y: 30 });
          camTo(W[64] - 0.2, 960, 660, 0.88, 0.6);
          mk(ED, "lbl", "left:40px;top:260px", "About your business");
          const ta = mk(ED, "fld", "left:40px;top:300px;width:1120px;height:190px");
          const q = txt(ta, 30, 24, 34, "", "width:1060px"); typeWrap(q, "Wooden toys and paint sets for long rainy afternoons.", W[64], WE[66] - W[64]);
          const cnt = txt(ta, 900, 136, 26, "0/300", "width:190px;text-align:right;color:#9b9b9b"); countTo(cnt, 54, W[64], WE[66], (v) => Math.round(v) + "/300");
          mk(ED, "lbl", "left:40px;top:525px", "Delivery policy"); mk(ED, "lbl", "left:610px;top:525px", "Return policy");
          const f1 = mk(ED, "fld", "left:40px;top:565px;width:550px;height:90px"), f2 = mk(ED, "fld", "left:610px;top:565px;width:550px;height:90px");
          typeWrap(txt(f1, 26, 24, 32, ""), "Free delivery over $60", W[67] - 0.05, 0.4); typeWrap(txt(f2, 26, 24, 32, ""), "Returns within 30 days", W[68] - 0.05, 0.4);
          tl.to(f1, { borderColor: BLUE2, duration: 0.15 }, W[67] - 0.05); tl.to(f1, { borderColor: "#e1e1e1", duration: 0.2 }, W[68] - 0.05);
          tl.to(f2, { borderColor: BLUE2, duration: 0.15 }, W[68] - 0.05); tl.to(f2, { borderColor: "#e1e1e1", duration: 0.2 }, W[69]);
          curTo(W[66], ...M(600, 610), 0.6);
          /* the product feed */
          mk(ED, "lbl", "left:40px;top:700px", "Products");
          const up = btn(ED, 40, 740, 560, 92, ic(I.upload, 36) + "&nbsp;&nbsp;Upload a product data file", "o");
          camTo(W[69] - 0.15, 960, 930, 0.93, 0.8);
          curTo(W[69], ...M(320, 786), 0.45); click(W[71] - 0.05, up);
          const chip = mk(ED, "abs", `left:640px;top:752px;height:68px;border-radius:16px;background:#f3f8ff;border:1.5px solid ${BLUE2};font:600 28px/64px Inter;padding:0 22px 0 66px;color:#0d0d0d;white-space:nowrap`, `<span style="position:absolute;left:20px;top:16px">${ic(I.file, 32, BLUE2)}</span>products.csv`);
          appear(chip, W[71] + 0.05, 0.4, { x: -120 });
          const tb = cardEl(ED, 40, 870, 1120, 380, "box-shadow:none");
          ["Product", "Price", "Availability"].forEach((h, k) => mk(tb, "lbl", `left:${[30, 600, 830][k]}px;top:24px;font-size:26px`, h));
          [[R + "thumb-sketch.svg", "Pocket sketch kit", "$16.00"], [R + "thumb-paint.svg", "Paint box set", "$22.00"]].forEach(([im, n, p], k) => {
            const y = 80 + k * 140, row = mk(tb, "abs", `left:0;top:${y}px;width:1120px;height:130px;border-top:1.5px solid #eeeeee`);
            img(row, im, 30, 22, 100, 88, "border-radius:14px"); txt(row, 156, 42, 34, n, "font-weight:600");
            const pr = txt(row, 600, 42, 34, p, "font-weight:700"); const st = txt(row, 830, 42, 32, `<span style="color:#16a34a">●</span>&nbsp;In stock`);
            appear(row, W[72] + k * 0.18, 0.4, { y: 24 });
            tl.fromTo(pr, { color: "#0d0d0d" }, { color: BLUE2, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false }, W[74] + k * 0.1);
            gsap.set(st, { opacity: 0 }); tl.to(st, { opacity: 1, duration: 0.25 }, W[76] - 0.1 + k * 0.1);
          });
          appear(tb, W[72] - 0.1, 0.3, { y: 0 });
          curHide(W[73]);
          RAIL.done(2, W[76] + 0.2);
        }
        /* ============ 8 · Pass the ID check and you get a blue check. ============ */
        const PF = mk(HUB, "abs", "left:0;top:0;width:1200px;height:1300px"); gsap.set(PF, { opacity: 0 });
        let PF_BADGE;
        {
          camTo(W[77] - 0.2, 960, 690, 0.9, 0.6);
          const dim = mk(HUB, "abs", "left:0;top:240px;width:1200px;height:1060px;background:rgba(0,0,0,.18)"); appear(dim, W[77] - 0.2, 0.3, { y: 0 });
          const id = cardEl(HUB, 200, 330, 800, 620, "border-radius:36px;box-shadow:0 40px 120px rgba(0,0,0,.25)"); appear(id, W[77] - 0.12, 0.45, { y: 60, scale: 0.96 });
          txt(id, 50, 46, 42, "Verify your identity", "font-weight:700"); txt(id, 50, 106, 28, "Takes about a minute", "color:#6b6b6b");
          const card = mk(id, "abs", "left:200px;top:180px;width:400px;height:260px;border-radius:24px;background:#f4f6f9;border:1.5px solid #e3e6ea");
          mk(card, "abs", "left:30px;top:50px;width:120px;height:150px;border-radius:16px;background:#dde2e8", `<div style="position:absolute;left:28px;top:30px">${ic(I.user, 64, "#9aa3ae", 2)}</div>`);
          [0, 1, 2].forEach((k) => mk(card, "abs", `left:180px;top:${70 + k * 46}px;width:${180 - k * 40}px;height:20px;border-radius:10px;background:#d4d9e0`));
          const sc = mk(card, "abs", `left:-10px;top:0;width:420px;height:6px;background:${BLUE2};box-shadow:0 0 24px ${BLUE2}`); gsap.set(sc, { opacity: 0 });
          tl.fromTo(sc, { y: 0, opacity: 1 }, { y: 254, opacity: 1, duration: 0.45, ease: EZ.drift, yoyo: true, repeat: 1, immediateRender: false }, W[79] - 0.05); tl.to(sc, { opacity: 0, duration: 0.1 }, W[81] - 0.05);
          const ok = mk(id, "abs", "left:50px;top:480px;font:600 34px/60px Inter;color:#16a34a;padding-left:74px", `<span style="position:absolute;left:0;top:0">${TICK(60)}</span>Approved`); appear(ok, W[81] - 0.05, 0.35, { x: -30 });
          RAIL.done(3, W[81]);
          vanish(id, W[82] + 0.05, 0.25); vanish(dim, W[82] + 0.05, 0.25); vanish(ED, W[82] + 0.1, 0.2);
          /* the profile, then the blue check */
          appear(PF, W[83] - 0.1, 0.4, { y: 30 });
          const pc = cardEl(PF, 40, 260, 1120, 840);
          img(pc, R + "shop-cover.svg", 0, 0, 1120, 274);
          img(pc, R + "shop-logo.svg", 40, 200, 150, 150, "border-radius:34px;border:4px solid #fff;box-shadow:0 6px 18px rgba(0,0,0,.15)");
          txt(pc, 40, 376, 56, "Paper Kite Toys", "font-weight:700;letter-spacing:-0.025em;white-space:nowrap");
          PF_BADGE = mk(pc, "abs", "left:500px;top:378px", BADGE(62)); gsap.set(PF_BADGE, { opacity: 0 });
          txt(pc, 40, 452, 32, "Toy shop", "color:#6b6b6b");
          btn(pc, 40, 520, 220, 84, "Start chat"); btn(pc, 280, 520, 260, 84, "View website", "o");
          [[I.globe, "paperkitetoys.example"], [I.store, "Free delivery over $60"], [I.file, "Returns within 30 days"]].forEach(([i2, t], k) => { const r = txt(pc, 104, 650 + k * 60, 30, t); mk(pc, "abs", `left:44px;top:${652 + k * 60}px`, ic(i2, 34, "#3a3a3a")); });
          camTo(W[83] - 0.25, 760, 640, 1.3, 0.65);
          cutOn(PF_BADGE, W[85] - 0.08); { const sp = spring({ response: 0.34, damping: 0.68 }); tl.fromTo(PF_BADGE, { scale: 2.6, rotation: -40 }, { scale: 1, rotation: 0, duration: sp.duration, ease: sp.ease, immediateRender: false }, W[85] - 0.08); }
          const rg = mk(pc, "abs", `left:491px;top:369px;width:80px;height:80px;border-radius:50%;border:5px solid ${BLUE2}`); gsap.set(rg, { opacity: 0 });
          tl.fromTo(rg, { scale: 0.5, opacity: 0.9 }, { scale: 2.6, opacity: 0, duration: 0.6, ease: EZ.land, immediateRender: false }, W[85] + 0.1);
          RAIL.done(4, W[86]);
        }
        /* ============ 9 · Then you see how often Marlo mentions you, and how many people click through. ============ */
        {
          camFly(W[87] - 0.3, 3700, 560, 0.95, 1.0);
          const P = mk(WORLD, "gw", "left:3200px;top:100px;width:1000px;height:1250px");
          img(P, R + "shop-logo.svg", 40, 40, 72, 72, "border-radius:18px"); txt(P, 132, 50, 40, "Paper Kite Toys", "font-weight:700"); mk(P, "abs", "left:470px;top:54px", BADGE(40));
          btn(P, 700, 46, 260, 66, "Edit business info", "o", "font-size:24px");
          mk(P, "tag", "left:40px;top:150px;background:#f1f1f1;color:#0d0d0d;font-size:26px", "Brand insights"); mk(P, "tag", "left:250px;top:150px;color:#8e8e8e;font-size:26px", "Agent insights");
          mk(P, "tag", "left:800px;top:150px;color:#8e8e8e;font-size:26px", "7D"); mk(P, "tag", "left:870px;top:150px;background:#f1f1f1;font-size:26px", "28D");
          const stat = [["Mentions", 4820, 93], ["Profile views", 640, 96], ["Website clicks", 215, 99]];
          stat.forEach(([l, n, wi], k) => { const c = cardEl(P, 40 + k * 310, 230, 290, 170, "box-shadow:none"); mk(c, "lbl", "left:26px;top:24px;font-size:26px", l);
            const v = txt(c, 24, 74, 60, "0", "font-weight:700;letter-spacing:-0.03em"); countTo(v, n, W[wi] - 0.05, W[wi] + 0.75); tl.fromTo(c, { borderColor: "#e6e6e6" }, { borderColor: BLUE2, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false }, W[wi]); });
          const ch = cardEl(P, 40, 430, 920, 380, "box-shadow:none"); txt(ch, 30, 24, 32, "Mentions", "font-weight:600"); const mv = txt(ch, 700, 24, 32, "0", "width:190px;text-align:right;font-weight:600"); countTo(mv, 4820, W[89], W[94]);
          const pts = [[0, 210], [60, 200], [120, 170], [180, 182], [240, 150], [300, 160], [360, 120], [420, 196], [480, 230], [540, 205], [600, 150], [660, 128], [720, 96], [780, 112], [840, 70]];
          const d = "M" + pts.map(([x, y]) => `${3260 + x},${100 + 430 + 110 + y}`).join(" L");
          wire(d, W[89], WE[94] - W[89], { col: BLUE2, w: 5 });
          const dn = cardEl(P, 40, 840, 920, 380, "box-shadow:none"); txt(dn, 30, 24, 32, "Top discovery topics", "font-weight:600");
          const segs = [[0.35, "#1d4ed8", "Affordable kids activities"], [0.26, BLUE2, "Gifts for kids"], [0.17, "#93c5fd", "Toy shops near me"], [0.13, "#bfdbfe", "Fun toy brands"]];
          const C = 2 * Math.PI * 90; let acc = 0;
          const ds = svg(dn, 40, 90, 260, 260, ""); ds.style.position = "absolute";
          segs.forEach(([f, col, lab], k) => { const c = document.createElementNS("http://www.w3.org/2000/svg", "circle"); c.setAttribute("cx", 130); c.setAttribute("cy", 130); c.setAttribute("r", 90);
            c.setAttribute("style", `fill:none;stroke:${col};stroke-width:56;stroke-linecap:butt;stroke-dasharray:0 ${C};stroke-dashoffset:${-acc * C}`); c.setAttribute("transform", "rotate(-90 130 130)"); ds.appendChild(c);
            tl.to(c, { attr: { style: `fill:none;stroke:${col};stroke-width:56;stroke-linecap:butt;stroke-dasharray:${f * C - 3} ${C};stroke-dashoffset:${-acc * C}` }, duration: 0.35, ease: EZ.land }, W[96] + k * 0.18); acc += f;
            const r = txt(dn, 340, 104 + k * 62, 28, `<span style="color:${col}">●</span>&nbsp;${lab}`); txt(dn, 790, 104 + k * 62, 28, Math.round(f * 100) + "%", "width:100px;text-align:right;color:#6b6b6b"); appear(r, W[96] + k * 0.18, 0.3, { x: 20 }); });
          const so = mk(WORLD, "src", "left:3204px;top:1370px", "Example numbers"); appear(so, W[90]);
          camTo(W[95] - 0.25, 3700, 880, 0.95, 0.9);
          camTo(W[95] + 0.7, 3700, 900, 0.98, W[101] - W[95] - 1.3, EZ.drift);
        }
        /* ============ 10 · In the US, online stores can even launch an agent that answers customer questions inside Marlo. ============ */
        {
          camFly(W[101] - 0.3, 3700, 2160, 1.0, 1.0);
          const us = mk(WORLD, "tag", "left:3290px;top:1820px;background:#f1f1f1;color:#0d0d0d;font-size:30px;padding:10px 20px", "United States · online shops"); popIn(us, W[103] - 0.05);
          const node = (x, y, html, label) => { const n = mk(WORLD, "abs", `left:${x - 105}px;top:${y - 105}px;width:210px;height:210px`, html); const l = txt(WORLD, x - 150, y + 120, 30, label, "width:300px;text-align:center;font-weight:600"); return [n, l]; };
          const cu = node(3330, 2100, `<div style="width:210px;height:210px;border-radius:50%;background:#f1f1f1;display:flex;align-items:center;justify-content:center">${ic(I.user, 96, "#3a3a3a", 1.8)}</div>`, "Customer");
          const ag = node(3700, 2100, `<div style="width:210px;height:210px;border-radius:52px;background:${BLUE2};display:flex;align-items:center;justify-content:center;box-shadow:0 20px 50px rgba(47,128,255,.35)"><img src="${R}shop-logo.svg" style="width:118px;height:118px;border-radius:28px"/></div>`, "Shop Agent");
          const yi = node(4070, 2100, `<div style="width:210px;height:210px;border-radius:36px;background:#fff;border:1.5px solid #e3e3e3;box-shadow:0 14px 40px rgba(0,0,0,.08);padding:30px 26px;font:600 26px/52px Inter">${["Products", "Policies", "Prices"].map((t) => `<div>${t}</div>`).join("")}</div>`, "Your info");
          [cu, ag, yi].forEach(([n, l], k) => { popIn(n, [W[104], W[108], W[110]][k] - 0.05, 0.45); appear(l, [W[104], W[108], W[110]][k] + 0.1); });
          wire("M3955,2100 L3815,2100", W[110] + 0.25, 0.35, { col: BLUE2, w: 6 }); wire("M3815,2100 l26,-18 M3815,2100 l26,18", W[110] + 0.55, 0.15, { col: BLUE2, w: 6 });
          wire("M3445,2070 L3585,2070", W[111] + 0.05, 0.3, { col: "#0d0d0d", w: 5 }); wire("M3585,2070 l-24,-16 M3585,2070 l-24,16", W[111] + 0.3, 0.12, { col: "#0d0d0d", w: 5 });
          wire("M3585,2130 L3445,2130", W[112] + 0.05, 0.3, { col: BLUE2, w: 5 }); wire("M3445,2130 l24,-16 M3445,2130 l24,16", W[112] + 0.3, 0.12, { col: BLUE2, w: 5 });
          const t1 = txt(WORLD, 3440, 2000, 26, "asks", "color:#6b6b6b"), t2 = txt(WORLD, 3430, 2150, 26, "answers", `color:${BLUE2}`), t3 = txt(WORLD, 3830, 2040, 26, "reads", `color:${BLUE2}`);
          appear(t3, W[110] + 0.45); appear(t1, W[111] + 0.2); appear(t2, W[112] + 0.25);
          /* the agent chat itself */
          camTo(W[113] - 0.25, 3700, 2860, 1.0, 0.8);
          const ph = mk(WORLD, "abs", "left:3450px;top:2410px;width:500px;height:900px;border-radius:60px;background:#fff;border:1.5px solid #dcdcdc;box-shadow:0 40px 100px rgba(0,0,0,.14);overflow:hidden");
          const hd = mk(ph, "abs", `left:0;top:0;width:500px;height:120px;background:${BLUE2}`); txt(hd, 0, 56, 30, "Paper Kite Toys", "width:500px;text-align:center;color:#fff;font-weight:600"); mk(hd, "abs", "left:368px;top:62px", BADGE(30, "#ffffff"));
          const u = mk(ph, "ub", "right:24px;top:150px;width:380px;font-size:26px;padding:18px 22px;border-radius:24px", "Do you have a paint set for a six-year-old? I'd like to stay under $30.");
          appear(u, W[113] - 0.05, 0.35, { y: 30 });
          img(ph, R + "shop-logo.svg", 24, 360, 40, 40, "border-radius:10px"); const nm = txt(ph, 76, 362, 26, "Paper Kite Toys", "font-weight:600"); appear(nm, W[114] - 0.1, 0.2);
          const a = txt(ph, 24, 414, 26, "", "width:452px;line-height:1.4"); typeWrap(a, "Yes, two. The sketch kit is the easy pick for that age, and the paint box is a good second gift.", W[114], WE[116] - W[114] - 0.2);
          [[R + "thumb-sketch.svg", "Pocket sketch kit", "$16.00"], [R + "thumb-paint.svg", "Paint box set", "$22.00"]].forEach(([im, n, p], k) => { const c = mk(ph, "abs", `left:${24 + k * 232}px;top:600px;width:220px;height:250px`);
            img(c, im, 0, 0, 220, 170, "border-radius:18px"); txt(c, 4, 180, 24, n, "font-weight:600;white-space:nowrap"); txt(c, 4, 214, 24, p, "color:#6b6b6b"); appear(c, W[116] - 0.1 + k * 0.12, 0.35, { y: 20 }); });
          const so = mk(WORLD, "src", "left:3330px;top:3330px;width:740px;text-align:center;white-space:normal;line-height:1.3", "Agent chats are labelled and kept apart from Marlo's own answers"); appear(so, W[115]);
        }
