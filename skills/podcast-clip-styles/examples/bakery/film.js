// The bakery example: the timing. Word times come from words.json (python3 clip.py words prints them).
const K = Kit(), { tl, $, $$, at, set, on, drive, rng, E, step, rise, decode, word, draw, pop } = K;

// ---- how the footage is framed in each of the speaker's scenes: [zoom, slide x], and the point the zoom holds still (their face)
K.shot("A", (t) => [1.085 + 0.4 * E(-6 * t) + 0.022 * t, -36], "35% 33%");                 // opens pushed in, settles, keeps creeping
K.shot("D", (t) => [1.05 + 0.02 * Math.max(0, t - 5.6), 0], "26% 32%");
K.shot("K", (t) => { const q = step(t, 13.1, 7, 12); return [1.1 + 0.012 * Math.max(0, t - 11.4) + 0.11 * q, -112 - 18 * q]; }, "42% 35%");   // a slow push that tightens on "you will"

// the ledger sheet steps up one row as each question lands
K.slide("#Bg", (t) => [0, 262 - 131 * (t > 2.72 ? 1 - E(-11 * (t - 2.72)) : 0) - 131 * (t > 3.34 ? 1 - E(-11 * (t - 3.34)) : 0)]);

// A  you have to weigh your starter
decode("#Anum", 0.96, 0.32, 7); draw("#Aul", 1.26, 0.3);

// B  the ledger steps up a row with each question
[[2.5, 0.14], [3.13, 0.14], [3.6, 0.2]].forEach(([t], i) => {
  draw("#g" + i + "a", t, 0.3);
  if (i === 1) draw("#g1b", t + 0.2, 0.16); else { set("#g" + i + "b", { opacity: 1 }, t + 0.16); tl.fromTo("#g" + i + "b", i ? { scaleX: 0, transformOrigin: "0% 50%" } : { scale: 0.4, transformOrigin: "40% 50%" }, i ? { scaleX: 1, duration: 0.3, ease: "expo.out", immediateRender: false } : { scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, at(t + 0.16)); }
  pop("#q" + i, t + [0.16, 0.16, 0.24][i], { from: 0.3, rot: -24, origin: "50% 70%" });
});

// C  a million times: the count runs away, the wall fills with tally marks
const cnt = $("#cnt"), fmt = (v) => String(v).replace(/\B(?=(\d{3})+(?!\d))/g, "<i>,</i>");
on("#cnt", 4.4); drive(at(4.4), 0.44, (p) => { const v = p >= 1 ? 1000000 : Math.max(1, Math.floor(Math.pow(10, 6 * p))), h = fmt(v); if (cnt.innerHTML !== h) cnt.innerHTML = h; });
tl.fromTo("#cnt", { scale: 1.05 }, { scale: 1, duration: 0.5, ease: "expo.out", immediateRender: false }, at(4.84));
rise("#Ctimes", 4.92);
{ const cv = $("#tally"), c = cv.getContext("2d"), R = rng(21), G = []; for (let r = 0; r < 11; r++) for (let k = 0; k < 22; k++) G.push([40 + k * 86 + (R() - 0.5) * 10, 22 + r * 98 + (R() - 0.5) * 8, (R() - 0.5) * 0.12, R()]);
  drive(4.3, 1.5, (p) => { c.clearRect(0, 0, 1920, 1080); const n = Math.floor(G.length * Math.pow(p, 1.7)); c.lineCap = "round"; c.lineWidth = 3.2;
    for (let i = 0; i < n; i++) { const [x, y, a, o] = G[i]; c.strokeStyle = `rgba(220,231,213,${0.08 + o * 0.09})`; c.save(); c.translate(x, y); c.rotate(a); c.beginPath(); for (let j = 0; j < 4; j++) { c.moveTo(j * 13, 0); c.lineTo(j * 13 + 2, 56); } c.moveTo(-9, 44); c.lineTo(50, 10); c.stroke(); c.restore(); } }); }

// D  I bake this every day
draw("#Dul", 6.62, 0.32);

// G  croissants: the cards pile in, one turns red
rise("#Gcomp", 8.12, { st: 0.014 });
$$(".card").forEach((k) => { const t = 8.12 + +k.dataset.o * 0.028; on(k, t); tl.fromTo(k, { scale: 0.55 }, { scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, at(t)); });
set("#k13", { backgroundColor: "#EA4A2C", borderColor: "#EA4A2C", zIndex: 2 }, 8.88); tl.fromTo("#k13", { scale: 1 }, { scale: 1.16, duration: 0.5, ease: "expo.out", immediateRender: false }, at(8.88));
tl.to($$(".card").filter((k) => k.id !== "k13"), { opacity: 0.34, duration: 0.3, ease: "power2.out" }, at(8.88)); draw("#Gring", 8.96, 0.3);

// H  bake bread: the dough line climbs out of the red, crosses the rim, and the hour gets circled
draw("#Hax", 9.14, 0.4); gsap.set("#Htk", { opacity: 0 }); tl.to("#Htk", { opacity: 1, duration: 0.2 }, 9.3);
tl.fromTo("#Hdash", { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.42, ease: "power2.out", immediateRender: false }, at(9.56)); gsap.set("#Hdash", { clipPath: "inset(0% 100% 0% 0%)" });
["#Hc1", "#Hc2"].forEach((s) => draw(s, 9.34, 0.82, "none"));
set("#Hdot", { opacity: 1 }, 9.9); tl.fromTo("#Hdot", { scale: 0.2, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.35, ease: "back.out(3)", immediateRender: false }, at(9.9));
set("#Hring", { opacity: 0.9 }, 9.9); tl.fromTo("#Hring", { scale: 1, transformOrigin: "50% 50%" }, { scale: 4.6, opacity: 0, duration: 0.6, ease: "expo.out", immediateRender: false }, at(9.9));
draw("#Hdrop", 10.04, 0.24); draw("#Hmo", 10.36, 0.34);

// K  the turn: back on the speaker, then burn, loaf, yourself
on("#still", 10.6); tl.set("#still", { opacity: 0 }, 11.485);
decode("#Knum", 12.72, 0.28, 3);
tl.to("#K1", { opacity: 0, y: -22, duration: 0.09, ease: "power2.in" }, at(13.1) - 0.09);
[["you", 13.12, 13.2], ["will", 13.2, 13.46], ["only", 13.46, 13.68], ["burn", 13.68, 13.86, { c: "red", st: 'font-family:"Helvetica Neue", Helvetica, Arial, sans-serif;font-style:italic;font-weight:400;font-size:300px;letter-spacing:-.02em;top:-110px;left:-10px' }], ["the", 13.86, 14.04]].forEach((w) => word("#Kw", w[0], w[1], w[2], w[3]));
tl.to("#wash", { opacity: 1, duration: 0.34, ease: "power2.out" }, at(13.68));
on("#Kbig", 14.04); tl.fromTo("#Kbig", { scale: 1.42, y: 30 }, { scale: 1, y: 0, duration: 0.5, ease: "expo.out", immediateRender: false }, at(14.04));
rise("#Kmy", 15.06); draw("#Kul", 15.44, 0.32);

K.done();
