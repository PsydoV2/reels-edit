        /* ===== words 170-183: "Comment FRAMES, and I'll send you the short guide I used to make this." =====
           An Instagram comment box types FRAMES and posts; a DM with the guide drops in under it. Holds to the end. */
        {
          const t0 = W[170] - 0.14, s = scene("cta", t0, null), g = grp(s);
          const cc = card(g, CX, 470, 900, 320);
          mk(cc, "abs", "left:0;right:0;top:30px;text-align:center;font-weight:700;font-size:32px;color:#1f1f1f", "Comments");
          mk(cc, "abs", "left:0;right:0;top:94px;height:1px;background:#ececec");
          mk(cc, "abs", "left:44px;top:170px;width:78px;height:78px;border-radius:50%;background:conic-gradient(#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5,#feda75);padding:5px", `<div style="width:100%;height:100%;border-radius:50%;background:#fff;padding:4px"><div style="width:100%;height:100%;border-radius:50%;background:#2b2b2b;${flexc};color:#fff;font:700 24px Inter">you</div></div>`);
          const inp = mk(cc, "abs", "left:146px;right:40px;top:166px;height:88px;border-radius:44px;border:2px solid #dbdbdb");
          const holder = mk(inp, "abs", "left:32px;top:24px;font:500 30px Inter;color:#9a9a9a", "Add a comment…");
          const typed = mk(inp, "abs", "left:32px;top:21px;font:800 34px Inter;color:#f26a1b;letter-spacing:0.01em");
          const post = mk(inp, "abs", "right:30px;top:24px;font:700 30px Inter;color:#b3dbfb", "Post");
          rise(cc, W[170] - 0.12, { y: 140 });
          const ig = tile(g, 150, 330, 120, img(LG("instagram.svg"), 76)); pop(ig, W[170] + 0.02);
          const ta = W[171] - 0.06, tb = WE[171] - 0.04;
          tl.set(holder, { opacity: 0 }, ta); typeInto(typed, "FRAMES", ta, tb - ta);
          tl.to(post, { color: "#0095f6", duration: 0.1, ease: "none" }, tb);
          tl.to(post, { scale: 0.85, duration: 0.07, ease: "power2.out", yoyo: true, repeat: 1 }, tb + 0.12); sfx(tb + 0.12, "pop", -1);
          wire(g, `M${CX} 632 V 742`, W[173] - 0.1, 0.3);
          const dm = card(g, CX, 905, 820, 300);
          mk(dm, "abs", "left:36px;top:30px;width:58px;height:58px;border-radius:50%;background:conic-gradient(#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5,#feda75);padding:4px", `<div style="width:100%;height:100%;border-radius:50%;background:#fff;${flexc}">${personIcon(30)}</div>`);
          mk(dm, "abs", "left:112px;top:30px;font:700 30px Inter;color:#1f1f1f", HANDLE || "@yourhandle");
          mk(dm, "abs", "left:112px;top:68px;font:500 25px Inter;color:#8e8e8e", "sent you a file");
          const fileC = mk(dm, "abs", "left:36px;right:36px;top:128px;height:136px;border-radius:22px;background:#f3f3f3;border:2px solid #f3f3f3");
          mk(fileC, "abs", `left:22px;top:22px;width:92px;height:92px;border-radius:22px;background:#fff;box-shadow:${SHS};${flexc}`, docIcon(56));
          mk(fileC, "abs", "left:138px;top:28px;font:700 36px Inter;color:#1f1f1f;letter-spacing:-0.02em", "reel-guide.pdf");
          mk(fileC, "abs", "left:138px;top:76px;font:500 27px Inter;color:#8e8e8e", "PDF, 6 pages");
          rise(dm, W[174] - 0.14, { y: 150 });
          tl.to(fileC, { borderColor: "#f26a1b", duration: 0.2, ease: "none" }, W[178] - 0.05); sfx(W[178] - 0.05, "ding", -4);
          tl.to(fileC, { scale: 1.04, duration: 0.16, ease: "power2.out", yoyo: true, repeat: 1 }, W[178] - 0.05);
          say([[[170, "b"], [171, "obox"]]]);
          say([[172, 173, 174, 175], [176, [177, "b"], [178, "B"]], [179, 180, 181, 182, 183]]);
          drift(g, t0, DUR, 1, 1.03);
        }
