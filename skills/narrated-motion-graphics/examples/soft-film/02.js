        /* ============ B · No camera. No studio. No schedule. ============ */
        {
          const t0 = W[7] - 0.35, t1 = W[13] - 0.4, s = scene("b", t0, W[13] + 0.3);
          const icons = [
            '<rect x="20" y="44" width="160" height="108" rx="22"/><circle cx="100" cy="98" r="33"/><path d="M68 44l13-22h38l13 22"/>',
            '<path d="M20 44H180M20 92H180M20 140H180"/><circle cx="72" cy="44" r="14" style="fill:#f6f0e6"/><circle cx="132" cy="92" r="14" style="fill:#f6f0e6"/><circle cx="92" cy="140" r="14" style="fill:#f6f0e6"/>',
            '<rect x="20" y="34" width="104" height="28" rx="9"/><rect x="62" y="78" width="118" height="28" rx="9"/><rect x="34" y="122" width="86" height="28" rx="9"/><path d="M98 14V168"/>'];
          [0, 1, 2].forEach((k) => {
            const cx = 420 + k * 540, a = 7 + k * 2, g = mk(s, "abs", `left:${cx - 300}px;top:330px;width:600px;height:420px`);
            const ic = svg(g, 200, 0, 200, 180, icons[k]); gsap.set(ic, { scale: 1.3, transformOrigin: "50% 100%" }); [...ic.children].forEach((c, n) => stroke(c, W[a] - 0.2 + n * 0.12, 1.0));
            const ln = line(g, "", "left:0;top:232px;width:600px;text-align:center;font-size:72px", [[a, "mu"], a + 1]);
            const noun = ln.words[1]; noun.style.position = "relative";
            const st = mk(noun, "abs", `left:-8px;right:-8px;top:54%;height:5px;border-radius:5px;background:${ACC};transform-origin:0 50%`); gsap.set(st, { scaleX: 0 });
            const ts = WE[a + 1] + 0.03; tl.to(st, { scaleX: 1, duration: 0.34, ease: "power2.out" }, ts); if (k < 2) tl.to(g, { opacity: 0.42, duration: 0.5, ease: "power1.out" }, ts + 0.2);
            tl.fromTo(g, { y: 0 }, { y: -14, duration: t1 - W[a], ease: "none", immediateRender: false }, W[a]);
            blurOut(g, WE[12] + 0.42 + k * 0.03, 0.34);
          });
        }
