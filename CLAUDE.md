# CLAUDE.md

Guidance for Claude Code working in this repository.

## Project

A minimal Node.js (ES modules) starter for the ElevenLabs API, using `@elevenlabs/elevenlabs-js` v2. The project has no build step, no framework and no tests yet.

- `client.js`: exports the single shared `elevenlabs` client. All new code imports it from here; don't create another `ElevenLabsClient`.
- `index.js`: entry point and smoke test. It lists models and uses no credits.

## Commands

- `npm start` runs `node --env-file=.env index.js`.
- `npx -y @elevenlabs/cli@latest onboard check --env-path .env` verifies the API key without exposing it.
- To run any other script, use `node --env-file=.env <file>`. Without the flag, `ELEVENLABS_API_KEY` is unset and `client.js` stops with an error.

## API key rules (strict)

- The key is in `.env` as `ELEVENLABS_API_KEY`. **Never open, print, `cat` or log `.env` or the key.** To verify it, run `onboard check`.
- Never write the key into source code, and never ask for it or accept it in chat.
- The SDK reads the key from `process.env` on its own. Pass no `apiKey` argument.
- Keys load through Node's `--env-file` flag, which runs before any import. Don't load `.env` inside a module, because ES module imports run before that code does.
- Server-side only: never import `client.js` into code that runs in the browser.

## Credits

Calls such as `textToSpeech`, `speechToSpeech`, music and sound generation, and dubbing spend the user's ElevenLabs credits. Ask before running anything that makes audio. Read-only calls such as `models.list` and `voices.search` are free.

## SDK conventions

- In v2 of the JS SDK, request and response fields are camelCase (`modelId`, `voiceId`, `outputFormat`), not snake_case.
- Choose models by `modelId`, not by display name. Speech-to-speech models (`*_sts_v2`) share display names with text-to-speech models.
- Defaults: `eleven_flash_v2_5` for low latency and agents, `eleven_multilingual_v2` (or `eleven_v3` / `eleven_v4`) for quality.
- Before writing new ElevenLabs features, check the official skills at https://github.com/elevenlabs/skills. Download them to a temp folder, never into this project.

## Housekeeping

- `.env` and `node_modules/` are git-ignored. Don't delete untracked files, and don't run `git clean`.
- Put downloaded archives and other reference material in a temp folder, not in the repo.
