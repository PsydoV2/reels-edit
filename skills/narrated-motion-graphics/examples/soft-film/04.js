        /* ============ D · Then the page became gentle code. Each word. Each fade. Each slow glide. ============ */
        {
          const t0 = W[20] - 0.45, t1 = W[33] - 0.45, tm = Math.max(WE[25] + 0.1, W[26] - 0.5), to = WE[32] + 0.15, s = scene("d", t0, W[33] + 0.4);
          full(P.silk); tl.fromTo(P.silk, { opacity: 0 }, { opacity: 1, duration: 0.9, ease: "power2.inOut" }, t0 - 0.3); drift(P.silk, t0 - 0.4, t1 + 0.5, 1.03, 1.1);
          const wash = mk(s, "abs", "inset:0;background:linear-gradient(90deg, rgba(250,245,236,0.62) 0%, rgba(250,245,236,0.2) 55%, rgba(250,245,236,0.1) 100%)"); tl.fromTo(wash, { opacity: 0 }, { opacity: 1, duration: 0.8 }, t0 - 0.2);
          /* the claim */
          const h1 = line(s, "", "left:150px;top:330px;font-size:66px", [20, 21, 22, 23], { maxW: 830 });
          const h2 = line(s, "em ac", "left:144px;top:412px;font-size:190px", [24, 25], { d: 0.9, y: 24, blur: 18, maxW: 830 });
          blurOut(h1, tm, 0.34); blurOut(h2, tm + 0.03, 0.36);
          /* the code it wrote: plain lines that say what the picture is doing */
          const card = mk(s, "glass", "left:1030px;top:286px;width:760px;height:470px"); rise(card, W[20] + 0.2, 1.1);
          mk(card, "lbl", "left:46px;top:34px", "scene.html");
          const code = ['title.<b>blurIn</b>({ over: 0.75 })', 'sky.<b>pushIn</b>({ to: 1.08, over: 5 })', 'card.<b>rise</b>({ from: 70 })', 'word.<b>fade</b>({ to: 1, over: 1.6 })', 'line.<b>drift</b>({ x: 80, over: 3 })'];
          const rows = code.map((c, k) => { const hl = mk(card, "abs", `left:26px;right:26px;top:${82 + k * 72}px;height:60px;border-radius:14px;background:rgba(242,106,27,0.13)`); gsap.set(hl, { opacity: 0 }); const r = mk(card, "t mono", `left:46px;top:${94 + k * 72}px;font-size:29px;color:#3a352f`, c.replace(/<b>/g, `<b style="color:${ACC};font-weight:500">`)); blurIn(r, W[21] + 0.1 + k * 0.42, 0.7, { y: 10, blur: 8 }); return hl; });
          /* three phrases, each doing what it says */
          const ph = [[26, 27, 0], [28, 29, 3], [30, 32, 4]].map(([a, z, row], k) => {
            const items = []; for (let i = a; i <= z; i++) items.push(i === a ? [i, "mu"] : [i, "em"]);
            const l = line(s, "", `left:150px;top:${318 + k * 138}px;font-size:92px;font-weight:300`, items, { d: k === 1 ? 1.5 : 0.7, blur: k === 1 ? 4 : 14, y: k === 1 ? 0 : 16, maxW: 800 });
            tl.to(rows[row], { opacity: 1, duration: 0.5, ease: "power2.out" }, W[a] - 0.1); tl.to(rows[row], { opacity: 0, duration: 0.8 }, WE[z] + 0.9);
            if (k === 2) tl.fromTo(l, { x: 0 }, { x: 30, duration: t1 - W[a], ease: "sine.inOut", immediateRender: false }, W[a]);
            if (k < 2) tl.to(l, { opacity: 0.5, duration: 0.8 }, W[[28, 30][k]] - 0.2);
            return l; });
          [...ph, card].forEach((e, k) => blurOut(e, to + k * 0.03, 0.4)); tl.to(wash, { opacity: 0, duration: 0.4 }, to + 0.1);
          tl.to(P.silk, { opacity: 0, duration: 0.55, ease: "power2.inOut" }, to + 0.1);
        }
