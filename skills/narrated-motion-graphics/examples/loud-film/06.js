        /* ============ 6 · Now here's the clever part. (the send button floods the screen) ============ */
        {
          const fl = $("#f-flood"), tc = W[50] - 0.04, tp = W[51] - 0.04, te = W[52] - 0.2;
          label(W[47] - 0.1, "06 · WAIT");
          const a = hero(fl, [{ t: "NOW HERE'S THE", c: "k" }], { maxW: 1500 }); gsap.set(a.lines[0].ls, { opacity: 0 });
          let n = 0; [["NOW", 47], ["HERE'S", 48], ["THE", 49]].forEach(([wd, i]) => { stretchIn(a.lines[0].ls.slice(n, n + wd.length), W[i] - 0.03, { stagger: 0.016, d: 0.22 }); n += wd.length + 1; });
          tl.to(a.box, { scaleY: 0, duration: 0.07, ease: "power2.in" }, tc - 0.07);
          const c = hero(fl, [{ t: "CLEVER", c: "k", at: tc, stagger: 0.02, sy: 1.2, sx: 0.3 }], { maxW: 1640, maxH: 860 });
          tl.fromTo(c.box, { scaleX: 2.3 }, { scaleX: 1, duration: 0.5, ease: "elastic.out(1, 0.42)", immediateRender: false }, tc); shake(fl, tc + 0.02, 22);
          tl.to(c.box, { x: -2000, scaleX: 2, filter: "blur(30px)", duration: 0.12, ease: "power2.in" }, tp - 0.1); tl.set(c.box, { opacity: 0 }, tp + 0.02);
          const p = hero(fl, [{ t: "PART.", c: "k" }], { maxW: 1640, maxH: 860 });
          tl.fromTo(p.box, { x: 2000, scaleX: 2, filter: "blur(30px)" }, { immediateRender: false, x: 0, scaleX: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }, tp - 0.02); gsap.set(p.box, { opacity: 0 }); tl.set(p.box, { opacity: 1 }, tp - 0.02); shake(fl, tp + 0.1, 16);
          tl.fromTo(p.box, { scale: 1 }, { scale: 1.06, duration: te - tp - 0.2, ease: "none", immediateRender: false }, tp + 0.2);
          /* the flood shrinks into the KIT node of the next diagram */
          tl.to(p.box, { scale: 0.2, opacity: 0, duration: 0.14, ease: "power2.in" }, te - 0.08);
          tl.fromTo(fl, { clipPath: "inset(0px 0px 0px 0px round 0px)" }, { clipPath: "inset(445px 1200px 445px 200px round 46px)", duration: 0.26, ease: "power3.inOut", immediateRender: false }, te);
          tl.set(fl, { display: "none" }, te + 0.27);
        }
