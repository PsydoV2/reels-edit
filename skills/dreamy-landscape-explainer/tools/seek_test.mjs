// Opens the built reel and compares every frame reached by playing forward with the same frame reached by jumping about.
// Usage: node seek_test.mjs <node_modules folder> <folder with index.html>
import { createRequire } from "module"; import path from "path"; import http from "http"; import fs from "fs";
const [, , mods, dir] = process.argv, req = createRequire(path.join(mods, "x.js")), pp = req("puppeteer-core");
const T = { ".html": "text/html", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".ttf": "font/ttf" };
const srv = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split("?")[0])); if (!f.startsWith(path.resolve(dir)) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": T[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
await new Promise(k => srv.listen(0, "127.0.0.1", k));
const chrome = [process.env.CHROME, process.platform === "win32" ? createRequire(import.meta.url)("../../reels-shared/tools/find_chrome.cjs")() : "", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium", new URL("../../reels-shared/tools/chrome", import.meta.url).pathname].find(c => c && fs.existsSync(c));
if (!chrome) { console.log("no Chrome found: set CHROME to its path"); process.exit(1); }
const b = await pp.launch({ executablePath: chrome, headless: true, args: process.getuid?.() === 0 ? ["--no-sandbox"] : [] }), p = await b.newPage(), errs = [];
p.on("pageerror", e => errs.push(String(e)));
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`, { waitUntil: "load" });
const bad = await p.evaluate(() => {
  const tl = window.__timelines.main, D = tl.duration(), E = [...document.querySelectorAll("#root [style], #root .hl span, #root [id]")];
  // what the eye gets: transform, opacity, filter, clip; a see-through part is just "hidden"
  const snap = () => E.map(e => { const c = getComputedStyle(e); if (c.opacity === "0" || c.visibility === "hidden" || c.display === "none") return "hidden"; return [c.transform === "none" ? "matrix(1, 0, 0, 1, 0, 0)" : c.transform, c.opacity, c.filter === "blur(0px)" ? "none" : c.filter.replace(/url.*/, "url"), c.clipPath].join("|"); });
  const R = x => x.replace(/-?\d+(\.\d+)?/g, n => (+n).toFixed(2)), F = [], out = {}; const n = Math.floor(D * 6);
  for (let i = 0; i < n; i++) { tl.seek(i / 6, false); F.push(snap()); }
  const ord = [...Array(n).keys()].sort((a, b) => ((a * 7919) % 1009) - ((b * 7919) % 1009));
  for (const i of ord) { tl.seek(i / 6, false); const s = snap(); s.forEach((v, k) => { if (R(v) !== R(F[i][k])) { const hidden = e => { for (; e && e.id !== "root"; e = e.parentElement) if (getComputedStyle(e).opacity === "0" || getComputedStyle(e).visibility === "hidden" || (e.dataset && e.dataset.start && (i / 6 < +e.dataset.start || i / 6 >= +e.dataset.start + +e.dataset.duration))) return true; return false; }; const e = E[k]; if (!hidden(e)) { const id = e.id || e.parentElement.id + ">" + e.tagName; (out[id] = out[id] || []).push([+(i / 6).toFixed(2), F[i][k], v]); } } }); }
  return out;
});
await b.close(); srv.close();
const K = Object.keys(bad); errs.forEach(e => console.log("page error:", e)); K.slice(0, 12).forEach(k => console.log(k, bad[k].length, "times, first:", JSON.stringify(bad[k][0])));
console.log(K.length ? `${K.length} parts depend on how the frame was reached` : "every frame is the same however it is reached"); process.exit(K.length || errs.length ? 1 : 0);
