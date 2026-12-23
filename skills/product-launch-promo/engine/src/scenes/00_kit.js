        /* ---------- film-wide kit (product-launch-promo) ----------
           Scene files are pasted into one function in name order; top-level consts here are visible to every scene.
           Every piece takes its colours from the ground of the scene it is built in (TH()), so build it after scene(). */
        const CX = VW / 2;
        const LG = (n) => "assets/logos/" + n, IC = (n) => "assets/icons/" + n;   /* reel.py logo <slug> / reel.py icon <name> */
        const lineOf = (i) => LINES.find(([a, b]) => a <= i && i <= b) || [i, i];
        const img = (src, s, css = "") => `<img src="${src}" alt="" style="width:${s}px;height:${s}px;object-fit:contain;display:block;${css}">`;
        const flexc = "display:flex;align-items:center;justify-content:center;";
        /* bx: a box centred on (cx, cy) */
        const bx = (p, cx, cy, w, h, css = "", html = "") => mk(p, "abs", `left:${cx - w / 2}px;top:${cy - h / 2}px;width:${w}px;height:${h}px;${css}`, html);
        const txt = (p, x, y, html, css = "") => mk(p, "abs", `left:${x}px;top:${y}px;white-space:nowrap;color:${TH().ink};${css}`, html);
        /* txtR: text whose RIGHT edge sits `right` px from the parent's right edge */
        const txtR = (p, right, y, html, css = "") => mk(p, "abs", `right:${right}px;top:${y}px;white-space:nowrap;text-align:right;color:${TH().ink};${css}`, html);
        const sub = (p, x, y, html, css = "") => txt(p, x, y, html, `font:500 26px Inter;color:${TH().sub};${css}`);
        /* grp(s): a full-frame layer on a scene's stage that keeps depth, so pieces on it can fly in from in front of the card */
        const grp = (p) => mk(p, "abs g3", `left:0;top:0;width:${VW}px;height:${VH}px`);

        /* card: the product card (white with a long warm shadow on light; near-black with a hairline edge on dark) */
        const card = (p, cx, cy, w, h, css = "", html = "") => bx(p, cx, cy, w, h, `background:${TH().card};border-radius:28px;box-shadow:${TH().shadow}, inset 0 0 0 1.5px ${TH().edge};overflow:hidden;${css}`, html);
        /* panel: a flat block inside a card */
        const panel = (p, x, y, w, h, css = "", html = "") => mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:18px;background:${TH().g === "dark" ? "#242529" : "#f7f4f1"};${css}`, html);
        /* tile: the glossy rounded tile (white ceramic on light, smoked glass on dark), for real logos */
        const tile = (p, cx, cy, s, inner, css = "") => { const d = TH().g === "dark";
          return bx(p, cx, cy, s, s, `border-radius:${s * 0.26}px;${flexc}background:${d ? "linear-gradient(180deg,#2e2e33,#17171a)" : "linear-gradient(180deg,#ffffff,#f3efeb)"};
            box-shadow:inset 0 2px 0 ${d ? "rgba(255,255,255,.14)" : "#fff"}, inset 0 -${s * 0.05}px ${s * 0.08}px ${d ? "rgba(0,0,0,.35)" : "rgba(92,70,50,.08)"}, 0 ${s * 0.14}px ${s * 0.3}px ${d ? "rgba(0,0,0,.45)" : "rgba(92,70,50,.18)"};${css}`, inner); };
        const logo = (p, cx, cy, s, file, k = 0.58) => tile(p, cx, cy, s, img(file.includes("/") ? file : LG(file), Math.round(s * k)));

        /* ===== state pieces: each lands on a word time ===== */
        /* listCard(p, cx, cy, w, items, o): rows of { icon (html), title, sub, right (html) }. o: { rowH: 104, head,
           rank: true (numbers down the left that stay in their slots while rows move) }.
           .focus(i, t): the outline steps to row i. .check(i, t): row i gets a tick. .enter(t, gap): the rows slide in
           from alternate sides. .order([2, 0, 1], t): the rows physically move so item 2 is on top. .scan(t): a streak
           of light across the rows. Returns { el, rows, focus, check, enter, order, scan }. */
        function listCard(p, cx, cy, w, items, o = {}) {
          const rh = o.rowH || 104, head = o.head ? 86 : 0, h = head + items.length * rh + 36, el = card(p, cx, cy, w, h), th = TH(), rk = o.rank ? 60 : 0;
          if (o.head) { txt(el, 36, 30, o.head, "font:700 32px Inter;letter-spacing:-0.02em"); mk(el, "abs", `left:0;right:0;top:${head}px;height:1.5px;background:${th.line}`); }
          if (o.rank) items.forEach((_, i) => txt(el, 26, head + 18 + i * rh + rh / 2 - 21, String(i + 1), `font:800 38px 'Inter Tight';width:44px;text-align:center;color:${th.sub}`));
          const rows = items.map((it, i) => { const y = head + 18 + i * rh, r = mk(el, "abs", `left:${18 + rk}px;right:18px;top:${y}px;height:${rh}px;border-radius:20px`);
            if (it.icon) mk(r, "abs", `left:18px;top:${(rh - 60) / 2}px;width:60px;height:60px;border-radius:16px;${flexc};background:${th.g === "dark" ? "#26272b" : "#f4f0ec"}`, it.icon);
            const x0 = it.icon ? 100 : 22;
            txt(r, x0, it.sub ? rh / 2 - 34 : rh / 2 - 19, it.title, "font:600 32px Inter;letter-spacing:-0.015em");
            if (it.sub) sub(r, x0, rh / 2 + 6, it.sub);
            if (it.right) mk(r, "abs", `right:20px;top:0;height:${rh}px;${flexc}`, it.right);
            return r; });
          const ring = mk(el, "abs", `left:14px;right:14px;top:${head + 18}px;height:${rh}px;border-radius:20px;border:3px solid ${th.ink};opacity:0`);
          let on = false;
          const focus = (i, t) => { const y = head + 18 + i * rh; if (!on) { gsap.set(ring, { top: y }); tl.to(ring, { opacity: 1, duration: 0.2, ease: "none" }, P0(t)); on = true; }
            else tl.to(ring, { top: y, duration: 0.34, ease: "power3.out" }, P0(t)); autoSfx(t, "tick", -10); };
          const check = (i, t) => { const c = tick(rows[i], w - 36 - rk - 70, rh / 2, 44); pop(c, t, { sfx: "tick", gain: -8 }); return c; };
          const enter = (t, gap = 0.09) => rows.forEach((r, i) => fly(r, t + i * gap, { dx: i % 2 ? 150 : -150, dy: 0, rot: 0, z: 0, s: 0.97, d: 0.5, sfx: i ? false : "swish" }));
          const slot = items.map((_, i) => i);
          const order = (seq, t, d = 0.55) => { seq.forEach((item, k) => { const r = rows[item], up = k < slot[item];
            if (k !== slot[item]) { tl.to(r, { top: head + 18 + k * rh, duration: d, ease: "power3.inOut" }, P0(t));
              if (up) { tl.set(r, { zIndex: 3, background: th.card, boxShadow: th.shadowS }, P0(t)); tl.to(r, { scale: 1.035, duration: d / 2, ease: "power2.out", yoyo: true, repeat: 1 }, P0(t)); tl.set(r, { zIndex: 0, boxShadow: "none" }, P0(t + d)); } }
            slot[item] = k; }); autoSfx(t, "swish", -10); };
          return { el, rows, focus, check, enter, order, scan: (t, d) => scan(el, w, h, t, { d }), rowH: rh, head };
        }
        /* tick(p, cx, cy, s, col): a filled round check (ink by default) */
        const tick = (p, cx, cy, s, col) => bx(p, cx, cy, s, s, "", `<svg width="${s}" height="${s}" viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="${col || TH().ink}"/><path d="M11.5 20.5L17.5 26.5L28.5 14.5" stroke="${col ? "#fff" : TH().card}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
        /* meter(p, x, y, w, o): a track with a fill. .to(frac, t, d): fills to frac. o: { h: 18, col } */
        function meter(p, x, y, w, o = {}) {
          const h = o.h || 18, th = TH(), tr = mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${h / 2}px;background:${th.track}`);
          const f = mk(tr, "abs", `left:0;top:0;height:${h}px;width:0;border-radius:${h / 2}px;background:${o.col || th.fill}`);
          return { el: tr, fill: f, to: (frac, t, d = 0.6) => tl.to(f, { width: w * frac, duration: d, ease: "power3.out" }, P0(t)) };
        }
        /* counter(el, to, t0, t1, o): the text of el rolls from o.from (0) to `to`. o: { fmt: (n) => text, sfx: false } */
        function counter(el, to, t0, t1, o = {}) {
          const from = o.from || 0, fmt = o.fmt || ((n) => Math.round(n).toLocaleString("en-US")); let last = "";
          ticks.push((T) => { const u = clamp((T - t0) / Math.max(0.1, t1 - t0)), v = fmt(lerp(from, to, 1 - Math.pow(1 - u, 3))); if (v !== last) { el.textContent = v; last = v; } });
          if (o.sfx !== false) autoSfx(t0, "type", -14, [t1 - t0, 9]);
          return el;
        }
        /* lineChart(p, x, y, w, h, pts, t0, t1, o): a line (pts are 0-1 heights) that draws from t0 to t1, with a soft
           fill under it and a dot that lands at the end. o: { col, fill: true, dot: true } */
        function lineChart(p, x, y, w, h, pts, t0, t1, o = {}) {
          const th = TH(), col = o.col || th.ink, n = pts.length - 1, P = pts.map((v, i) => [(w * i) / n, h - v * h]);
          let d = `M${P[0][0]} ${P[0][1]}`; for (let i = 1; i <= n; i++) { const [x0, y0] = P[i - 1], [x1, y1] = P[i], mx = (x0 + x1) / 2; d += ` C${mx} ${y0} ${mx} ${y1} ${x1} ${y1}`; }
          const id = "lg" + Math.floor(hash(x * 7 + y) * 1e6);
          const s = svg(p, x, y, w, h, `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${col}" stop-opacity=".14"/><stop offset="1" stop-color="${col}" stop-opacity="0"/></linearGradient></defs>
            ${o.fill !== false ? `<path d="${d} L${w} ${h} L0 ${h} Z" fill="url(#${id})" stroke="none" opacity="0"/>` : ""}<path d="${d}" fill="none" stroke="${col}" stroke-width="6" stroke-linecap="round"/>`);
          const paths = s.querySelectorAll("path"), line = paths[paths.length - 1];
          stroke(line, t0, t1 - t0, "power2.inOut");
          if (o.fill !== false) tl.to(paths[0], { opacity: 1, duration: t1 - t0, ease: "none" }, P0(t0));
          if (o.dot !== false) { const dt = bx(p, x + P[n][0], y + P[n][1], 26, 26, `border-radius:50%;background:${col};box-shadow:0 0 0 8px ${th.card}`); pop(dt, t1, { sfx: "pop", gain: -8 }); }
          return s;
        }
        /* barChart(p, x, y, w, h, vals, t0, o): bars (0-1) rise one after another from t0. o: { hero: index,
           tHero: when it shoots up, heroVal, labels: [...], col } */
        function barChart(p, x, y, w, h, vals, t0, o = {}) {
          const th = TH(), n = vals.length, gap = w * 0.035, bw = (w - gap * (n - 1)) / n, bars = [];
          vals.forEach((v, i) => { const b = mk(p, "abs", `left:${x + i * (bw + gap)}px;top:${y}px;width:${bw}px;height:${h}px;border-radius:14px;background:${i === o.hero ? (o.col || th.ink) : th.track};transform-origin:50% 100%`);
            gsap.set(b, { scaleY: 0.02 }); tl.to(b, { scaleY: v, duration: 0.5, ease: "power3.out" }, P0(t0 + i * 0.05));
            if (o.labels) sub(p, x + i * (bw + gap), y + h + 14, o.labels[i], `width:${bw}px;text-align:center;font-size:22px`); bars.push(b); });
          if (o.hero != null && o.tHero != null) { tl.to(bars[o.hero], { scaleY: o.heroVal || 1, duration: 0.5, ease: "power3.out" }, P0(o.tHero)); autoSfx(o.tHero, "up", -6); }
          return bars;
        }
        /* cursor(p, x, y, t): an arrow that fades in at t. .to(x, y, t, d) moves its tip; .click(t) presses. */
        function cursor(p, x, y, t) {
          const th = TH(), c = mk(p, "abs", `left:0;top:0;width:44px;height:52px;z-index:30;filter:drop-shadow(0 6px 10px rgba(0,0,0,.25))`,
            `<svg width="44" height="52" viewBox="0 0 44 52"><path d="M4 3L4 41L14 31L21 47L28 44L21 28L35 28Z" fill="${th.g === "dark" ? "#fff" : "#14161a"}" stroke="${th.g === "dark" ? "#14161a" : "#fff"}" stroke-width="3" stroke-linejoin="round"/></svg>`);
          gsap.set(c, { x: x - 4, y: y - 3, z: 8, opacity: 0 }); tl.to(c, { opacity: 1, duration: 0.2, ease: "none" }, P0(t));
          let px = x, py = y;      /* the tip, for the click burst (call .to and .click in time order) */
          return { el: c, to: (x2, y2, t2, d = 0.5) => { px = x2; py = y2; return tl.to(c, { x: x2 - 4, y: y2 - 3, duration: d, ease: "power3.inOut" }, P0(t2)); },
            click: (t2) => { tl.to(c, { scale: 0.84, duration: 0.07, ease: "power2.out", yoyo: true, repeat: 1, transformOrigin: "10% 6%" }, P0(t2)); autoSfx(t2, "tick", -4); clickFx(p, px, py, t2); } };
        }
        /* clickFx(p, x, y, t): the click burst: a ring and six short strokes thrown out from (x, y) */
        function clickFx(p, x, y, t) {
          const s = svg(p, 0, 0, 10, 10, `<circle cx="${x}" cy="${y}" r="8" fill="none" stroke="${ORANGE}" stroke-width="3.5"/>` + [...Array(6)].map(() => `<line stroke="${TH().ink}" stroke-width="4" stroke-linecap="round"/>`).join(""));
          const [cr, ...ls] = s.children; s.style.display = "none"; gsap.set(s, { z: 9 });
          ticks.push((T) => { const u = (T - t) / 0.42; if (u < 0 || u > 1) { setS(s, "display", "none"); return; } const e = EASE(u); setS(s, "display", "block"); setS(s, "opacity", (1 - u * u).toFixed(3));
            cr.setAttribute("r", (8 + 34 * e).toFixed(1));
            ls.forEach((l, i) => { const a = (i / 6) * 6.283 - 1.2, r1 = 18 + 26 * e, r2 = 30 + 34 * e - 10 * u; l.setAttribute("x1", (x + Math.cos(a) * r1).toFixed(1)); l.setAttribute("y1", (y + Math.sin(a) * r1).toFixed(1)); l.setAttribute("x2", (x + Math.cos(a) * Math.max(r1, r2)).toFixed(1)); l.setAttribute("y2", (y + Math.sin(a) * Math.max(r1, r2)).toFixed(1)); }); });
          return s;
        }
        /* gauge(p, cx, cy, r, o): a half-round dial. .to(frac, t, d): the needle swings there on a spring and the arc
           fills behind it. o: { col (the fill: ink), label (under the hub) } → { el, to, num (a text box under it) } */
        function gauge(p, cx, cy, r, o = {}) {
          const th = TH(), sw = Math.round(r * 0.16), path = `M${sw} ${r + sw / 2} A${r - sw / 2} ${r - sw / 2} 0 0 1 ${2 * r - sw} ${r + sw / 2}`;
          const el = mk(p, "abs", `left:${cx - r}px;top:${cy - r}px;width:${2 * r}px;height:${r + sw}px`);
          const s = svg(el, 0, 0, 2 * r, r + sw, `<path d="${path}" fill="none" stroke="${th.track}" stroke-width="${sw}" stroke-linecap="round"/><path d="${path}" pathLength="100" fill="none" stroke="${o.col || th.ink}" stroke-width="${sw}" stroke-linecap="round" stroke-dasharray="0 100"/>`);
          const fill = s.children[1];
          const nd = mk(el, "abs", `left:${r - 5}px;top:${sw * 1.4}px;width:10px;height:${r - sw * 1.4 + sw / 2}px;border-radius:5px;background:${ORANGE};transform-origin:50% 100%`);
          bx(el, r, r + sw / 2, 34, 34, `border-radius:50%;background:${th.ink};box-shadow:0 0 0 7px ${th.card}`);
          gsap.set(nd, { rotation: -90 }); let cur = 0;
          const to = (frac, t, d = 0.9) => { const a = cur; cur = frac; tl.to(nd, { rotation: -90 + 180 * frac, duration: d, ease: SPR }, P0(t)); tl.fromTo(fill, { attr: { "stroke-dasharray": `${a * 100} 100` } }, { attr: { "stroke-dasharray": `${frac * 100} 100` }, duration: d * 0.7, ease: "power3.out", immediateRender: false }, P0(t)); autoSfx(t, "up", -9); };
          if (o.label) sub(el, 0, r + sw + 16, o.label, `width:${2 * r}px;text-align:center;font-size:24px`);
          return { el, to };
        }
        /* fan(p, cx, cy, n, w, h, fill, t, o): n cards standing in a 3D arc around (cx, cy), each with faint copies
           stacked behind it in depth, flying in one after another from t. fill(card, i) draws into each card.
           o: { spread: 11 (degrees apart), R: 1100 (the arc's radius: smaller bends it more), gap: 0.07, ghosts: 2 } → the cards */
        function fan(p, cx, cy, n, w, h, fill, t, o = {}) {
          const sp = o.spread != null ? o.spread : 11, R = o.R || 1100, gap = o.gap != null ? o.gap : 0.07, gh = o.ghosts != null ? o.ghosts : 2, out = [];
          for (let i = 0; i < n; i++) { const a = (i - (n - 1) / 2) * sp, ar = (a * Math.PI) / 180, x = cx + Math.sin(ar) * R, z = -(1 - Math.cos(ar)) * R;
            const wrap = mk(p, "abs g3", `left:${x - w / 2}px;top:${cy - h / 2 + (1 - Math.cos(ar)) * R * 0.55}px;width:${w}px;height:${h}px;transform:translateZ(${z.toFixed(1)}px) rotateY(${(a * 0.9).toFixed(2)}deg) rotate(${(a * 0.4).toFixed(2)}deg)`);
            for (let k = gh; k >= 1; k--) card(wrap, w / 2, h / 2, w, h, `transform:translateZ(${-46 * k}px);opacity:${(0.42 / k).toFixed(2)}`);
            const c = card(wrap, w / 2, h / 2, w, h); fill(c, i); out.push(c);
            fly(wrap, t + Math.abs(i - (n - 1) / 2) * gap, { dy: 300, dx: (i - (n - 1) / 2) * 60, rot: (i - (n - 1) / 2) * 6, z: 260, s: 0.8, d: 0.7, sfx: i === Math.floor(n / 2) ? "swish" : false }); }
          return out;
        }
        /* button(p, x, y, w, h, label, o): a filled button. .press(t, done): presses it (and swaps the label to done).
           o: { col (fill), ink (label colour), ghost: true (outline only) } */
        function button(p, x, y, w, h, label, o = {}) {
          const th = TH(), bg = o.ghost ? "transparent" : o.col || th.ink, ink = o.ink || (o.ghost ? th.ink : th.card);
          const b = mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${Math.min(18, h / 2)}px;background:${bg};${o.ghost ? `border:2.5px solid ${th.line};` : ""}color:${ink};font:700 ${Math.round(h * 0.4)}px Inter;letter-spacing:-0.015em;${flexc}`, label);
          b.press = (t, done) => { tl.to(b, { scale: 0.95, duration: 0.08, ease: "power2.out", yoyo: true, repeat: 1 }, P0(t)); autoSfx(t, "tick", -4);
            if (done != null) { let l = ""; ticks.push((T) => { const v = T >= t + 0.12 ? done : label; if (v !== l) { b.innerHTML = v; l = v; } }); } };
          return b;
        }
        /* toggle(p, x, y, on): a switch. .flip(t) turns it on. */
        function toggle(p, x, y, on = false) {
          const th = TH(), tr = mk(p, "abs", `left:${x}px;top:${y}px;width:88px;height:50px;border-radius:25px;background:${on ? th.ink : th.track}`), k = mk(tr, "abs", `left:5px;top:5px;width:40px;height:40px;border-radius:50%;background:${th.g === "dark" && !on ? "#8d8f96" : "#fff"};box-shadow:0 2px 5px rgba(0,0,0,.2)`);
          if (on) gsap.set(k, { x: 38 });
          tr.flip = (t) => { tl.to(k, { x: 38, background: "#fff", duration: 0.22, ease: "power3.out" }, P0(t)); tl.to(tr, { background: th.ink, duration: 0.18, ease: "none" }, P0(t)); autoSfx(t, "tick", -6); };
          return tr;
        }
        /* field(p, x, y, w, label, value, t0, dur): a labelled input that types `value` from t0 over dur */
        function field(p, x, y, w, label, value, t0, dur) {
          const th = TH(); sub(p, x, y, label, "font-size:24px");
          const f = mk(p, "abs", `left:${x}px;top:${y + 38}px;width:${w}px;height:70px;border-radius:16px;border:2px solid ${th.line};background:${th.card}`);
          const v = mk(f, "abs", `left:22px;top:0;height:66px;display:flex;align-items:center;font:500 28px Inter;color:${th.ink};white-space:nowrap;overflow:hidden;right:18px`);
          if (value) typeInto(v, value, t0, dur);
          return f;
        }
        /* strike(p, x1, y1, x2, y2, t): a hand-drawn ink line across something (two make an X) */
        const strike = (p, x1, y1, x2, y2, t, o = {}) => { const s = svg(p, 0, 0, VW, VH, `<path d="M${x1} ${y1} Q${(x1 + x2) / 2 + 6} ${(y1 + y2) / 2 - 8} ${x2} ${y2}" stroke="${o.col || TH().ink}" stroke-width="${o.w || 9}" fill="none" stroke-linecap="round"/>`); stroke(s.firstChild, t, 0.22, "power2.out"); if (o.sfx !== false) autoSfx(t, "marker", -6); return s; };
        /* tag(p, cx, cy, text, t): a small label in the tilted bar, popped on at t */
        const tag = (p, cx, cy, text, t, o = {}) => { const th = TH(), e = bx(p, cx, cy, 10, 10, "overflow:visible");
          const lab = mk(e, "abs", `left:50%;top:50%;transform:translate(-50%,-50%) rotate(-2deg);white-space:nowrap;padding:6px 16px 9px;border-radius:12px;background:${o.col || th.bar};color:${o.ink || th.barInk};font:800 ${o.fs || 30}px Inter;letter-spacing:-0.02em`, text);
          if (t != null) pop(e, t, { sfx: o.sfx || "pop", gain: -6 }); return e; };
        /* avatar(p, cx, cy, s, letter): a neutral round avatar */
        const avatar = (p, cx, cy, s, letter = "") => bx(p, cx, cy, s, s, `border-radius:50%;background:${TH().g === "dark" ? "#33343a" : "#ebe6e1"};color:${TH().sub};font:700 ${s * 0.42}px Inter;${flexc}`, letter);
        /* skel(p, x, y, w, h): a grey placeholder bar for text you don't need to read */
        const skel = (p, x, y, w, h = 16) => mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${h / 2}px;background:${TH().track}`);
        /* bubble(p, x, y, w, html, o): a chat bubble. o: { me: true (right, filled), t (pops on) } */
        function bubble(p, x, y, w, html, o = {}) {
          const th = TH(), b = mk(p, "abs", `left:${x}px;top:${y}px;max-width:${w}px;padding:18px 24px;border-radius:26px;${o.me ? `background:${th.g === "dark" ? "#2c2d32" : "#f1ede9"};border-bottom-right-radius:8px` : `background:transparent;border:2px solid ${th.line};border-bottom-left-radius:8px`};font:500 28px/1.32 Inter;color:${th.ink}`, html);
          if (o.t != null) rise(b, o.t, { y: 20, sfx: "pop", gain: -8 }); return b;
        }
        /* browser(p, cx, cy, w, h, url): a window with a URL bar; .content is the page area */
        function browser(p, cx, cy, w, h, url) {
          const th = TH(), el = card(p, cx, cy, w, h);
          const bar = mk(el, "abs", `left:0;top:0;right:0;height:64px;background:${th.g === "dark" ? "#232428" : "#f6f3f0"};border-bottom:1.5px solid ${th.line};display:flex;align-items:center;gap:10px;padding:0 22px`,
            `<div style="width:15px;height:15px;border-radius:50%;background:${th.faint}"></div><div style="width:15px;height:15px;border-radius:50%;background:${th.faint}"></div><div style="width:15px;height:15px;border-radius:50%;background:${th.faint}"></div>`);
          mk(bar, "", `margin-left:16px;flex:1;height:40px;border-radius:12px;background:${th.card};font:500 22px Inter;color:${th.sub};display:flex;align-items:center;padding-left:18px;white-space:nowrap;overflow:hidden`, url || "");
          const content = mk(el, "abs", `left:0;top:64px;right:0;bottom:0;overflow:hidden`);
          return { el, bar, content };
        }
        /* phone(p, cx, cy, w, h): a phone; .screen is the display */
        function phone(p, cx, cy, w, h) {
          const th = TH(), el = bx(p, cx, cy, w, h, `background:#0f1012;border-radius:${w * 0.15}px;box-shadow:${th.shadow}`);
          const screen = mk(el, "abs", `left:${w * 0.032}px;top:${w * 0.032}px;right:${w * 0.032}px;bottom:${w * 0.032}px;border-radius:${w * 0.12}px;overflow:hidden;background:${th.card}`);
          mk(el, "abs", `left:50%;top:${w * 0.055}px;width:${w * 0.3}px;height:${w * 0.075}px;margin-left:${-w * 0.15}px;border-radius:${w * 0.04}px;background:#0f1012;z-index:5`);
          return { el, screen };
        }
        /* ico(name, s): a Lucide line icon (reel.py icon <name>), turned light on the dark ground */
        const ico = (name, s = 40) => img(IC(name + ".svg"), s, TH().g === "dark" ? "filter:invert(1) brightness(1.5)" : "");
        /* verified(s): the product's own verified badge (a product colour inside product UI is fine, like a logo) */
        const verified = (s, col = "#2f80ed") => `<svg width="${s}" height="${s}" viewBox="0 0 24 24"><path d="M12 1.5l2.6 1.9 3.2-.1 1 3 2.6 1.9-1 3 1 3-2.6 1.9-1 3-3.2-.1L12 22.5l-2.6-1.9-3.2.1-1-3-2.6-1.9 1-3-1-3 2.6-1.9 1-3 3.2.1z" fill="${col}"/><path d="M7.8 12.3l2.7 2.7 5.7-6" stroke="#fff" stroke-width="2.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
