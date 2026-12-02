---
name: ai-control-plane-materials
description: Where the AI Control Plane reference, tour, transcript and design doc live (AI-Gateway Research project)
metadata:
  type: reference
  modified: 2026-12-01T11:01:06.873Z
---

- Interactive reference + narrated tour: https://claude.ai/artifact/7ypfCYC1JgWXMTYivoXkq6 (user owns it). Full narration captions are embedded in its `<script id="tour-data">` JSON; source script is `narration/tour.json` in the elevenlabs-app repo. The tour video `ai-control-plane-tour.mp4` is a recording of that tour (11 chapters, 22m17s), so the captions are an exact transcript — no speech-to-text needed (Hugging Face model downloads are blocked from the cloud container anyway).
- Study guide artifact: https://claude.ai/artifact/S7kzPzKotehuSxWNrvArKc (also `guide/study-guide.md` in the repo).
- Design doc (2026-12-01, uncommitted, local only): `docs/ai-control-plane/design.md` + `tour-transcript.md` + `diagrams/*.mmd|svg` in the user's local repo `/Users/bojan.skrchevski/src/elevenlabs-app`. Copy also in project files `/mnt/project-files/ai-control-plane/`. Section 12 sketches a thin in-process gateway around `client.js` for the ElevenLabs calls ([[elevenlabs-gateway-prototype]] if built later).
