        /* ===== words 115-134: "Because the whole video is code, every change is one sentence. Make it faster. Change the colors. Swap the music." =====
           A phone with a Claude chat: each change is typed in the composer, sent, and answered. */
        {
          const t0 = W[115] - 0.14, tX = W[135] - 0.14, s = scene("chat", t0, tX + 0.8), g = grp(s);
          const PWd = 450, PHt = 920, ph = phone(g, CX, 655, PWd, PHt), sc = ph.screen, SW = PWd - 2 * PWd * 0.032;
          sc.style.background = "#faf9f5";
          mk(sc, "abs", "left:0;right:0;top:0;height:150px;border-bottom:1px solid #e8e5dc;background:#faf9f5;z-index:2", `<div style="position:absolute;left:0;right:0;top:78px;${flexc};gap:12px;font-weight:700;font-size:30px;color:#1f1f1f">${img("assets/claude.svg", 34)}Claude</div>`);
          const area = mk(sc, "abs", "left:0;right:0;top:150px;bottom:120px;overflow:hidden"), msgs = mk(area, "abs", "left:0;top:0;right:0;height:2000px");
          const comp = mk(sc, "abs", `left:18px;right:18px;bottom:24px;height:84px;border-radius:28px;background:#fff;border:1.5px solid #e3e1d9;z-index:3`);
          const send = mk(comp, "abs", `right:12px;top:14px;width:54px;height:54px;border-radius:50%;background:#d97757;${flexc}`, `<svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 19V5M5 12L12 5L19 12" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
          const holder = mk(comp, "abs", "left:24px;top:24px;font:500 27px Inter;color:#9b9a95;white-space:nowrap", "Reply to Claude…");
          const claudeMsg = (y, text) => mk(msgs, "abs", `left:22px;top:${y}px;width:${SW - 60}px;font:500 26px/1.35 Inter;color:#2b2b2b;padding-left:44px`, `<div style="position:absolute;left:0;top:2px">${img("assets/claude.svg", 30)}</div>${text}`);
          const userMsg = (y, text) => mk(msgs, "abs", `right:20px;top:${y}px;max-width:${SW - 90}px;background:#efebe2;border-radius:22px;padding:14px 22px;font:500 27px Inter;color:#1f1f1f;white-space:nowrap`, text);
          claudeMsg(28, "Your reel is rendered. What should I change?");
          rise(ph.el, W[115] - 0.12, { y: 1100, d: 0.85 });
          const turns = [["Make it faster", W[121], W[126]], ["Change the colors", W[127] + 0.3, W[129]], ["Swap the music", W[130] + 0.3, W[132]]];
          turns.forEach(([text, ta, tsend], k) => {
            const line = mk(comp, "abs", "left:24px;top:22px;font:500 28px Inter;color:#1f1f1f;white-space:nowrap");
            typeInto(line, text, ta, Math.max(0.3, tsend - 0.14 - ta));
            tl.set(holder, { opacity: 0 }, ta); tl.set(line, { display: "none" }, tsend - 0.06); tl.set(holder, { opacity: 1 }, tsend - 0.06);
            tl.to(send, { scale: 0.82, duration: 0.07, ease: "power2.out", yoyo: true, repeat: 1 }, tsend - 0.12);
            const y = 140 + k * 200, u = userMsg(y, text), r = claudeMsg(y + 96, "Done. Re-rendered.");
            gsap.set(u, { opacity: 0, y: 30, scale: 0.9, transformOrigin: "100% 100%" }); tl.to(u, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.6)" }, tsend - 0.06); sfx(tsend - 0.06, "pop", -2); sfx(tsend + 0.62, "pop", -8);
            gsap.set(r, { opacity: 0, y: 14 }); tl.to(r, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, tsend + 0.62);
          });
          tl.to(msgs, { y: -250, duration: 0.5, ease: "power3.inOut" }, W[129] + 0.15);
          tl.to(msgs, { y: -450, duration: 0.5, ease: "power3.inOut" }, W[132] + 0.15);
          say([[[115, "i"], 116, [117, "b"]], [[118, "b"], 119, [120, "box"]]]);
          say([[[121, "b"], [122, "b"]], [123, [124, "b"], [125, "b"]]]);
          say([[[126, "b"], 127, [128, "b"]], [[129, "b"], 130, [131, "b"]], [[132, "b"], 133, [134, "b"]]], { x: 330, bullet: "arrow" });
          tl.to(ph.el, { x: -760, rotation: -10, opacity: 0, filter: "blur(12px)", duration: 0.45, ease: "power3.in" }, tX);
        }

        /* ===== words 135-144: "Claude rewrites the code and renders it again in minutes." =====
           The editor comes back with a diff, then a render bar fills to the film's real frame count. */
        {
          const t0 = W[135] - 0.14, tX = W[145] - 0.14, s = scene("render", t0, tX + 0.7), g = grp(s);
          const cc = codeCard(g, CX, 560, 840, 560, { file: "compositions/film.html", fs: 22, lines: CODE_LINES.slice(20) });
          gsap.set(cc.el, { x: 760, rotation: 6, opacity: 0 }); tl.to(cc.el, { x: 0, rotation: 0, opacity: 1, duration: 0.6, ease: "expo.out" }, t0 + 0.04); sfx(t0 + 0.04, "up", -2);
          sfx(W[136] - 0.05, "marker-2", -6); sfx(W[138] + 0.05, "marker-1", -6);
          const sk = star(g, 945, 292, 170); pop(sk, W[135] + 0.05, { from: 0 }); spin(sk, W[135], tX + 0.4, 120);
          [4, 5, 6].forEach((r, k) => {
            const top = 14 + r * cc.lh;
            const red = mk(cc.view, "abs", `left:0;right:0;top:${top}px;height:${cc.lh}px;background:rgba(255,85,85,.24);border-left:4px solid #ff5f57`);
            gsap.set(red, { opacity: 0 }); tl.to(red, { opacity: 1, duration: 0.12, ease: "none" }, W[136] - 0.05 + k * 0.08);
            const src = cc.rows[r].textContent.replace(/^\s*\d+/, "");
            const nu = src.replace(/(\d+\.\d+|\d+)/, (n) => (n.includes(".") ? (parseFloat(n) * 0.8).toFixed(2) : String(Math.round(parseInt(n, 10) * 1.25))));
            const grn = mk(cc.view, "abs", `left:0;right:0;top:${top}px;height:${cc.lh}px;background:#1d1e22;font:400 22px/${cc.lh}px 'JetBrains Mono',monospace;color:#d4d4d4;white-space:pre;padding-left:${22 * 3.6}px`,
              `<div style="position:absolute;inset:0;background:rgba(60,200,120,.22);border-left:4px solid #28c840"></div><span style="position:absolute;left:${22 * 0.6}px;width:${22 * 2.2}px;text-align:right;color:#5b5d63">${r + 1}</span><span style="position:relative">${hl(nu)}</span>`);
            gsap.set(grn, { opacity: 0 }); tl.to(grn, { opacity: 1, duration: 0.14, ease: "none" }, W[138] + 0.05 + k * 0.08);
          });
          const rc = card(g, CX, 985, 840, 200);
          const lab = mk(rc, "abs", "left:44px;top:40px;font-weight:700;font-size:38px;color:#1f1f1f;letter-spacing:-0.02em", "Rendering");
          const FR = Math.round(DUR * 30);
          const cnt = mk(rc, "abs", "right:44px;top:46px;font-weight:500;font-size:30px;color:#888", `0 / ${FR} frames`);
          mk(rc, "abs", "left:44px;right:44px;top:122px;height:26px;border-radius:13px;background:#e8e8e8");
          const fill = mk(rc, "abs", "left:44px;top:122px;width:0;height:26px;border-radius:13px;background:#2b2b2b");
          const ra = W[140] - 0.05, rb = WE[144] - 0.1;
          tl.to(fill, { width: 752, duration: rb - ra, ease: "power1.inOut" }, ra);
          let last = "";
          ticks.push((T) => { if (T < t0 || T > tX + 0.5) return; const u = clamp((T - ra) / (rb - ra)), e = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2, n = Math.round(FR * e);
            const v = `${n.toLocaleString("en-US")} / ${FR.toLocaleString("en-US")} frames`; if (v !== last) { cnt.textContent = v; last = v; lab.textContent = u >= 1 ? "Done" : "Rendering"; } });
          rise(rc, W[140] - 0.14, { y: 140 });
          const ok = check(g, CX + 380, 895, 76); pop(ok, rb + 0.02, { from: 0, sfx: "ding", gain: -2 });
          say([[[135, "b"], [136, "b"], 137, [138, "b"]], [139, [140, "b"], 141, 142], [143, [144, "B"]]]);
          drift(g, t0, tX, 1, 1.02);
          [cc.el, sk, rc, ok].forEach((e, k) => out(e, tX + k * 0.03));
        }
