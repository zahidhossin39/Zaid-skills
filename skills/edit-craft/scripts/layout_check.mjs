// layout_check.mjs: pre-render layout lint for a HyperFrames composition (no render needed).
//
//   node layout_check.mjs PATH/TO/public [--margin 96] [--json]
//
// Serves the folder with the runtime injected, seeks it (window.__player.renderSeek) to each clip's entry and to its LAST state (the widest:
// count-ups landed, every label in), and measures every visible text run with a Range (transforms included).
//   OFF   text past the frame edge (clipped on screen)              -> error
//   SAFE  text inside the outer margin (default 96 px = 5% action-safe) -> warning
//   EMPTY a full-frame scene with no visible text 0.25 s after it starts (empty-canvas entry) -> warning
// Exit code 1 when any OFF is found.
// Needs puppeteer-core and a Chrome; both come with the hyperframes npx install (paths found below).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { createRequire } from "node:module";

const args = process.argv.slice(2);
const dir = path.resolve(args.find((a) => !a.startsWith("--")) || ".");
const margin = Number(args[args.indexOf("--margin") + 1]) || 96;
const asJson = args.includes("--json");

// puppeteer-core + chrome from the hyperframes npx cache / puppeteer cache
const npx = path.join(process.env.LOCALAPPDATA || path.join(os.homedir(), ".npm"), "npm-cache", "_npx");
const pc = fs.existsSync(npx) && fs.readdirSync(npx).map((d) => path.join(npx, d, "node_modules", "puppeteer-core")).find((p) => fs.existsSync(p));
if (!pc) { console.error("puppeteer-core not found: run any `npx hyperframes` command once"); process.exit(2); }
const puppeteer = createRequire(pc + path.sep)(pc);
const findExe = (root, name) => {
  if (!fs.existsSync(root)) return null;
  for (const e of fs.readdirSync(root, { withFileTypes: true })) {
    const p = path.join(root, e.name);
    if (e.isDirectory()) { const r = findExe(p, name); if (r) return r; } else if (e.name === name) return p;
  }
  return null;
};
const cache = path.join(os.homedir(), ".cache", "puppeteer");
const exe = findExe(path.join(cache, "chrome-headless-shell"), "chrome-headless-shell.exe") || findExe(path.join(cache, "chrome"), "chrome.exe")
  || findExe(path.join(cache, "chrome-headless-shell"), "chrome-headless-shell") || findExe(path.join(cache, "chrome"), "chrome");
if (!exe) { console.error("no Chrome in " + cache); process.exit(2); }

// a composition page has no runtime of its own: the CLI injects hyperframe.runtime.iife.js, so this does too
const runtime = fs.readdirSync(npx).map((d) => path.join(npx, d, "node_modules", "hyperframes", "dist", "hyperframe.runtime.iife.js")).find((p) => fs.existsSync(p));
if (!runtime) { console.error("hyperframe.runtime.iife.js not found: run any `npx hyperframes` command once"); process.exit(2); }

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
  ".woff2": "font/woff2", ".mp4": "video/mp4", ".mp3": "audio/mpeg", ".json": "application/json", ".wav": "audio/wav" };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split("?")[0]);
  if (url === "/__hf_runtime.js") { res.writeHead(200, { "Content-Type": "text/javascript" }); return fs.createReadStream(runtime).pipe(res); }
  if (url === "/index.html") {
    const html = fs.readFileSync(path.join(dir, "index.html"), "utf8").replace(/<\/body>/i, '<script src="/__hf_runtime.js"></script></body>');
    res.writeHead(200, { "Content-Type": "text/html" }); return res.end(html);
  }
  const p = path.join(dir, url);
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": TYPES[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
}).listen(0);
const port = server.address().port;

const browser = await puppeteer.launch({ executablePath: exe, headless: true, args: ["--autoplay-policy=no-user-gesture-required", "--mute-audio"] });
const out = [];
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080 });
  await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "load" });
  await page.waitForFunction(() => window.__renderReady === true && window.__player && window.__player.getDuration() > 0, { timeout: 60000 });
  await page.evaluate(() => window.__player.enableRenderMode && window.__player.enableRenderMode());
  const hosts = await page.evaluate(() => [...document.querySelectorAll("[data-start][data-duration]")]
    .filter((e) => !/^(VIDEO|AUDIO|IMG)$/.test(e.tagName))
    .map((e) => ({ id: e.id, s: +e.dataset.start, d: +e.dataset.duration, full: !!e.querySelector(":scope > .gridbg, :scope > .cut") })));
  const probe = async (host, t) => {
    await page.evaluate(async (t) => { const p = window.__player; (p.renderSeek || p.seek).call(p, t); if (window.__hfWaitForSeekCompletion) await window.__hfWaitForSeekCompletion(); }, t);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    return page.evaluate((id) => {
      const root = document.getElementById(id); if (!root) return [];
      const vis = (el) => {
        let o = 1;
        for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
          const cs = getComputedStyle(e);
          if (cs.display === "none" || cs.visibility === "hidden") return 0;
          o *= +cs.opacity;
        }
        return o;
      };
      const runs = [];
      const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      for (let n = w.nextNode(); n; n = w.nextNode()) {
        const txt = n.textContent.trim(); if (!txt) continue;
        const el = n.parentElement; const o = vis(el); if (o < 0.15) continue;
        const r = document.createRange(); r.selectNodeContents(n); const b = r.getBoundingClientRect();
        if (b.width < 1 || b.height < 1) continue;
        runs.push({ txt: txt.slice(0, 40), l: b.left, t: b.top, r: b.right, b: b.bottom, o });
      }
      return runs;
    }, host.id);
  };
  for (const h of hosts) {
    // EMPTY probe 0.25 s in; layout probes once the entrance has settled (+1.0 s) and just before the exit starts (-0.7 s):
    // panels slide in and out over ~0.6 s, so the edges of a clip are mid-motion, not a layout
    if (h.full && h.d > 0.6) {
      const runs = await probe(h, h.s + 0.25);
      if (runs.length === 0) out.push({ kind: "EMPTY", id: h.id, t: h.s + 0.25, txt: "full-frame scene shows no text 0.25 s in" });
    }
    const times = h.d > 1.7 ? [h.s + 1.0, h.s + h.d - 0.7] : [h.s + h.d / 2];
    for (const t of times) {
      for (const r of await probe(h, t)) {
        const off = r.l < -1 || r.r > 1921 || r.t < -1 || r.b > 1081;
        const safe = r.l < margin || r.r > 1920 - margin || r.t < margin * 0.5625 || r.b > 1080 - margin * 0.5625;
        if (off || safe) out.push({ kind: off ? "OFF" : "SAFE", id: h.id, t, txt: r.txt, box: [r.l, r.t, r.r, r.b].map(Math.round) });
      }
    }
  }
} finally {
  await browser.close(); server.close();
}
// one line per (kind, host, text): the worst time wins
const seen = new Map();
for (const f of out) { const k = f.kind + f.id + f.txt; if (!seen.has(k)) seen.set(k, f); }
const list = [...seen.values()];
if (asJson) console.log(JSON.stringify(list));
else {
  for (const f of list) console.log(`${f.kind.padEnd(5)} ${f.id.padEnd(10)} t=${f.t.toFixed(2).padStart(6)}  ${f.box ? "[" + f.box.join(",") + "] " : ""}${f.txt}`);
  const n = (k) => list.filter((f) => f.kind === k).length;
  console.log(`${n("OFF")} off-frame, ${n("SAFE")} in the safe margin, ${n("EMPTY")} empty entries`);
}
process.exit(list.some((f) => f.kind === "OFF") ? 1 : 0);
