import { ElevenLabsClient } from "@elevenlabs/elevenlabs-js";

// The SDK reads ELEVENLABS_API_KEY from process.env.
// It gets there from .env via `node --env-file=.env` (see the npm scripts),
// so the key never appears in source code.
if (!process.env.ELEVENLABS_API_KEY) {
  throw new Error(
    "ELEVENLABS_API_KEY is not set. Start the app with `npm start`, which loads .env.",
  );
}

export const elevenlabs = new ElevenLabsClient();
