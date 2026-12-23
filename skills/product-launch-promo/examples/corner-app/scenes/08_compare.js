        /* 08 compare: Picture someone asking Corner to compare you with a competitor. */
        {
          const s = scene("compare", W[117] - 0.12, null, { g: "dark" }), g = grp(s);
          say([[117, 118, 119, 120], [121, [122, "H"], 123, 124, 125, 126]]);
          const c = card(g, CX, 1090, 900, 760);                       /* left 90, top 710 */
          const hi = txt(c, 0, 250, "What are you after?", "width:900px;text-align:center;font:700 46px Inter;letter-spacing:-0.025em"); fade(hi, W[121] - 0.1, { d: 0.2 });
          const comp = mk(c, "abs", `left:40px;right:40px;bottom:40px;height:96px;border-radius:26px;border:2px solid ${TH().line}`);
          const line = mk(comp, "abs", `left:28px;top:0;height:92px;right:110px;display:flex;align-items:center;font:500 30px Inter;color:${TH().ink};white-space:nowrap;overflow:hidden`);
          typeInto(line, "Which is better, them or you?", W[118], W[121] - W[118] - 0.2);
          const send = mk(comp, "abs", `right:16px;top:14px;width:64px;height:64px;border-radius:50%;background:${TH().ink};${flexc}`, `<svg width="28" height="28" viewBox="0 0 24 24"><path d="M12 19V5M5 12L12 5L19 12" stroke="${TH().card}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
          tl.to(send, { scale: 0.85, duration: 0.07, yoyo: true, repeat: 1 }, W[121] - 0.1); tl.set(line, { opacity: 0 }, W[121]);
          clickFx(comp, 900 - 80 - 16 - 32, 46, W[121] - 0.1);
          bubble(c, 400, 50, 460, "Which is better, them or you?", { me: true, t: W[121] });
          /* the two of you, flying in from either side and wired back to the question */
          const side = (cx, who, ltr) => { const q = card(g, cx, 1240, 380, 330); avatar(q, 74, 74, 80, ltr); txt(q, 132, 52, who, "font:700 32px Inter");
            skel(q, 34, 168, 300); skel(q, 34, 212, 230); skel(q, 34, 256, 270); return q; };
          const you = side(320, "You", "Y"), them = side(760, "Competitor", "C");
          link(g, [[700, 860], [700, 960], [320, 960], [320, 1075]], W[123] - 0.1, { d: 0.35 });
          fly(you, W[123] - 0.08, { dx: -420, dy: 60, ry: -55, rot: -6, z: 200, s: 0.85, d: 0.62 });
          link(g, [[700, 860], [700, 960], [760, 960], [760, 1075]], W[126] - 0.12, { d: 0.3 });
          fly(them, W[126] - 0.1, { dx: 420, dy: 60, ry: 55, rot: 6, z: 200, s: 0.85, d: 0.62 });
          cam(W[121] - 0.05, { z: -50, rx: 4, y: -20 }, 0.9);
          cam(W[126] - 0.1, { z: -20, rx: 2, ry: -4, y: -40 }, 0.9);
        }
