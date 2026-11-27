import { elevenlabs } from "./client.js";

// Smoke test: list the models your key can use. This makes no speech and uses no credits.
const models = await elevenlabs.models.list();
console.log(`Connected to ElevenLabs. ${models.length} models available:`);
for (const model of models) {
  console.log(`- ${model.modelId}: ${model.name}`);
}
