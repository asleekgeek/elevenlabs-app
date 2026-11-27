// Generates the same short narration sample in two models so the voice can be compared by ear.
// Run: node --env-file=.env scripts/voice-sample.js
import { mkdir, writeFile } from "node:fs/promises";
import { elevenlabs } from "../client.js";

const VOICE_ID = "bmuQWy5wvQR0l50oOki3"; // "Bojan" (instant voice clone)
const TEXT =
  "Do not expose APIs directly to models and call that an AI platform. " +
  "MCP is a protocol, not the architecture. The model proposes; policy decides. " +
  "Let's open the gateway tab and see what that means in practice.";

await mkdir("samples", { recursive: true });
for (const modelId of ["eleven_v4", "eleven_multilingual_v2"]) {
  const res = await elevenlabs.textToSpeech.convertWithTimestamps(VOICE_ID, {
    text: TEXT,
    modelId,
    outputFormat: "mp3_44100_128",
    voiceSettings: { stability: 0.6, similarityBoost: 0.75 },
  });
  const file = `samples/sample-${modelId}.mp3`;
  await writeFile(file, Buffer.from(res.audioBase64, "base64"));
  const a = res.alignment;
  console.log(
    `${modelId}: ${file}, ${a.characters.length} aligned chars, ends at ${a.characterEndTimesSeconds.at(-1).toFixed(2)}s`,
  );
}
