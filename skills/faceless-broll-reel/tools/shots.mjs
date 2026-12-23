// node shots.mjs jobs.json   jobs: [{html, out, w, h, scale, solid}]  -> PNGs (transparent unless solid), one browser for all
import { browser } from "./chrome.mjs";
import fs from "fs"; import path from "path"; import { pathToFileURL } from "url";
const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const b = await browser();
const p = await b.newPage();
for (const j of jobs) {
  await p.setViewport({ width: j.w || 1080, height: j.h || 1920, deviceScaleFactor: j.scale || 1 });
  await p.goto(pathToFileURL(path.resolve(j.html)).href, { waitUntil: "networkidle0" });
  await p.evaluate(() => document.fonts.ready);
  await new Promise(r => setTimeout(r, 150));
  await p.screenshot({ path: j.out, omitBackground: !j.solid });
}
await b.close();
console.log(`pictures: ${jobs.length}`);
