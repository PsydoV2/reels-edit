        /* 04 hub: Open Shop Desk in the sidebar and claim your business. Verify it with your phone, email, website or storefront. */
        {
          const s = scene("hub", W[45] - 0.12, null, { g: "dark" }), g = grp(s);
          say([[45, 46, 47], [48, 49, 50, 51, [52, "H"], 53, 54]]);
          /* the sidebar (card: left 90, top 702; rows 100 tall from y 720) */
          const L = listCard(g, CX, 920, 900, [
            { icon: ico("message-square", 34), title: "Explore" }, { icon: ico("search", 34), title: "Search" },
            { icon: ico("file-text", 34), title: "Saved" }, { icon: ico("store", 34), title: "Shop Desk" } ], { rowH: 100 });
          L.enter(W[45] - 0.1, 0.06);
          L.focus(0, W[45] + 0.1); L.focus(3, W[46] - 0.05);
          const cu = cursor(g, 760, 790, W[45] + 0.05); cu.to(640, 1072, W[46] - 0.15, 0.42); cu.click(W[47] + 0.12);
          /* the claim card flies up under it, wired to the row that opened it */
          const cl = card(g, CX, 1390, 900, 230);                      /* left 90, top 1275 */
          txt(cl, 50, 52, "Claim your business", "font:700 40px Inter;letter-spacing:-0.025em"); sub(cl, 52, 112, "So Corner has your real details", "font-size:28px");
          const b = button(cl, 590, 70, 260, 90, "Claim");
          link(g, [[540, 1138], [540, 1275]], W[48] - 0.1, { d: 0.3, dot: false });
          fly(cl, W[48] - 0.05, { dx: 0, dy: 300, rot: 4, z: 200, s: 0.85, d: 0.62 });
          cu.to(90 + 590 + 140, 1275 + 70 + 50, W[51] - 0.32, 0.45); cu.click(W[52] + 0.04);
          b.press(W[52] + 0.04, "Claimed");
          bits(g, 90 + 590 + 130, 1275 + 115, W[52] + 0.08, { n: 16, speed: 560 });
          const ok = tick(cl, 470, 74, 46, ORANGE); pop(ok, W[53], { sfx: "ding", gain: -7, from: 0.4 });
          cam(W[48] - 0.15, { y: -170, rx: 3, z: 40 }, 0.95);
        }
        {
          const s = scene("verify", W[55] - 0.06, null), g = grp(s);
          say([[[55, "H"], 56, 57, 58, 59], [60, 61, 62, 63]]);
          /* your business in the middle, the four ways to verify wired around it */
          const hubC = card(g, CX, 1100, 300, 300);                   /* x 390-690, y 950-1250 */
          mk(hubC, "abs", `left:96px;top:58px;width:108px;height:108px;border-radius:26px;background:#26272b;${flexc}`, ico("store", 58));
          txt(hubC, 0, 196, "Your business", "width:300px;text-align:center;font:700 31px Inter;letter-spacing:-0.015em");
          fly(hubC, W[55] - 0.04, { dy: 0, rot: 0, z: 380, s: 0.6, d: 0.6, sfx: false });
          const way = (cx, cy, ic, t, sb, w) => { const m = card(g, cx, cy, 380, 200);
            mk(m, "abs", `left:30px;top:34px;width:72px;height:72px;border-radius:18px;background:#26272b;${flexc}`, ic);
            txt(m, 124, 40, t, "font:700 34px Inter;letter-spacing:-0.02em"); sub(m, 124, 90, sb, "font-size:24px;white-space:normal;width:230px;line-height:1.25");
            return m; };
          const P = [
            [275, 820, ico("smartphone", 38), "Phone", "A code by text or call", W[59], [[500, 950], [500, 820], [465, 820]], -1, -1],
            [805, 820, ico("mail", 38), "Email", "A code to your inbox", W[60], [[580, 950], [580, 820], [615, 820]], 1, -1],
            [275, 1380, ico("globe", 38), "Website", "A DNS record on your domain", W[61], [[500, 1250], [500, 1380], [465, 1380]], -1, 1],
            [805, 1380, ico("store", 38), "Storefront", "Connect your store", W[63], [[580, 1250], [580, 1380], [615, 1380]], 1, 1] ];
          /* four empty slots show where the ways will land, so the frame is never empty while "Verify" holds */
          P.forEach(([cx, cy], i) => pop(bx(g, cx, cy, 380, 200, `border-radius:28px;border:2.5px dashed ${TH().faint}`), W[55] + 0.08 + i * 0.06, { sfx: false, from: 0.94 }));
          P.forEach(([cx, cy, ic, t, sb, at, pts, sx, sy], i) => { const m = way(cx, cy, ic, t, sb);
            fly(m, at - 0.12, { dx: sx * 260, dy: sy * 220, rot: sx * sy * 10, ry: sx * 30, z: 260, s: 0.8, d: 0.6, sfx: i ? false : "swish" });
            link(g, pts, at - 0.06, { d: 0.32 });
            cam(at - 0.14, { ry: -sx * 5, rx: sy * 3, x: -sx * 34, y: -sy * 30 }, 0.7); });
          const done = tick(hubC, 252, 50, 50, ORANGE); pop(done, W[63] + 0.36, { sfx: "ding", gain: -6, from: 0.4 });
          ring(g, 390, 950, 300, 300, W[63] + 0.3, { r: 30, sfx: false });
          bits(g, CX, 950, W[63] + 0.4, { n: 14, speed: 480 });
          cam(W[63] + 0.45, { ry: 0, rx: 0, x: 0, y: 0, z: 70 }, 0.9);
        }
