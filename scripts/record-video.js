// Records the guided tour as a 1080p MP4: one screenshot per cue/caption change, held for exactly
// as long as the narration stays on it, muxed with the chapter audio and chapter markers.
//
// Run: node scripts/record-video.js [--theme light|dark] [--out video/ai-control-plane-tour.mp4]
import { execFileSync } from "node:child_process";
import { mkdir, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright-core";

const args = process.argv.slice(2);
const opt = (name, def) => (args.includes(name) ? args[args.indexOf(name) + 1] : def);
const theme = opt("--theme", "light");
const out = opt("--out", "video/ai-control-plane-tour.mp4");
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const site = path.resolve("site/index.html");
const work = path.resolve("build/video");

await rm(work, { recursive: true, force: true });
await mkdir(`${work}/frames`, { recursive: true });
await mkdir(path.dirname(out), { recursive: true });

const browser = await chromium.launch({ executablePath: CHROME, headless: true });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(site).href);
await page.evaluate((t) => {
  Object.keys(localStorage).filter((k) => k.startsWith("acp:")).forEach((k) => localStorage.removeItem(k));
  document.documentElement.setAttribute("data-theme", t);
}, theme);
await page.reload();
await page.evaluate((t) => document.documentElement.setAttribute("data-theme", t), theme);
await page.evaluate(() => document.fonts.ready);
await page.addStyleTag({ content: "html{scroll-behavior:auto!important}*{transition:none!important;animation:none!important}" });

const chapters = await page.evaluate(() => window.__tour.chapters);
if (!chapters.length) throw new Error("No tour chapters in site/index.html. Run build-narration.js first.");

const frames = [];
const meta = [";FFMETADATA1"];
let offset = 0;
for (const [c, ch] of chapters.entries()) {
  const times = [...new Set([0, ...ch.cues.map((x) => x.at), ...ch.caps.map((x) => x.at)])]
    .filter((t) => t < ch.duration)
    .sort((a, b) => a - b);
  for (const [k, t] of times.entries()) {
    await page.evaluate(([cc, tt]) => window.__tour.renderAt(cc, tt), [c, t + 0.001]);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    const file = `${work}/frames/${String(c + 1).padStart(2, "0")}-${String(k).padStart(4, "0")}.png`;
    await page.screenshot({ path: file });
    const end = k < times.length - 1 ? times[k + 1] : ch.duration;
    frames.push({ file, duration: end - t });
  }
  meta.push("[CHAPTER]", "TIMEBASE=1/1000", `START=${Math.round(offset * 1000)}`,
    `END=${Math.round((offset + ch.duration) * 1000)}`, `title=${c + 1}. ${ch.title.replace(/[=;#\\\n]/g, " ")}`);
  offset += ch.duration;
  console.log(`  chapter ${c + 1}/${chapters.length}: ${times.length} frames`);
}
await browser.close();

const q = (f) => `'${f.replace(/'/g, "'\\''")}'`;
const list = frames.map((f) => `file ${q(f.file)}\nduration ${f.duration.toFixed(3)}`).join("\n") + `\nfile ${q(frames.at(-1).file)}\n`;
await writeFile(`${work}/frames.txt`, list);
await writeFile(`${work}/audio.txt`, chapters.map((ch) => `file ${q(path.resolve("site", ch.audio))}`).join("\n") + "\n");
await writeFile(`${work}/chapters.txt`, meta.join("\n") + "\n");

execFileSync("ffmpeg", [
  "-y", "-loglevel", "error",
  "-f", "concat", "-safe", "0", "-i", `${work}/frames.txt`,
  "-f", "concat", "-safe", "0", "-i", `${work}/audio.txt`,
  "-i", `${work}/chapters.txt`,
  "-map", "0:v", "-map", "1:a", "-map_metadata", "2", "-map_chapters", "2",
  "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-tune", "stillimage",
  "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out,
], { stdio: "inherit" });
console.log(`Wrote ${out}: ${frames.length} frames, ${Math.floor(offset / 60)}m ${Math.round(offset % 60)}s.`);
