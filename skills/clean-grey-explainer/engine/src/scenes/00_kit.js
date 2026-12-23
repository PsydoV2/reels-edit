        /* ---------- film-wide kit (clean style) ----------
           Scene files are pasted into one function in name order; top-level consts here are visible to every scene. */
        const CX = VW / 2;
        const SH = "0 2px 6px rgba(0,0,0,.07), 16px 26px 46px rgba(0,0,0,.21)";
        const SHS = "0 1px 3px rgba(0,0,0,.08), 8px 14px 26px rgba(0,0,0,.17)";
        const LG = (n) => "assets/logos/" + n, IC = (n) => "assets/icons/" + n;   /* reel.py logo <slug> / reel.py icon <name> */
        /* lineOf(i): [first, last] word index of the script line word i is on */
        const lineOf = (i) => LINES.find(([a, b]) => a <= i && i <= b) || [i, i];
        const img = (src, s, css = "") => `<img src="${src}" alt="" style="width:${s}px;height:${s}px;object-fit:contain;display:block;${css}">`;
        /* bx: a box centred on (cx, cy) */
        const bx = (p, cx, cy, w, h, css = "", html = "") => mk(p, "abs", `left:${cx - w / 2}px;top:${cy - h / 2}px;width:${w}px;height:${h}px;${css}`, html);
        const flexc = "display:flex;align-items:center;justify-content:center;";
        const tile = (p, cx, cy, s, inner, css = "") => bx(p, cx, cy, s, s, `background:#fff;border-radius:${s * 0.24}px;box-shadow:${SH};${flexc}${css}`, inner);
        const circ = (p, cx, cy, s, inner, css = "") => bx(p, cx, cy, s, s, `background:#fff;border-radius:50%;box-shadow:${SH};${flexc}${css}`, inner);
        const card = (p, cx, cy, w, h, css = "", html = "") => bx(p, cx, cy, w, h, `background:#fff;border-radius:24px;box-shadow:${SH};overflow:hidden;${css}`, html);
        const txt = (p, x, y, html, css = "") => mk(p, "abs", `left:${x}px;top:${y}px;white-space:nowrap;${css}`, html);
        /* chip: a small rounded label centred on (cx, cy) */
        const chip = (p, cx, cy, html, css = "") => { const e = mk(p, "abs", `left:0;top:0;transform:translate(-50%,-50%);white-space:nowrap;background:#fff;border-radius:16px;padding:12px 22px;font-weight:600;font-size:34px;color:#2b2b2b;box-shadow:${SHS};${css}`, html); const w = mk(p, "abs", `left:${cx}px;top:${cy}px;width:0;height:0`); w.appendChild(e); return w; };

        /* connector lines: thin dark strokes that draw themselves (an SVG path in frame coordinates) */
        const wire = (p, d, t, dur = 0.4, css = "") => { const s = svg(p, 0, 0, VW, VH, `<path d="${d}" style="${css}"/>`); stroke(s.firstChild, t, dur); return s; };

        /* the Claude mark (orange asterisk), the pixel mascot and other drawn objects */
        const star = (p, cx, cy, s) => bx(p, cx, cy, s, s, "", img("assets/claude.svg", s));
        function clawd(p, cx, cy, w, o = {}) {
          const h = w * 0.8, c = o.color || "#d97757";
          const eyes = o.eyes === "band" ? `<rect x="18" y="8" width="114" height="20" rx="3" fill="#232323"/><rect x="132" y="12" width="14" height="5" fill="#232323" transform="rotate(18 132 12)"/>`
            : o.eyes === "closed" ? `<rect x="38" y="20" width="16" height="5" fill="#1b1b1b"/><rect x="96" y="20" width="16" height="5" fill="#1b1b1b"/>`
            : `<rect x="40" y="12" width="12" height="12" fill="#151515"/><rect x="98" y="12" width="12" height="12" fill="#151515"/>`;
          const body = `<svg width="${w}" height="${h}" viewBox="0 0 150 120"><rect x="25" y="0" width="100" height="74" fill="${c}"/><rect x="0" y="24" width="25" height="25" fill="${c}"/><rect x="125" y="24" width="25" height="25" fill="${c}"/>
            <rect x="25" y="74" width="12" height="26" fill="${c}"/><rect x="50" y="74" width="12" height="26" fill="${c}"/><rect x="88" y="74" width="12" height="26" fill="${c}"/><rect x="113" y="74" width="12" height="26" fill="${c}"/>
            <rect x="25" y="0" width="100" height="3" fill="#fff" opacity=".18"/>${eyes}</svg>`;
          const e = bx(p, cx, cy, w, h);
          mk(e, "abs", `inset:0;filter:drop-shadow(14px 22px 16px rgba(0,0,0,.24))`, body);
          return e;
        }

        /* real code from this film, shown scrolling in the editor card (see 00a_code.js, written by tools/gen_code.py) */
        const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
        function hl(line) {
          const re = /(\/\*.*?\*\/|\/\*.*$|\/\/.*$|"[^"]*"|'[^']*'|`[^`]*`|\b(?:const|let|function|return|if|else|for|new|of|true|false|null)\b|=>|\b\d+(?:\.\d+)?\b|\b[A-Za-z_$][\w$]*(?=\())/g;
          let outS = "", last = 0, m;
          while ((m = re.exec(line))) { outS += esc(line.slice(last, m.index)); const tk = m[0];
            const col = tk.startsWith("/*") || tk.startsWith("//") ? "#6a9955" : /^["'`]/.test(tk) ? "#ce9178" : /^\d/.test(tk) ? "#b5cea8" : /^(const|let|function|return|if|else|for|new|of|true|false|null|=>)$/.test(tk) ? "#c586c0" : "#dcdcaa";
            outS += `<span style="color:${col}">${esc(tk)}</span>`; last = m.index + tk.length; }
          return outS + esc(line.slice(last));
        }
        /* codeCard: a dark editor window; .body scrolls (tween its y) */
        function codeCard(p, cx, cy, w, h, o = {}) {
          const el = card(p, cx, cy, w, h, `background:#1d1e22;border-radius:22px`);
          const bar = mk(el, "win-bar", `height:58px;background:#25262b;border-bottom:1px solid #333`, `<div class="dotw" style="background:#ff5f57"></div><div class="dotw" style="background:#febc2e"></div><div class="dotw" style="background:#28c840"></div><div style="margin-left:18px;font:500 24px 'JetBrains Mono',monospace;color:#9a9a9a">${o.file || "film.html"}</div>`);
          const view = mk(el, "abs", `left:0;top:58px;right:0;bottom:0;overflow:hidden`);
          const body = mk(view, "abs", `left:0;top:14px;right:0`);
          const fs = o.fs || 21, lh = Math.round(fs * 1.55), lines = (o.lines || CODE_LINES);   /* o.lines: your own lines (any code, a config, a diff) */
          const band = (ln) => !o.diff ? "" : /^\+/.test(ln) ? "background:rgba(40,200,64,.16);" : /^-/.test(ln) ? "background:rgba(255,95,87,.18);" : "";
          const rows = lines.map((ln, i) => mk(body, "abs", `left:0;top:${i * lh}px;width:100%;height:${lh}px;font:400 ${fs}px/${lh}px 'JetBrains Mono',monospace;color:#d4d4d4;white-space:pre;padding-left:${fs * 3.6}px;${band(ln)}`,
            `<span style="position:absolute;left:${fs * 0.6}px;width:${fs * 2.2}px;text-align:right;color:#5b5d63">${i + 1}</span>${hl(ln)}`));
          return { el, bar, view, body, rows, lh };
        }
        /* browser: a light window with a URL bar; .content is the page area */
        function browser(p, cx, cy, w, h, url) {
          const el = card(p, cx, cy, w, h, `border-radius:22px;background:#fff`);
          const bar = mk(el, "win-bar", `height:62px;background:#f2f2f2;border-bottom:1px solid #e2e2e2`, `<div class="dotw" style="background:#ff5f57"></div><div class="dotw" style="background:#febc2e"></div><div class="dotw" style="background:#28c840"></div>`);
          const urlEl = mk(bar, "", `margin-left:16px;flex:1;height:40px;border-radius:20px;background:#fff;border:1px solid #e3e3e3;font:500 22px "Inter";color:#777;display:flex;align-items:center;padding-left:18px;white-space:nowrap;overflow:hidden`, url || "");
          const content = mk(el, "abs", `left:0;top:62px;right:0;bottom:0;overflow:hidden;background:#e5e5e5`);
          return { el, bar, urlEl, content };
        }
        /* phone: black bezel with an island; .screen is the display */
        function phone(p, cx, cy, w, h) {
          const el = bx(p, cx, cy, w, h, `background:#111;border-radius:${w * 0.15}px;box-shadow:${SH};padding:${w * 0.032}px`);
          const screen = mk(el, "abs", `left:${w * 0.032}px;top:${w * 0.032}px;right:${w * 0.032}px;bottom:${w * 0.032}px;border-radius:${w * 0.12}px;overflow:hidden;background:#fff`);
          mk(el, "abs", `left:50%;top:${w * 0.055}px;width:${w * 0.3}px;height:${w * 0.075}px;margin-left:${-w * 0.15}px;border-radius:${w * 0.04}px;background:#111;z-index:5`);
          return { el, screen };
        }
        /* vid: a real clip (a plate) inside a card: a stretch of THIS film's own draft, cut by `python3 reel.py plates`.
           It plays from o.at (default: the start of the scene it is in) to the end of that scene. o.from = the draft
           second the clip starts at (left out: the tool picks a stretch with no clips in it). A grey "clip" box stands in
           until the plates exist. */
        function vid(parent, id, x, y, w, h, r = 0, o = {}) {
          EV.plates.push({ id, start: o.at != null ? o.at : CUR ? CUR.t0 : 0, end: CUR ? CUR.t1 : DUR, from: o.from != null ? o.from : null, w, h });
          const pl = plate(id);
          if (pl) { parent.appendChild(pl); put(pl, x, y, w, h, r); gsap.set(pl, { opacity: 1 }); return pl; }
          return mk(parent, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${r}px;background:#d6d6d6;${flexc};color:#999;font:600 ${Math.max(18, w * 0.08)}px Inter`, "clip");
        }
        /* still: a real frame from this film as an image (a grey placeholder until it exists) */
        const still = (n) => { EV.stills = Math.max(EV.stills, n); if (CUR && !EV.stillScenes.some((q) => q[0] === CUR.t0)) EV.stillScenes.push([CUR.t0, CUR.t1]); return `assets/stills/f${String(n).padStart(2, "0")}.jpg`; };
        function fileIcon(p, cx, cy, s, label, col) {
          const e = bx(p, cx, cy, s, s * 1.25);
          mk(e, "abs", `inset:0;filter:drop-shadow(12px 18px 18px rgba(0,0,0,.22))`, `<svg width="${s}" height="${s * 1.25}" viewBox="0 0 100 125"><path d="M8 4H66L96 34V117Q96 121 92 121H8Q4 121 4 117V8Q4 4 8 4Z" fill="#fff"/><path d="M66 4V30Q66 34 70 34H96" fill="#e9e9e9"/>
            <rect x="4" y="74" width="92" height="30" fill="${col}"/><text x="50" y="96" text-anchor="middle" font-family="Inter" font-weight="800" font-size="21" fill="#fff">${label}</text><path d="M40 36L64 52L40 68Z" fill="#2b2b2b"/></svg>`);
          return e;
        }
        /* xBadge: the dark circled cross */
        const xBadge = (p, cx, cy, s) => bx(p, cx, cy, s, s, `filter:drop-shadow(4px 8px 8px rgba(0,0,0,.25))`, `<svg width="${s}" height="${s}" viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="#2b2b2b"/><path d="M13 13L27 27M27 13L13 27" stroke="#fff" stroke-width="4.5" stroke-linecap="round"/></svg>`);
        const check = (p, cx, cy, s, col = "#22a55b") => bx(p, cx, cy, s, s, `filter:drop-shadow(4px 8px 8px rgba(0,0,0,.22))`, `<svg width="${s}" height="${s}" viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="${col}"/><path d="M11 20.5L17.5 27L29 14" stroke="#fff" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
        /* a group that moves as one (a "camera" for one scene) */
        const grp = (p) => mk(p, "abs", "left:0;top:0;width:" + VW + "px;height:" + VH + "px");

        /* ===================== RECIPES: whole pieces from the example film, ready to reuse =====================
           Each lands on word times. docs/kit.md says when to use which; examples/video-as-code shows them in a film. */

        /* ampBars(t0, t1, n): n bar heights (0-1) from the voice's real loudness between t0 and t1 (tools/gen_amp.py) */
        function ampBars(t0, t1, n) {
          const a = Math.max(0, Math.floor(t0 * AMP_RATE)), b = Math.max(a + n, Math.ceil(t1 * AMP_RATE)), seg = AMP_ALL.slice(a, b), out = [];
          for (let k = 0; k < n; k++) { const i0 = Math.floor((k * seg.length) / n), i1 = Math.max(i0 + 1, Math.floor(((k + 1) * seg.length) / n)), q = seg.slice(i0, i1);
            out.push(q.length ? Math.sqrt(q.reduce((x, y) => x + y * y, 0) / q.length) : 0); }
          const mx = Math.max(...out, 1e-6); return out.map((v) => Math.pow(v / mx, 0.7));
        }

        /* waveCard(p, cx, cy, i0, i1, o): the voice's real waveform for words i0..i1; a playhead runs across it and each
           word drops onto it as it is said. o: { w: 940, h: 380, bars: 56, words: true }. Returns the card. */
        function waveCard(p, cx, cy, i0, i1, o = {}) {
          const w = o.w || 940, h = o.h || 380, X0 = 70, XW = w - 140, MID = h / 2, NB = o.bars || 56, bw = 8, step = XW / NB;
          const ta = W[i0] - 0.05, tb = WE[i1], AMP = ampBars(ta, tb, NB), wc = card(p, cx, cy, w, h);
          const light = mk(wc, "abs", `left:0;top:0;width:${w}px;height:${h}px`), darkW = mk(wc, "abs", `left:0;top:0;width:${X0}px;height:${h}px;overflow:hidden`), dark = mk(darkW, "abs", `left:0;top:0;width:${w}px;height:${h}px`);
          AMP.forEach((a, k) => { const bh = 14 + h * 0.4 * a, x = X0 + k * step + (step - bw) / 2;
            mk(light, "abs", `left:${x}px;top:${MID - bh / 2}px;width:${bw}px;height:${bh}px;border-radius:4px;background:#d3d3d3`);
            mk(dark, "abs", `left:${x}px;top:${MID - bh / 2}px;width:${bw}px;height:${bh}px;border-radius:4px;background:#2b2b2b`); });
          gsap.set([light, dark], { scaleY: 0, transformOrigin: `50% ${MID}px` }); tl.to([light, dark], { scaleY: 1, duration: 0.55, ease: "expo.out" }, P0(ta));
          tl.fromTo(darkW, { width: X0 }, { width: X0 + XW, duration: tb - ta, ease: "none", immediateRender: false }, P0(ta));
          const ph = mk(wc, "abs", `left:${X0 - 2}px;top:${MID - 120}px;width:5px;height:240px;border-radius:3px;background:#f26a1b`);
          tl.fromTo(ph, { x: 0 }, { x: XW, duration: tb - ta, ease: "none", immediateRender: false }, P0(ta));
          if (o.words !== false) for (let i = i0; i <= i1; i++) { const x = X0 + (XW * (W[i] - ta)) / (tb - ta), up = (i - i0) % 2 === 0;
            const c = mk(wc, "abs", `left:${Math.max(16, x - 6)}px;top:${up ? 26 : h - 68}px;font-weight:700;font-size:28px;color:#2b2b2b;white-space:nowrap;letter-spacing:-0.01em`, TX[i].replace(/[.,!?]$/, ""));
            gsap.set(c, { opacity: 0, y: up ? 10 : -10 }); tl.to(c, { opacity: 1, y: 0, duration: 0.2, ease: "power2.out" }, W[i] - 0.04);
            const tick = mk(wc, "abs", `left:${x}px;top:${up ? 66 : h - 84}px;width:2px;height:18px;background:#f26a1b;opacity:0`); tl.to(tick, { opacity: 1, duration: 0.1, ease: "none" }, W[i] - 0.04); }
          return wc;
        }

        /* chatPhone(p, cx, cy, o): a phone with a chat app. o: { w: 450, h: 920, title: "Claude", icon (html), first (the
           assistant's opening line), placeholder, user: "#efebe2" (your bubble), accent: "#d97757" (send button) }.
           .turn(text, tTypeStart, tSend, reply): types text in the composer, sends it, the reply fades in 0.6 s later;
           the thread scrolls by itself when it fills. Returns { el, screen, msgs, turn }. */
        function chatPhone(p, cx, cy, o = {}) {
          const PWd = o.w || 450, PHt = o.h || 920, ph = phone(p, cx, cy, PWd, PHt), sc = ph.screen, SW = PWd - 2 * PWd * 0.032, areaH = PHt - 2 * PWd * 0.032 - 270;
          sc.style.background = "#faf9f5";
          mk(sc, "abs", "left:0;right:0;top:0;height:150px;border-bottom:1px solid #e8e5dc;background:#faf9f5;z-index:2", `<div style="position:absolute;left:0;right:0;top:78px;${flexc};gap:12px;font-weight:700;font-size:30px;color:#1f1f1f">${o.icon || img("assets/claude.svg", 34)}${o.title || "Claude"}</div>`);
          const area = mk(sc, "abs", "left:0;right:0;top:150px;bottom:120px;overflow:hidden"), msgs = mk(area, "abs", "left:0;top:0;right:0;height:3000px");
          const comp = mk(sc, "abs", "left:18px;right:18px;bottom:24px;height:84px;border-radius:28px;background:#fff;border:1.5px solid #e3e1d9;z-index:3");
          const send = mk(comp, "abs", `right:12px;top:14px;width:54px;height:54px;border-radius:50%;background:${o.accent || "#d97757"};${flexc}`, `<svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 19V5M5 12L12 5L19 12" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
          const holder = mk(comp, "abs", "left:24px;top:24px;font:500 27px Inter;color:#9b9a95;white-space:nowrap", o.placeholder || "Reply to Claude…");
          const bot = (y, text) => mk(msgs, "abs", `left:22px;top:${y}px;width:${SW - 60}px;font:500 26px/1.35 Inter;color:#2b2b2b;padding-left:44px`, `<div style="position:absolute;left:0;top:2px">${o.icon || img("assets/claude.svg", 30)}</div>${text}`);
          const user = (y, text) => mk(msgs, "abs", `right:20px;top:${y}px;max-width:${SW - 90}px;background:${o.user || "#efebe2"};border-radius:22px;padding:14px 22px;font:500 27px/1.3 Inter;color:#1f1f1f`, text);
          let y = 28, scrolled = 0;
          if (o.first) { bot(y, o.first); y += 112; }
          function turn(text, ta, tsend, reply) {
            const line = mk(comp, "abs", "left:24px;top:22px;right:84px;font:500 28px Inter;color:#1f1f1f;white-space:nowrap;overflow:hidden");
            typeInto(line, text, ta, Math.max(0.3, tsend - 0.14 - ta));
            tl.set(holder, { opacity: 0 }, ta); tl.set(line, { display: "none" }, tsend - 0.06); tl.set(holder, { opacity: 1 }, tsend - 0.06);
            tl.to(send, { scale: 0.82, duration: 0.07, ease: "power2.out", yoyo: true, repeat: 1 }, tsend - 0.12);
            const u = user(y, text); gsap.set(u, { opacity: 0, y: 30, scale: 0.9, transformOrigin: "100% 100%" });
            tl.to(u, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.6)" }, tsend - 0.06); autoSfx(tsend - 0.06, "pop", -2);
            const lines = Math.ceil((text.length * 15) / (SW - 134)); y += 66 + 35 * Math.max(0, lines - 1) + 30;
            if (reply) { const r = bot(y, reply); gsap.set(r, { opacity: 0, y: 14 }); tl.to(r, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, tsend + 0.62); autoSfx(tsend + 0.62, "pop", -8);
              y += 35 * Math.ceil((reply.length * 14.5) / (SW - 104)) + 40; }
            if (y - scrolled > areaH - 30) { scrolled = y - areaH * 0.62; tl.to(msgs, { y: -scrolled, duration: 0.5, ease: "power3.inOut" }, tsend + 0.15); }
          }
          return { el: ph.el, screen: sc, msgs, turn };
        }

        /* progressCard(p, cx, cy, ta, tb, o): a card whose bar fills from ta to tb while a counter runs, then says Done.
           o: { w: 840, label: "Rendering", done: "Done", total: this film's frame count, unit: "frames" }. */
        function progressCard(p, cx, cy, ta, tb, o = {}) {
          const w = o.w || 840, rc = card(p, cx, cy, w, 200), label = o.label || "Rendering";
          const total = o.total != null ? o.total : Math.round(DUR * 30), unit = o.unit != null ? o.unit : "frames", fmt = (n) => n.toLocaleString("en-US");
          const lab = mk(rc, "abs", "left:44px;top:40px;font-weight:700;font-size:38px;color:#1f1f1f;letter-spacing:-0.02em", label);
          const cnt = mk(rc, "abs", "right:44px;top:46px;font-weight:500;font-size:30px;color:#888", `0 / ${fmt(total)} ${unit}`);
          mk(rc, "abs", "left:44px;right:44px;top:122px;height:26px;border-radius:13px;background:#e8e8e8");
          const fill = mk(rc, "abs", "left:44px;top:122px;width:0;height:26px;border-radius:13px;background:#2b2b2b");
          tl.to(fill, { width: w - 88, duration: Math.max(0.2, tb - ta), ease: "power1.inOut" }, P0(ta));
          let last = "";
          ticks.push((T) => { if (T < ta - 0.5 || T > tb + 2) return; const u = clamp((T - ta) / Math.max(0.2, tb - ta)), e = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
            const v = `${fmt(Math.round(total * e))} / ${fmt(total)} ${unit}`; if (v !== last) { cnt.textContent = v; last = v; lab.textContent = u >= 1 ? o.done || "Done" : label; } });
          autoSfx(tb + 0.02, "ding", -2);
          return rc;
        }

        /* markTile(p, el, cx, cy, t, kind, s): stamp a cross ("x", and dim el) or a tick ("check") on a tile at (cx, cy) */
        function markTile(p, el, cx, cy, t, kind = "x", s = 64) {
          const b = kind === "x" ? xBadge(p, cx, cy, s) : check(p, cx, cy, s);
          pop(b, t, { from: 0, sfx: kind === "x" ? "marker" : "ding", gain: -4 });
          if (kind === "x" && el) tl.to(el, { opacity: 0.45, duration: 0.25, ease: "none" }, t + 0.05);
          return b;
        }

        /* small drawn icons for tiles: ICON.warning(s), ICON.gear(s), ICON.question(s) */
        const ICON = {
          warning: (s) => `<svg width="${s}" height="${s * 0.89}" viewBox="0 0 100 90"><path d="M44 8Q50 -1 56 8L96 76Q100 84 91 84H9Q0 84 4 76Z" fill="#f26a1b"/><rect x="45.5" y="28" width="9" height="30" rx="4.5" fill="#fff"/><circle cx="50" cy="69" r="5.2" fill="#fff"/></svg>`,
          gear: (s) => `<svg width="${s}" height="${s}" viewBox="0 0 100 100"><path fill="#2b2b2b" d="M43 4h14l2 12 9 4 10-7 10 10-7 10 4 9 12 2v14l-12 2-4 9 7 10-10 10-10-7-9 4-2 12H43l-2-12-9-4-10 7-10-10 7-10-4-9-12-2V43l12-2 4-9-7-10 10-10 10 7 9-4z"/><circle cx="50" cy="50" r="15" fill="#e5e5e5"/></svg>`,
          question: (s) => `<div style="font-weight:800;font-size:${s}px;line-height:1;color:#2b2b2b;text-shadow:6px 10px 14px rgba(0,0,0,.18)">?</div>`,
        };

        /* endCard(o): the comment-for-a-DM ending (an Instagram comment box types the keyword and posts; a DM with the file
           drops in under it), held to the end. Only when the run was given something to send (SKILL.md, hard rule 5).
           o: { keyword: "FRAMES", wKey: word index of the keyword, wSend: word the DM drops on, wHi: word that lights the
           file, file: "narrated-motion-graphics.zip", fileSub: "Claude Code skill", fileIcon (html), avatar: (s) => html for the sender's picture,
           t0 (default: the start of the keyword's script line; the scene before must be gone by then) }.
           The narration (say) for these words stays in the scene file. */
        function endCard(o) {
          const t0 = o.t0 != null ? o.t0 : W[lineOf(o.wKey)[0]] - 0.14, s = scene("cta", t0, null), g = grp(s), RING = "conic-gradient(#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5,#feda75)";
          const cc = card(g, CX, 470, 900, 320);
          mk(cc, "abs", "left:0;right:0;top:30px;text-align:center;font-weight:700;font-size:32px;color:#1f1f1f", "Comments");
          mk(cc, "abs", "left:0;right:0;top:94px;height:1px;background:#ececec");
          mk(cc, "abs", `left:44px;top:170px;width:78px;height:78px;border-radius:50%;background:${RING};padding:5px`, `<div style="width:100%;height:100%;border-radius:50%;background:#fff;padding:4px"><div style="width:100%;height:100%;border-radius:50%;background:#2b2b2b;${flexc};color:#fff;font:700 24px Inter">you</div></div>`);
          const inp = mk(cc, "abs", "left:146px;right:40px;top:166px;height:88px;border-radius:44px;border:2px solid #dbdbdb");
          const holder = mk(inp, "abs", "left:32px;top:24px;font:500 30px Inter;color:#9a9a9a", "Add a comment…");
          const typed = mk(inp, "abs", "left:32px;top:21px;font:800 34px Inter;color:#f26a1b;letter-spacing:0.01em");
          const post = mk(inp, "abs", "right:30px;top:24px;font:700 30px Inter;color:#b3dbfb", "Post");
          rise(cc, t0 + 0.02, { y: 140 });
          const ig = tile(g, 150, 330, 120, img(LG("instagram.svg"), 76)); pop(ig, t0 + 0.16, { gain: -3 });
          const ta = W[o.wKey] - 0.06, tb = Math.max(ta + 0.25, WE[o.wKey] - 0.04);
          tl.set(holder, { opacity: 0 }, ta); typeInto(typed, o.keyword, ta, tb - ta);
          tl.to(post, { color: "#0095f6", duration: 0.1, ease: "none" }, tb);
          tl.to(post, { scale: 0.85, duration: 0.07, ease: "power2.out", yoyo: true, repeat: 1 }, tb + 0.12); autoSfx(tb + 0.12, "pop", -1);
          const tS = W[o.wSend != null ? o.wSend : o.wKey + 3];
          wire(g, `M${CX} 632 V 742`, tS - 0.24, 0.3);
          const dm = card(g, CX, 905, 820, 300);
          mk(dm, "abs", `left:36px;top:30px;width:58px;height:58px;border-radius:50%;background:${RING};padding:4px`, `<div style="width:100%;height:100%;border-radius:50%;background:#fff;${flexc}">${o.avatar ? o.avatar(30) : personIcon(30)}</div>`);
          mk(dm, "abs", "left:112px;top:30px;font:700 30px Inter;color:#1f1f1f", HANDLE || "@yourhandle");
          mk(dm, "abs", "left:112px;top:68px;font:500 25px Inter;color:#8e8e8e", "sent you a file");
          const fileC = mk(dm, "abs", "left:36px;right:36px;top:128px;height:136px;border-radius:22px;background:#f3f3f3;border:2px solid #f3f3f3");
          mk(fileC, "abs", `left:22px;top:22px;width:92px;height:92px;border-radius:22px;background:#fff;box-shadow:${SHS};${flexc}`, o.fileIcon || docIcon(56));
          mk(fileC, "abs", "left:138px;top:28px;font:700 36px Inter;color:#1f1f1f;letter-spacing:-0.02em;white-space:nowrap", o.file || "the-file.zip");
          mk(fileC, "abs", "left:138px;top:76px;font:500 27px Inter;color:#8e8e8e;white-space:nowrap", o.fileSub || "");
          rise(dm, tS - 0.14, { y: 150 });
          if (o.wHi != null) { tl.to(fileC, { borderColor: "#f26a1b", duration: 0.2, ease: "none" }, W[o.wHi] - 0.05); tl.to(fileC, { scale: 1.04, duration: 0.16, ease: "power2.out", yoyo: true, repeat: 1 }, W[o.wHi] - 0.05); autoSfx(W[o.wHi] - 0.05, "ding", -4); }
          drift(g, t0, DUR, 1, 1.03);
          return g;
        }

        /* plain stand-ins for a profile picture and a file, used when a scene gives no avatar or fileIcon */
        const personIcon = (s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="#2b2b2b"><circle cx="12" cy="8" r="4.4"/><path d="M3.5 21c.6-4.6 4-7 8.5-7s7.9 2.4 8.5 7z"/></svg>`;
        const docIcon = (s) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="#2b2b2b" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><path d="M6 2.5h8l4.5 4.5v14.5h-12.5z"/><path d="M14 2.5v4.5h4.5M9 12.5h6M9 16.5h6"/></svg>`;

        /* followCard(o): the plain ending: a profile card whose Follow button turns to Following on a word, held to the end.
           o: { wFollow: word index the button flips on, name (default HANDLE), line (default config.json bio), avatar: (s) => html,
           t0 (default: the start of that script line; the scene before must be gone by then) }. */
        function followCard(o) {
          const t0 = o.t0 != null ? o.t0 : W[lineOf(o.wFollow)[0]] - 0.14, s = scene("cta", t0, null), g = grp(s);
          const pc = card(g, CX, 640, 860, 420);
          mk(pc, "abs", `left:50%;top:56px;width:150px;height:150px;margin-left:-75px;border-radius:50%;background:conic-gradient(#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5,#feda75);padding:6px`, `<div style="width:100%;height:100%;border-radius:50%;background:#fff;${flexc}">${o.avatar ? o.avatar(80) : personIcon(80)}</div>`);
          mk(pc, "abs", "left:0;right:0;top:226px;text-align:center;font:800 44px Inter;color:#1f1f1f;letter-spacing:-0.02em", o.name || HANDLE || "@yourhandle");
          mk(pc, "abs", "left:0;right:0;top:284px;text-align:center;font:500 28px Inter;color:#8e8e8e", o.line != null ? o.line : BIO);
          const btn = mk(pc, "abs", "left:50%;top:336px;width:300px;height:64px;margin-left:-150px;border-radius:16px;background:#0095f6;color:#fff;font:700 30px Inter;" + flexc, "Follow");
          rise(pc, t0 + 0.02, { y: 140 });
          const tf = W[o.wFollow] - 0.05;
          tl.to(btn, { scale: 0.9, duration: 0.08, ease: "power2.out", yoyo: true, repeat: 1 }, tf);
          tl.set(btn, { background: "#efefef", color: "#1f1f1f" }, tf + 0.08); let fl = ""; ticks.push((T) => { const v = T >= tf + 0.08 ? "Following" : "Follow"; if (v !== fl) { btn.textContent = v; fl = v; } }); autoSfx(tf, "ding", -3);
          drift(g, t0, DUR, 1, 1.03);
          return g;
        }
