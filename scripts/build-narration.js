// Builds the guided-tour narration: one ElevenLabs TTS call per chapter, with character timestamps.
// Cue and caption times come from the alignment, then get injected into site/index.html.
//
// Run: node --env-file=.env scripts/build-narration.js [--dry-run] [--only <chapterId>]
// A chapter is regenerated only when its text, voice, model or settings change (see manifest).
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { existsSync } from "node:fs";
import { readFile, writeFile, mkdir } from "node:fs/promises";

const SCRIPT = "narration/tour.json";
const MANIFEST = "narration/build-manifest.json";
const HTML = "site/index.html";
const AUDIO_DIR = "site/audio";

const args = process.argv.slice(2);
const dryRun = args.includes("--dry-run");
const only = args.includes("--only") ? args[args.indexOf("--only") + 1] : null;

// Import the client only when generating, so --dry-run works without a key.
const client = dryRun ? null : (await import("../client.js")).elevenlabs;
const elevenlabs = () => client;

const tour = JSON.parse(await readFile(SCRIPT, "utf8"));
const manifest = existsSync(MANIFEST) ? JSON.parse(await readFile(MANIFEST, "utf8")) : {};
const { voiceId, modelId, voiceSettings, outputFormat = "mp3_44100_128" } = tour;

// Join a chapter's segments and remember where each one starts in the joined text.
function chapterText(ch) {
  let text = "";
  const starts = [];
  ch.segments.forEach((s, i) => {
    if (i) text += " ";
    starts.push(text.length);
    text += s.say.trim();
  });
  return { text, starts };
}

// Split a segment into caption sentences, keeping their offsets in the chapter text.
function sentences(say, base) {
  const out = [];
  const re = /[^.!?]+(?:[.!?]+["')\]]*|$)/g;
  let m;
  while ((m = re.exec(say))) {
    const raw = m[0];
    const lead = raw.length - raw.trimStart().length;
    const text = raw.trim();
    if (text) out.push({ text, from: base + m.index + lead, to: base + m.index + lead + text.length - 1 });
    if (re.lastIndex === m.index) re.lastIndex++;
  }
  return out;
}

const probeDuration = (file) =>
  Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file]).toString().trim());

const texts = tour.chapters.map(chapterText);
const totalChars = texts.reduce((n, t) => n + t.text.length, 0);
console.log(`${tour.chapters.length} chapters, ${totalChars} characters in total`);

await mkdir(AUDIO_DIR, { recursive: true });
const built = [];
let spent = 0;

for (const [i, ch] of tour.chapters.entries()) {
  const { text, starts } = texts[i];
  const hash = createHash("sha256").update(JSON.stringify({ text, voiceId, modelId, voiceSettings, outputFormat })).digest("hex").slice(0, 16);
  const file = `${AUDIO_DIR}/${String(i + 1).padStart(2, "0")}-${ch.id}.mp3`;
  const cached = manifest[ch.id];
  const reuse = cached && cached.hash === hash && cached.file === file && existsSync(file) && (!only || only !== ch.id);

  let alignment;
  if (reuse) {
    alignment = cached.alignment;
  } else if (dryRun || (only && only !== ch.id)) {
    console.log(`  [${ch.id}] needs generation (${text.length} chars)${dryRun ? " - dry run, skipped" : " - not selected"}`);
    continue;
  } else {
    console.log(`  [${ch.id}] generating ${text.length} chars...`);
    const res = await elevenlabs().textToSpeech.convertWithTimestamps(voiceId, {
      text,
      modelId,
      outputFormat,
      voiceSettings,
      previousText: i ? texts[i - 1].text.slice(-600) : undefined,
      nextText: i < texts.length - 1 ? texts[i + 1].text.slice(0, 600) : undefined,
    });
    await writeFile(file, Buffer.from(res.audioBase64, "base64"));
    alignment = res.alignment;
    if (alignment.characters.length !== text.length) {
      throw new Error(`[${ch.id}] alignment has ${alignment.characters.length} chars, text has ${text.length}`);
    }
    spent += text.length;
    manifest[ch.id] = { hash, file, alignment };
    await writeFile(MANIFEST, JSON.stringify(manifest));
  }

  const startAt = (idx) => {
    let k = idx;
    while (k < text.length && /\s/.test(text[k])) k++;
    return alignment.characterStartTimesSeconds[Math.min(k, text.length - 1)];
  };
  const endAt = (idx) => alignment.characterEndTimesSeconds[Math.min(idx, text.length - 1)];
  const r = (x) => Math.round(x * 1000) / 1000;

  const cues = ch.segments.map((s, k) => ({ at: k === 0 ? 0 : r(startAt(starts[k])), do: s.do || null })).filter((c) => c.do);
  const caps = ch.segments.flatMap((s, k) =>
    sentences(s.say.trim(), starts[k]).map((c) => ({ at: r(startAt(c.from)), end: r(endAt(c.to)), text: c.text })),
  );
  caps[0].at = 0;
  built.push({ id: ch.id, title: ch.title, audio: file.replace(/^site\//, ""), duration: r(probeDuration(file)), cues, caps });
}

if (dryRun || built.length !== tour.chapters.length) {
  console.log(dryRun ? "Dry run: nothing written." : "Not every chapter is built yet: site/index.html left unchanged.");
  process.exit(0);
}

const html = await readFile(HTML, "utf8");
const data = JSON.stringify({ chapters: built }).replace(/</g, "\\u003c");
const next = html.replace(/(<script id="tour-data" type="application\/json">)[\s\S]*?(<\/script>)/, `$1${data}$2`);
if (next === html && !html.includes(data)) throw new Error("tour-data block not found in site/index.html");
await writeFile(HTML, next);

const total = built.reduce((n, c) => n + c.duration, 0);
console.log(`Spent ~${spent} characters this run. Tour length ${Math.floor(total / 60)}m ${Math.round(total % 60)}s. Injected into ${HTML}.`);
