#!/usr/bin/env node
/**
 * Deterministic Headless Chrome WebGL -> FFmpeg 1080p 30fps Renderer (with built-in local HTTP server to prevent file:// CORS taint).
 *
 * Usage:
 *   # Fast 8-cut visual audit sheet (~3s):
 *   node scripts/render_video.mjs --html ./scene.html --audit 4.2,10.3,13.1,17.1,22.3,26.1,29.5,32.9 --out ./out/audit.jpg
 *
 *   # Full 1080p 30fps H.264/AAC render:
 *   node scripts/render_video.mjs --html ./scene.html --audio ./out/vox_mix.wav --duration 34 --fps 30 --out ./out/final.mp4
 */
import http from "http";
import fs from "fs";
import path from "path";
import { spawn } from "child_process";
import puppeteer from "puppeteer-core";

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith("--")) {
      const k = argv[i].slice(2);
      out[k] = (argv[i + 1] && !argv[i + 1].startsWith("--")) ? argv[++i] : true;
    }
  }
  return out;
}

const MIME = { ".html":"text/html", ".js":"application/javascript", ".jpg":"image/jpeg", ".jpeg":"image/jpeg", ".png":"image/png", ".json":"application/json", ".svg":"image/svg+xml", ".css":"text/css" };

function startStaticServer(rootDir) {
  return new Promise(resolve => {
    const srv = http.createServer((req, res) => {
      const clean = decodeURIComponent((req.url || "/").split("?")[0]);
      const fp = path.join(rootDir, clean);
      if (fs.existsSync(fp) && fs.statSync(fp).isFile()) {
        res.writeHead(200, { "Content-Type": MIME[path.extname(fp).toLowerCase()] || "application/octet-stream" });
        fs.createReadStream(fp).pipe(res);
      } else {
        res.writeHead(404); res.end("Not found");
      }
    });
    srv.listen(0, "127.0.0.1", () => resolve({ srv, port: srv.address().port }));
  });
}

function findChrome() {
  const candidates = [
    process.env.CHROME_PATH,
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser"
  ].filter(Boolean);
  for (const c of candidates) if (fs.existsSync(c)) return c;
  throw new Error("Chrome executable not found. Set CHROME_PATH env var.");
}

const args = parseArgs(process.argv);
const htmlPath = path.resolve(args.html || "./scene.html");
const rootDir = path.dirname(htmlPath);
const htmlName = path.basename(htmlPath);
const { srv, port } = await startStaticServer(rootDir);

const browser = await puppeteer.launch({
  executablePath: findChrome(),
  headless: "new",
  args: ["--no-sandbox","--disable-setuid-sandbox","--use-gl=angle","--use-angle=metal","--enable-webgl","--ignore-gpu-blocklist","--window-size=1920,1080"]
});

const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
page.on("pageerror", e => console.error("PAGEERROR:", e));
await page.goto(`http://127.0.0.1:${port}/${htmlName}`, { waitUntil: "load" });
await page.evaluate(() => window.__ASSETS_READY || Promise.resolve());

if (args.audit) {
  const times = String(args.audit).split(",").map(Number);
  const tmpDir = fs.mkdtempSync("/tmp/vox-audit-");
  const files = [];
  for (let i = 0; i < times.length; i++) {
    await page.evaluate(t => window.renderAtTime(t), times[i]);
    const p = path.join(tmpDir, `c${i}.jpg`);
    await page.screenshot({ path: p, type: "jpeg", quality: 90 });
    files.push(p);
  }
  const cols = Math.min(4, files.length);
  const rows = Math.ceil(files.length / cols);
  const ffArgs = ["-y", "-v", "error", "-framerate", "1", "-i", path.join(tmpDir, "c%d.jpg"), "-vf", `scale=480:270,tile=${cols}x${rows}`, "-frames:v", "1", path.resolve(args.out || "./audit.jpg")];
  await new Promise((res, rej) => spawn("ffmpeg", ffArgs, { stdio: "inherit" }).on("close", c => c === 0 ? res() : rej(c)));
  console.log("AUDIT SHEET ->", path.resolve(args.out || "./audit.jpg"));
} else {
  const fps = Number(args.fps || 30);
  const duration = Number(args.duration || 34);
  const total = Math.round(fps * duration);
  const outMp4 = path.resolve(args.out || "./out/final.mp4");
  fs.mkdirSync(path.dirname(outMp4), { recursive: true });
  const ffArgs = [
    "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", String(fps), "-i", "pipe:0",
    ...(args.audio ? ["-i", path.resolve(args.audio)] : []),
    "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
    ...(args.audio ? ["-c:a", "aac", "-b:a", "192k", "-shortest"] : []),
    "-movflags", "+faststart", outMp4
  ];
  const ff = spawn("ffmpeg", ffArgs, { stdio: ["pipe", "inherit", "pipe"] });
  let err = ""; ff.stderr.on("data", d => { err += d.toString(); });
  const t0 = Date.now();
  for (let i = 0; i < total; i++) {
    await page.evaluate(t => window.renderAtTime(t), i / fps);
    const buf = await page.screenshot({ type: "jpeg", quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
    if (i % 150 === 0 || i === total - 1) console.log(`Frame ${i + 1}/${total} (${((Date.now()-t0)/1000).toFixed(1)}s)`);
  }
  ff.stdin.end();
  const code = await new Promise(r => ff.on("close", r));
  if (code !== 0) { console.error(err.slice(-1500)); process.exit(code); }
  console.log("DONE ->", outMp4, `in ${((Date.now()-t0)/1000).toFixed(1)}s`);
}

await browser.close();
srv.close();
