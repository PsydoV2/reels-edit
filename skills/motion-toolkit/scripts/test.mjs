// Headless checks for ae-motion.js math and seek safety (no browser needed).
// Run: node scripts/test.mjs          (fetches GSAP from the CDN; GSAP=/path/to/gsap.min.js to use a local copy)
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
// GSAP warns about CSS-only props (autoAlpha, transformPerspective) on the plain objects used below
const quiet = { ...console, warn: (...a) => { if (!/Invalid property/.test(String(a[0]))) console.warn(...a); } };
const ctx = { console: quiet, Math, Object, Array, Number, String, Error, isFinite, parseFloat, Promise, setTimeout, clearTimeout, Date, RegExp, JSON };
ctx.window = ctx;
ctx.globalThis = ctx;
vm.createContext(ctx);
const GSAP_URL = 'https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js';
const gsapSrc = process.env.GSAP ? fs.readFileSync(process.env.GSAP, 'utf8') : await (await fetch(GSAP_URL)).text();
vm.runInContext(gsapSrc, ctx);
vm.runInContext(fs.readFileSync(path.join(here, '../ae-motion.js'), 'utf8'), ctx);
const { AE, gsap } = ctx;

let fails = 0, passes = 0;
const near = (a, b, eps = 1e-3) => Math.abs(a - b) <= eps;
function ok(cond, msg) { if (cond) passes++; else { fails++; console.log('FAIL', msg); } }

// curves
const easy = AE.curve('ae.easy');
ok(near(easy(0.5), 0.5), 'easy ease is symmetric');
ok(easy(0.1) < 0.1 && easy(0.9) > 0.9, 'easy ease eases both ends');
ok(near(AE.endSlope(AE.C.accel), 3, 0.05), 'accel ends at 3x speed: ' + AE.endSlope(AE.C.accel));
ok(near(AE.startSlope(AE.C.decel), 3, 0.05), 'decel starts at 3x speed: ' + AE.startSlope(AE.C.decel));
const inf = AE.influence(80, 80);
ok(inf(0.25) < easy(0.25), 'stronger influence = slower start');
const sp = AE.spring({ response: 0.45, damping: 0.6 });
ok(near(sp.ease(1), 1) && sp.ease(0) === 0, 'spring lands on 1');
let peak = 0; for (let i = 0; i <= 200; i++) peak = Math.max(peak, sp.ease(i / 200));
ok(peak > 1.02, 'damping 0.6 overshoots: ' + peak.toFixed(3));
const crit = AE.spring({ response: 0.45, damping: 1 });
let cpeak = 0; for (let i = 0; i <= 200; i++) cpeak = Math.max(cpeak, crit.ease(i / 200));
ok(cpeak <= 1.0005, 'damping 1 never overshoots');
ok(typeof AE.ease('spring(0.4,0.7)') === 'function', 'spring string parses');
ok(near(AE.ease('cubic-bezier(0.1,0.75,0.15,1)')(0.3), AE.C.land(0.3)), 'cubic-bezier string = kit.land');
const st = AE.settle('linear', 0.8);
let spk = 0; for (let i = 0; i <= 400; i++) spk = Math.max(spk, st(i / 400));
ok(spk > 1.01 && near(st(1), 1), 'settle rings past and lands');

// timing
AE.setFps(30);
ok(near(AE.snap(0.51), 0.5), 'snap to 30 fps frame');
const b = AE.beats(128);
ok(near(b(32) * 30, Math.round(32 * 60 / 128 * 30)), 'beat 32 computed from index, no drift');
ok(AE.react(0) === 0 && AE.react(1) > 0 && AE.react(2) - AE.react(1) > AE.react(1) - AE.react(0) - 1e-9, 'react offsets grow unevenly');
ok(AE.dur(900, 1.35) > AE.dur(100, 0.7), 'duration grows with distance and weight');
const cue = AE.words([{ text: 'So', start: 0.1, end: 0.2 }, { text: 'Claude,', start: 0.3, end: 0.6 }, { text: 'writes', start: 0.7, end: 1 }, { text: 'claude', start: 2, end: 2.4 }]);
ok(cue.at('claude') === 0.3 && cue.at('claude', 2) === 2 && cue.at(2) === 0.7, 'word cues');
ok(cue.end('claude writes') === 1, 'multi-word cue end');

// tracks
const tr = AE.track([[1, 0], ['+1', 100, 'linear'], [3, 100, 'hold'], [4, 0, 'kit.land']]);
ok(tr(0) === 0 && tr(1.5) === 50 && tr(2) === 100, 'linear segment + relative time');
ok(tr(2.5) === 100 && tr(2.99) === 100, 'hold segment');
ok(tr(5) === 0 && near(tr.velocity(1.5), 100, 0.5), 'end value and velocity');
const tv = AE.track([[0, [0, 0]], [1, [10, 20], 'linear']]);
ok(tv(0.5)[0] === 5 && tv(0.5)[1] === 10, 'array values');

// seek safety: a driver receives the right time on silent seeks, forward and backward
const seen = [];
const tl = gsap.timeline({ paused: true });
AE.drive(tl, 1, 3, (t) => seen.push(t));
const target = { x: 0 };
AE.keys(tl, target, { x: [[0.5, -200], [1.5, 0, 'kit.land']] });
tl.set({}, {}, 5);
const probe = (time) => { tl.seek(time, true); return seen[seen.length - 1]; };
ok(near(probe(2), 2), 'silent seek forward calls driver');
ok(near(probe(0.2), 1), 'seek before start holds start');
ok(near(probe(4), 3), 'seek past end holds end');
ok(near(probe(1.5), 1.5), 'seek back into window');
tl.seek(0.2, true); ok(target.x === -200, 'keys hold first key before start: ' + target.x);
tl.seek(1.0, true); ok(near(target.x, -200 + 200 * AE.C.land(0.5), 0.01), 'keys mid value');
tl.seek(4.9, true); ok(target.x === 0, 'keys hold last key');
tl.seek(0.9, true); const a = target.x; tl.seek(4, true); tl.seek(0.9, true); ok(target.x === a, 'same frame after a round trip');

// camera math without a DOM: parallax ratios
const layerScale = (focal, z, camZ) => focal / (focal + z - camZ);
ok(layerScale(1200, 1200, 0) === 0.5 && layerScale(1200, 0, 0) === 1, 'far layer pans at half speed');

// ---------------------------------------------------------------- 3D camera, auto bezier, type effects

// springs by overshoot percent, and { response, damping } exactly as before
const peakOf = (fn, n = 4000) => { let m = 0; for (let i = 0; i <= n; i++) m = Math.max(m, fn(i / n)); return m; };
const so = AE.spring({ overshoot: 10, duration: 0.6 });
ok(Math.abs(peakOf(so.ease) - 1.1) < 0.005, 'overshoot 10 peaks 10% past: ' + peakOf(so.ease).toFixed(4));
ok(so.ease(1) === 1 && so.ease(0) === 0 && near(so.duration, 0.6, 1e-9), 'overshoot spring lands on 1 in the duration asked');
ok(Math.abs(peakOf(AE.spring({ overshoot: 25, response: 0.4 }).ease) - 1.25) < 0.005, 'overshoot 25 peaks near 25%');
ok(Math.abs(peakOf(AE.spring({ overshoot: 0.08 }).ease) - 1.08) < 0.005, 'overshoot below 1 reads as a share (0.08 = 8%)');
ok(peakOf(AE.spring({ overshoot: 0 }).ease) <= 1.0005, 'overshoot 0 is critically damped');
function oldSpring(response, damping) {             // motion-toolkit 1.0's spring, verbatim
  const w = (2 * Math.PI) / response;
  const pos = (t) => {
    if (damping >= 1) return 1 - Math.exp(-w * t) * (1 + w * t);
    const wd = w * Math.sqrt(1 - damping * damping);
    return 1 - Math.exp(-damping * w * t) * (Math.cos(wd * t) + ((damping * w) / wd) * Math.sin(wd * t));
  };
  let T = 4 * response;
  for (let i = 400; i >= 0; i--) { const t = (i / 400) * 4 * response; if (Math.abs(1 - pos(t)) > 0.002) { T = ((i + 1) / 400) * 4 * response; break; } }
  const end = pos(T);
  return { ease: (p) => (p <= 0 ? 0 : p >= 1 ? 1 : pos(p * T) + p * (1 - end)), duration: T };
}
ok([[0.45, 0.8], [0.3, 0.6], [0.6, 1], [0.5, 0.35]].every(([r, z]) => {
  const a = oldSpring(r, z), b = AE.spring({ response: r, damping: z });
  return near(a.duration, b.duration, 1e-9) && [0.05, 0.2, 0.5, 0.8, 0.97].every((p) => near(a.ease(p), b.ease(p), 1e-9));
}), 'spring({ response, damping }) unchanged');
ok(near(AE.ease({ overshoot: 10, duration: 0.6 })(0.3), so.ease(0.3), 1e-12), 'ease() resolves an overshoot spring');
ok(near(AE.ease({ out: 8, in: 88, outVel: 9 })(0.3), AE.curve('ae.punch')(0.3), 1e-12) && AE.curve('ae.punch').points.join() === '0.08,0.72,0.12,1', 'AE handles {out, in, outVel} match ae.punch');
const samePts = (name, pts) => AE.curve(name).points.every((v, i) => near(v, pts[i], 1e-9));
ok(samePts('ae.launch', [0.85, 0, 0.88, 0.4]) && samePts('ae.glide', [0.7, 0, 0.15, 1]) && samePts('ae.snap', [0.92, 0, 0.08, 1]), 'ae.launch, ae.glide and ae.snap keep their numbers');

// auto-bezier (continuous) tracks
const KA = [[0, 0], [1, 300], [2.5, 420], [3, 100], [4, 100], [5, 700]];
const auto = AE.track(KA, { interp: 'auto' }), eased = AE.track(KA);
ok(KA.every(([t, v]) => Math.abs(auto(t) - v) < 1e-9), 'auto track passes exactly through every key');
let jump = 0;
for (let i = 1; i < KA.length - 1; i++) { const t = KA[i][0], h = 1e-6; jump = Math.max(jump, Math.abs((auto(t) - auto(t - h)) / h - (auto(t + h) - auto(t)) / h)); }
ok(jump < 0.05, 'auto track speed is continuous across keys: ' + jump.toExponential(2));
ok(auto.velocity(1) > 50 && Math.abs(eased.velocity(1, 1e-5)) < 1,'auto glides through a middle key, eased stops at it: ' + auto.velocity(1).toFixed(1));
ok(Math.abs((auto(1e-6) - auto(0)) / 1e-6) < 0.01 && Math.abs((auto(5) - auto(5 - 1e-6)) / 1e-6) < 0.01, 'first and last keys ease to rest');
let inside = true;
for (let i = 1; i < KA.length; i++) {
  const [t0, v0] = KA[i - 1], [t1, v1] = KA[i];
  for (let s = 0; s <= 200; s++) { const v = auto(t0 + ((t1 - t0) * s) / 200); if (v < Math.min(v0, v1) - 1e-9 || v > Math.max(v0, v1) + 1e-9) inside = false; }
}
ok(inside, 'auto track never swings past a key (monotone)');
const free = AE.track([[0, 0], [1, 100], [2, 100.5], [3, 300]], { interp: 'auto', monotone: false });
const tight = AE.track([[0, 0], [1, 100], [2, 100.5], [3, 300]], { interp: 'auto' });
ok(peakOf((p) => free(1 + p)) > 101 && peakOf((p) => tight(1 + p)) <= 100.5 + 1e-9, 'monotone: false may swing past a key (plain Catmull-Rom)');
const stopT = AE.track([[0, 0], [1, 100, 'stop'], [2, 300]], { interp: 'auto' });
ok(Math.abs(stopT.velocity(1, 1e-5)) < 1 && stopT(1) === 100, "a 'stop' key comes to rest");
const mixed = AE.track([[0, 0], [1, 100], [2, 200, 'kit.land'], [3, 300]], { interp: 'auto' });
ok(near(mixed(1.5), 100 + 100 * AE.C.land(0.5), 1e-9), 'a key with its own ease keeps that segment eased');
const arrA = AE.track([[0, [0, 10]], [1, [50, 20]], [2, [80, 0]]], { interp: 'auto' });
ok(arrA(1)[0] === 50 && arrA(1)[1] === 20 && arrA(2)[1] === 0, 'auto works on array values');
ok(near(AE.track([[0, 1], [1, 4, 'linear']], { log: true })(0.5), 2, 1e-9), 'log interpolation (zoom feels even)');
const tlA = gsap.timeline({ paused: true }), objA = { x: 0 };
AE.keys(tlA, objA, { x: [[0, 0], [1, 100], [2, 300]] }, { interp: 'auto' });
tlA.seek(1, true); const xAt1 = objA.x; tlA.seek(1.01, true);
ok(near(xAt1, 100, 1e-9) && objA.x - xAt1 > 0.5, 'keys() passes interp through to its tracks');

// beat sheets from scripts/hits.py
AE.setFps(30);
const sheet = AE.beats({ bpm: 120, beats: [0.02, 0.52, 1.02], downbeats: [0.02], onsets: [0.5, 0.75] });
ok(near(sheet(1), 16 / 30) && near(sheet(4), AE.snap(2.02)), 'beat sheet: listed beats, then on at the tempo');
ok(near(sheet.near(0.6), AE.snap(0.52)) && near(sheet.after(0.6), AE.snap(1.02)) && near(sheet.onsetAfter(0.6), AE.snap(0.75)) && near(sheet.downbeat(0), AE.snap(0.02)), 'beat sheet lookups, snapped to frames');
ok(near(AE.beats(120, 0.5)(2), 1.5), 'beats(bpm, offset) unchanged');

// odometer digits and grain positions (pure)
ok([0, 2, 8, 4].every((d, k) => AE.digitRoll(4820, k) === d), 'odometer digits of 4820');
ok(near(AE.digitRoll(19.5, 0), 9.5) && near(AE.digitRoll(19.5, 1), 1.5) && near(AE.digitRoll(199.5, 2), 1.5) && near(AE.digitRoll(150, 2), 1), 'higher digits tick over while the ones below pass 9');
let rollOk = true;
for (let k = 0; k < 3; k++) {
  let prevR = AE.digitRoll(0, k);
  for (let v = 0.01; v <= 1200; v += 0.01) { const r = AE.digitRoll(v, k), dv = Math.abs(r - prevR); if (dv > 0.05 && Math.abs(dv - 10) > 0.05) rollOk = false; prevR = r; }
}
ok(rollOk, 'every digit rolls continuously (10 wraps to the same 0)');
const g1 = AE.grainOffset(1, 12, 11, 256), g2 = AE.grainOffset(1 + 0.5 / 12, 12, 11, 256), g3 = AE.grainOffset(1 + 1 / 12, 12, 11, 256);
ok(g1.join() === g2.join() && g1.join() !== g3.join() && g1.every((v) => v >= 0 && v < 256), 'grain holds for 1/fps, then jumps (seeded)');

// shake: still before the hit, zero after, same frame on a round trip
const tlS = gsap.timeline({ paused: true }), sh = { x: 0, y: 0, rotation: 0 };
AE.shake(tlS, sh, 1, { amp: 20, duration: 0.5 });
tlS.set({}, {}, 3);
tlS.seek(0.5, true); ok(sh.x === 0 && sh.y === 0 && sh.rotation === 0, 'shake is still before the hit');
tlS.seek(1.1, true); const shx = sh.x, shy = sh.y;
ok(Math.abs(shx) + Math.abs(shy) > 0.05, 'shake moves after the hit');
tlS.seek(2.5, true); ok(sh.x === 0 && sh.y === 0, 'shake is 0 after its duration');
tlS.seek(1.1, true); ok(sh.x === shx && sh.y === shy, 'shake repeats the same frame');

// camera3d on stand-in elements: keys pass through, glide, log dist, the world transform
const fake = () => ({ nodeType: 1, style: {}, offsetWidth: 1920, offsetHeight: 1080, getAttribute: () => null, closest: () => null, querySelectorAll: () => [] });
const vp = fake(), world = fake(), tlC = gsap.timeline({ paused: true });
const cam = AE.camera3d(tlC, { viewport: vp, world, perspective: 2000, layers: [], until: 6, keys: [
  { t: 0, target: [960, 540, 0], fw: 3000, rx: 24 },
  { t: 2, target: [1200, 540, 300], fw: 1920, rx: 6 },
  { t: 4, target: [1500, 600, 600], fw: 1200, rx: 0 },
] });
const c0 = cam.state(0), c2 = cam.state(2), c4 = cam.state(4);
ok(near(c0.dist, 3125, 1e-6) && near(c2.dist, 2000, 1e-6) && near(c4.dist, 1250, 1e-6), 'camera3d fw -> dist (P * fw / W)');
ok(c2.tx === 1200 && c2.tz === 300 && c2.rx === 6 && c2.focus === 300, 'camera3d passes through its keys; focus follows the target');
ok((cam.state(2.001).tx - cam.state(1.999).tx) / 0.002 > 10, 'camera3d glides through a middle key');
tlC.seek(2, true);
ok(world.style.transform === 'translateZ(0.000px) rotateZ(0.0000deg) rotateX(6.0000deg) rotateY(0.0000deg) translate3d(-240.000px,0.000px,300.000px)', 'camera3d world transform: ' + world.style.transform);
ok(vp.style.perspective === '2000px' && world.style.transformStyle === 'preserve-3d', 'camera3d sets perspective and preserve-3d');
const before = cam.state(5.1).tx, still = cam.state(4.9).tx;
cam.shake(5, { amp: 30 });
ok(cam.state(5.1).tx !== before && cam.state(4.9).tx === still && cam.state(5.9).tx === before, 'camera3d shake is additive and local to the hit');

// transitions: bars cover at the seam, flip matches angular speed, flash pops and decays
const tlB = gsap.timeline({ paused: true }), barList = [0, 1, 2, 3, 4].map(() => ({ xPercent: 0 }));
const bspan = AE.tx.bars(tlB, { bars: barList, at: 2, dir: 'left' });
tlB.set({}, {}, 5);
tlB.seek(2, true); ok(barList.every((b) => Math.abs(b.xPercent) < 0.01), 'bars cover the frame at the seam');
tlB.seek(bspan.start - 0.01, true); ok(barList.every((b) => b.xPercent === 101), 'bars wait off-frame on the entry side');
tlB.seek(bspan.end + 0.01, true); ok(barList.every((b) => b.xPercent === -101), 'bars leave off the other side');
const tlF = gsap.timeline({ paused: true }), FA = { rotationY: 0, scale: 1 }, FB = { rotationY: 0, scale: 1 };
AE.tx.flip(tlF, { out: FA, in: FB, at: 2 });
tlF.set({}, {}, 4);
const rotAt = (o, t) => { tlF.seek(t, true); return o.rotationY; };
const hF = 1e-4, vOut = (rotAt(FA, 2) - rotAt(FA, 2 - hF)) / hF, vIn = (rotAt(FB, 2 + hF) - rotAt(FB, 2)) / hF;
ok(rotAt(FA, 2) === 90 && rotAt(FB, 2) === -90 && Math.abs(vOut - vIn) / vOut < 0.1, 'flip: edge-on at the seam, same angular speed both sides: ' + vOut.toFixed(0) + ' / ' + vIn.toFixed(0));
const tlL = gsap.timeline({ paused: true }), fl = { opacity: 0 };
AE.tx.flash(tlL, { el: fl, at: 2, peak: 0.8 });
tlL.set({}, {}, 3);
const opAt = (t) => { tlL.seek(t, true); return fl.opacity; };
ok(opAt(1.9) === 0 && opAt(2) === 0.8 && opAt(2 + AE.F(1)) === 0.8 && opAt(2 + AE.F(7) + 0.01) === 0, 'flash pops at the seam, holds 2 frames, decays');

// velocity is zero while a track holds (before its first key, after its last) and one-sided at the ends
const vt = AE.track([[1, 0], [2, 100, 'kit.decel']]);
ok(vt.velocity(0.5) === 0 && vt.velocity(1) === 0 && vt.velocity(2.5) === 0 && vt.velocity(2) === 0, 'velocity is zero outside the keyed window');
ok(vt.velocity(1.0005) > 100, 'velocity just inside the start is the move\'s real speed: ' + vt.velocity(1.0005).toFixed(1));

// shader looks: colours parse, every look has a fragment main and only uses uniforms the prelude declares
const pc = AE.parseColor;
ok(JSON.stringify(pc('#fff')) === '[1,1,1,1]' && near(pc('#E8663D')[0], 232 / 255) && near(pc('#00000080')[3], 128 / 255), 'hex colours parse');
ok(near(pc('rgba(20,20,20,0.22)')[3], 0.22) && near(pc('rgb(255 0 0)')[0], 1), 'rgb()/rgba() colours parse');
const known = new Set(['u_res', 'u_time', 'u_seed', 'u_mix', 'u_px', 'u_tex', 'u_texSize', 'u_hasTex', 'u_fit', 'u_c0', 'u_c1', 'u_c2', 'u_c3',
  'u_amount', 'u_scale', 'u_speed', 'u_angle', 'u_progress', 'u_x', 'u_y', 'u_clear', 'u_cmyk']);
for (const [name, L] of Object.entries(AE.looks)) {
  ok(/void main\(\)/.test(L.frag), name + ' has a main');
  const used = new Set(L.frag.match(/u_[A-Za-z0-9]+/g) || []);
  ok([...used].every((u) => known.has(u)), name + ' uses only declared uniforms: ' + [...used].filter((u) => !known.has(u)));
  ok(Object.keys(L.defaults).every((k) => known.has('u_' + k)), name + ' defaults map to uniforms');
}

console.log(fails ? `\n${fails} failed, ${passes} passed` : `all ${passes} checks passed`);
process.exit(fails ? 1 : 0);
