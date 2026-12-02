# Paste-ready block for the new project

Copy everything between the lines into the new project's instructions or memory. Then add the repo asleekgeek/elevenlabs-app to the project and point Claude at `tmp/ai-gateway-research-handoff/HANDOFF.md`.

---

## Who I am and how I want answers
- I lead an MLOps team. 30+ years in backend, frontend, AI engineering, DevOps and MLOps. Give in-depth, concrete, technical answers with sources and a recommendation, not a survey.
- Every research or long written deliverable must also come as a visual, interactive artifact (tabbed page with diagrams, matrices, selectors, simulators), delivered with it, unasked. Keep the written report as the sourced reference.
- I like a narrated guided tour on those visuals in my cloned ElevenLabs voice "Bojan" (voice_id bmuQWy5wvQR0l50oOki3, model eleven_v4). It costs my credits (~0.95 per character): ask me before generating each tour.
- Before I present research, run a sceptical fact check with independent reviewer agents ("a pessimistic agent to see if we missed something").

## The project
- Goal: an AI Gateway on GCP / GKE so a couple of product teams can call the models they use today (probably Gemini) through it, with load distribution and a completely different model as backup. Later: many teams, model repos, vector stores, then a full AI platform.
- Constraints: part of GKE exists; no Google GPUs (a third-party provider sources GPUs across vendors); day-one security, team/role-based access and usage control; avoid long-term lock-in to proprietary managed services, favour open source.
- Current recommendation (fact-checked 2 Dec 2026, not yet confirmed by me): self-hosted OSS gateway on GKE, Google as capacity supplier. PoC: Agent Router (ex-Envoy AI Gateway) as lead candidate to prove, with three preconditions (Gateway API v1.6.1 vs GKE-managed v1.5.0; patched releases only; BackendTrafficPolicy + Redis instead of alpha QuotaPolicy); agentgateway challenger; hardened LiteLLM behind an Envoy edge as fallback; Bifrost in reserve. Phase one is 8 to 10 weeks. Apigee ruled out (cost floor, lock-in).
- Still open: Vertex or Gemini Developer API and which wire format; how the GPU broker delivers capacity; our country and data-residency limits.
- All files, decisions and the file map are in HANDOFF.md. Main report: ai-gateway/AI gateway options on GKE.md. Visual: "AI Gateway Field Guide" (https://claude.ai/artifact/WWnbEfymY5TXvbDx8csxz4, source ai-gateway/visual/index.html).

## Repo rules (asleekgeek/elevenlabs-app)
- Never open, print or log `.env` or the ElevenLabs API key; never ask for it in chat. Verify with `npx -y @elevenlabs/cli@latest onboard check --env-path .env`.
- Run scripts with `node --env-file=.env <file>`. Use the shared client from `client.js`. Ask before anything that generates audio (spends credits).
---
