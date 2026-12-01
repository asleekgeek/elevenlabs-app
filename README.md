# elevenlabs-app

A minimal Node.js starter for the [ElevenLabs](https://elevenlabs.io) API, built on the official [`@elevenlabs/elevenlabs-js`](https://www.npmjs.com/package/@elevenlabs/elevenlabs-js) SDK.

## Repository

The source is on GitHub at [asleekgeek/elevenlabs-app](https://github.com/asleekgeek/elevenlabs-app). The repository is private, so you need access to clone it.

```bash
git clone git@github.com:asleekgeek/elevenlabs-app.git
cd elevenlabs-app
```

The narrated tour video (`ai-control-plane-tour.mp4`, about 57 MB) is too large to keep in the repository. Download it from the [v0.1.0 release](https://github.com/asleekgeek/elevenlabs-app/releases/tag/v0.1.0), or rebuild it with `node scripts/record-video.js`.

## Requirements

- Node.js 20.6 or later (for the `--env-file` flag)
- An ElevenLabs API key

## Setup

1. Install dependencies:

   ```bash
   npm install
   ```

2. Put your API key in `.env` in the project root:

   ```
   ELEVENLABS_API_KEY=your-key-here
   ```

   To create a key and write this file for you, run the ElevenLabs CLI:

   ```bash
   npx -y @elevenlabs/cli@latest onboard init
   ```

   `.env` is git-ignored. Never commit it.

3. Check that the key works:

   ```bash
   npx -y @elevenlabs/cli@latest onboard check --env-path .env
   ```

## Run

```bash
npm start
```

This runs a smoke test that lists the models your key can use. It makes no speech, so it uses no credits.

## Project layout

| File | Purpose |
| --- | --- |
| `client.js` | Creates and exports the shared `ElevenLabsClient`. Stops with an error if `ELEVENLABS_API_KEY` is missing. |
| `index.js` | Entry point. Lists the available models. |
| `.env` | Holds `ELEVENLABS_API_KEY`. Local only and git-ignored. |

## How the API key is loaded

`npm start` runs `node --env-file=.env index.js`. Node reads `.env` into `process.env` before any module loads. The SDK then reads `ELEVENLABS_API_KEY` from the environment on its own, so the key never appears in source code.

If you run a script directly with `node`, pass the same flag:

```bash
node --env-file=.env your-script.js
```

## Using the client

Import the shared client instead of creating a new one:

```js
import { elevenlabs } from "./client.js";

const audio = await elevenlabs.textToSpeech.convert("JBFqnCBsd6RMkjVDRZzb", {
  text: "Hello from ElevenLabs.",
  modelId: "eleven_multilingual_v2",
});
```

Text-to-speech calls use credits.

## Security

Keep the API key on the server. If you add a browser frontend, send its requests through a server route that uses `client.js`. Never import `client.js` into code that runs in the browser.
