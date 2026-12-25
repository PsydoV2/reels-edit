// Shared headless Chrome, driven by the puppeteer-core that comes with HyperFrames (npx keeps a copy of it).
// CHROME=/path/to/chrome and PUPPETEER_DIR=/path/to/node_modules override what is found here.
import { createRequire } from "module";
import { homedir } from "os";
import fs from "fs"; import path from "path";
const ls = d => fs.existsSync(d) ? fs.readdirSync(d).map(f => path.join(d, f)) : [];
const mods = [process.env.PUPPETEER_DIR, ...ls(`${homedir()}/.npm/_npx`).map(d => `${d}/node_modules`)].find(d => d && fs.existsSync(`${d}/puppeteer-core`));
if (!mods) { console.error("puppeteer-core not found. Run once: npx --yes hyperframes@0.10.41 --version"); process.exit(1); }
const puppeteer = createRequire(`${mods}/x.js`)("puppeteer-core");
const shells = ls(`${homedir()}/.cache/hyperframes/chrome/chrome-headless-shell`).sort().reverse().flatMap(ls).map(d => `${d}/chrome-headless-shell`);
const win = process.platform === "win32" ? createRequire(import.meta.url)("../../reels-shared/tools/find_chrome.cjs")() : "";
export const CHROME = [process.env.CHROME, win, ...shells, "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium"].find(c => c && fs.existsSync(c));
if (!CHROME) { console.error("no Chrome found: set CHROME to its path"); process.exit(1); }
process.env.CHROME = CHROME;                          // on Linux the shared launcher starts it, with the flags it needs there
const LAUNCH = process.platform !== "linux" ? CHROME : path.join(path.dirname(fs.realpathSync(new URL(import.meta.url))), "../../reels-shared/tools/chrome");
export async function browser() { return (puppeteer.default || puppeteer).launch({ executablePath: LAUNCH, headless: true, args: ["--hide-scrollbars", "--font-render-hinting=none"] }); }
