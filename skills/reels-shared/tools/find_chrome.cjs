// The Chrome on a Windows computer: $CHROME, the one HyperFrames downloaded, Chrome or Edge. "" when there is none.
const fs = require("fs"), os = require("os"), path = require("path");
module.exports = function () {
  const ls = (d) => (fs.existsSync(d) ? fs.readdirSync(d).map((f) => path.join(d, f)) : []);
  const shells = ls(path.join(os.homedir(), ".cache/hyperframes/chrome/chrome-headless-shell")).sort().reverse().flatMap(ls).map((d) => path.join(d, "chrome-headless-shell.exe"));
  const e = process.env, apps = [e.PROGRAMFILES, e["PROGRAMFILES(X86)"], e.LOCALAPPDATA].filter(Boolean);
  return [e.CHROME, ...shells, ...apps.map((d) => path.join(d, "Google/Chrome/Application/chrome.exe")), ...apps.map((d) => path.join(d, "Microsoft/Edge/Application/msedge.exe"))].find((c) => c && fs.existsSync(c)) || "";
};
