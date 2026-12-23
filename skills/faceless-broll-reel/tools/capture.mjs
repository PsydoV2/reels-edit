// node capture.mjs out.png https://address [dark|light]  -> the site's phone layout, 412 px wide at 3x, top 1400 px
import { browser } from "./chrome.mjs";
const [out, url, scheme = "dark"] = process.argv.slice(2);
const UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1";
const b = await browser(), p = await b.newPage();
await p.setUserAgent(UA);
await p.setViewport({ width: 412, height: 915, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
await p.emulateMediaFeatures([{ name: "prefers-color-scheme", value: scheme }]);
await p.goto(url, { waitUntil: "networkidle2", timeout: 60000 });
await new Promise(r => setTimeout(r, 1500));
const h = await p.evaluate(() => document.documentElement.scrollHeight);
await p.screenshot({ path: out, clip: { x: 0, y: 0, width: 412, height: Math.min(h, 1400) }, captureBeyondViewport: true });
console.log(out, "page height", h);
await b.close();
