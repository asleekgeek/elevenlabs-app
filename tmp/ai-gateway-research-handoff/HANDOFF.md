# HANDOFF: AI-Gateway Research

Read this file first. It is written for a Claude picking up this project cold. It tells you who you are working for, what has been decided, where every file is, and what is still open. Everything stated here was true on **2 December 2026**.

---

## 1. Who you are working for

- **ASleekGeek** (GitHub `asleekgeek`) leads an **MLOps team**. More than 30 years in the field, from the Commodore 64 era to current AI and MLOps: backend, frontend, AI engineering, DevOps, MLOps.
- **How they want answers:** in depth, concrete and technical. Skip the basics, show the mechanism, cite sources, give a recommendation rather than a survey.
- **Standing rule: every research or long written deliverable also ships as a visual, interactive artifact** (tabbed single page with diagrams, matrices, selectors and simulators), in the same delivery, without being asked. Their words: the difference between catching up by reading and by following a visual "can be a week". The written report stays as the sourced reference.
- **They like a narrated guided tour** in their own cloned voice on those visuals ("It was awesome to have a naration"). Narration spends their ElevenLabs credits, so get a go-ahead per tour. Pipeline in section 7.
- **Before they present research, they want a sceptical fact check** "through a pessimistic agent to see if we missed something". That request is standing approval to use reviewer subagents for the check.

## 2. The goal

The MLOps team must let **a couple of product teams call the models they use today (probably Gemini) through an AI gateway**, for two reasons:

1. **Distributed load** behind the gateway.
2. **A completely different model as backup** when Gemini fails.

Constraints and context:

- Infrastructure is **GCP / GKE**; part of the GKE setup already exists.
- They **do not use Google GPUs**. A **third-party provider** sources and provisions GPUs across several vendors.
- **Day-one requirements:** security, role- and team-based access, control over usage.
- **Strong preference: no long-term lock-in to a proprietary managed service** for the gateway layer. Evaluate Google's options, but favour open-source and third-party.
- **Later:** more teams onboard (many), then model repositories, vector stores and advanced MLOps features. The gateway grows into a proper AI gateway and eventually a full AI platform.

History: on 1 Dec 2026 the project started from a broader "Federated AI Control Plane" study (section 4.1) and briefly aimed at prototyping a gateway inside the `elevenlabs-app` repo. On 2 Dec 2026 the user re-scoped it to the real-world MLOps gateway above. **The MLOps gateway is the main goal now**; the in-repo prototype is parked.

## 3. Current recommendation (fact-checked 2 Dec 2026)

Headline: **Own the gateway, rent the capacity.**

- **No Google-native product meets all four needs** (Gemini load distribution, failover to a non-Google model, team-level token control, no proprietary gateway). Apigee covers three but costs about $30k to $53k a year per region and is Google-specific: ruled out as the foundation. API Gateway model routing, GKE Inference Gateway, Agent Gateway and Model Armor each solve a neighbouring problem.
- **Run an open-source gateway on GKE.** Treat Google as a capacity supplier (global endpoint, Provisioned Throughput with spillover, Priority PayGo), not as the control point.
- **Proof of concept, about three weeks, three candidates:**
  - **Agent Router** (the renamed Envoy AI Gateway; Apache-2.0, foundation-governed): **lead candidate to prove**, with three preconditions:
    1. **Gateway API versions.** GKE manages the CRDs at v1.5.0 at best and reverts manual changes; Agent Router v1.2 and v1.3 need v1.6.1. This is "gate zero".
    2. **Security record.** 24 advisories (5 High) in 2026. Run only patched releases.
    3. **Quotas.** `QuotaPolicy` is `v1alpha1` and fails open by default. Use `BackendTrafficPolicy` plus Redis for per-team limits.
  - **agentgateway**: challenger. v1.8.1; no budgets in the open Kubernetes build; 12 advisories (1 High).
  - **Hardened LiteLLM behind an Envoy edge**: fallback. It is the only maintained open option that translates native Gemini `generateContent` to another provider and ships keys, teams and budgets with a UI. But it had two supply-chain compromises in 2026, three CVEs on CISA's exploited list, and SSO, audit and JWT auth sit behind its licence.
  - **Bifrost**: in reserve, under the same security review as LiteLLM.
- **The deciding fact is still unknown:** do the teams call Vertex or the Gemini Developer API, in native or OpenAI wire format, with which Gemini-only features? That picks between "Agent Router alone", "agentgateway" and "LiteLLM".
- **The backup model must sit on a non-Google control plane** for platform-wide faults. The 27 Feb 2026 Gemini incident hit the global endpoint and US, Montréal and São Paulo regions, not the EU, so an EU Gemini pool may be the cheapest *first* backup where residency allows.
- **Closing the bypass** needs an organisation policy (`constraints/gcp.restrictServiceUsage`) plus an egress deny for `generativelanguage.googleapis.com`, then an IAM audit. Removing one IAM role is not enough.
- **Later shape: two tiers.** One identity-and-quota gateway on GKE, plus one inference gateway (vLLM, llm-d, InferencePool) per external GPU cluster. Google's multi-cluster inference routing cannot reach non-Google clusters.

**Roadmap**

| Phase | Timing (estimate) | What it adds | Exit criteria |
|---|---|---|---|
| 1. First teams on the gateway | Weeks 0 to 10 (8 to 10 weeks, not 6) | Internal endpoint, Gemini capacity ladder, one evaluated non-Google fallback, workload identity (no issued keys), token limits, usage records, bypass closed | Two named services at 100% through the gateway for 14 days; one fault-injection drill passed; no principal outside the gateway project can call `aiplatform.endpoints.predict`; token counts within ~2% of billing export |
| 2. Proper AI gateway | Months 3 to 6; trigger: 3rd to 5th team | Pull-request onboarding, model catalogue and alias ownership, evaluation gate per fallback, PT and traffic classes, first open-model backend | A team onboards with only a review from the platform team |
| 3. Self-hosted models, model repo, vector layer | Months 6 to 11; trigger: base load above break-even, or data control | One GPU-vendor cluster as tier-two backend, signed OCI model artifacts, embeddings and vector store | Self-hosted model in production behind an alias with the same identity, limits and telemetry |
| 4. AI platform | Month 11 on; trigger: agents or a 2nd GPU vendor | Fleet governance, MCP and agent gateway with delegated identity, compliance evidence | Uniform policy and audit across clusters |

Phase 1 depends on four outside things: a GKE version whose managed Gateway API bundle the gateway supports, organisation-admin time, a signed contract with the second model provider, and an evaluation set from each product team.

The user has **not yet confirmed** this recommendation. They said the research "is all exactly what I need for today".

## 4. What is in this folder

This folder is `tmp/ai-gateway-research-handoff/` in the repo **asleekgeek/elevenlabs-app**. Paths below are relative to it; the rest of the repo (section 4.4) is the repo itself.

```
HANDOFF.md                      ← this file
NEW-PROJECT-INSTRUCTIONS.md     ← paste into the new project's instructions / memory
context/memory/                 ← the old project's memory files, verbatim
ai-gateway/                     ← THE MAIN WORK (gateway research, fact check, visual)
ai-control-plane/               ← earlier study: Federated AI Control Plane design doc
media/                          ← two voice samples (tour video: see 4.3)
```

### 4.1 `ai-gateway/`: the main work

| Path | What it is |
|---|---|
| `AI gateway options on GKE.md` | **The report** (~11,700 words, every claim sourced), fact-checked in place. Start here after this file. Sections: Google options → open-source families → shortlist and acceptance tests → phase 1 plan → phases 2 to 4 → open questions → conclusion. |
| `fact-check/Fact-check report.md` | **Reader summary of the fact check**: 15 headline corrections, what was confirmed, ten points to "say aloud as unverified". |
| `fact-check/BRIEF.md` | The sceptical brief given to the five reviewers. |
| `fact-check/01`..`04-*.md` | Four reviewers, one part each, every claim checked against primary sources (verdict tables incl. "Could not verify"). |
| `fact-check/05-red-team-and-consistency.md` | Red team: attacked the ten central claims and found 20 internal contradictions. |
| `fact-check/06-corrections-applied.md` | Change log: 136 findings applied, 13 claims softened, 28 left out. |
| `fact-check/report-before-fact-check.md` | Untouched pre-check report, for diffing. |
| `research-notes/*.md` | Six raw research notes (Gemini load and failover, Google-native options, governance and roadmap, Kubernetes-native gateways, LLM-native gateways, self-hosted models on external GPUs). The report was written from these. |
| `visual/index.html` | **Source of the published artifact "AI Gateway Field Guide"** (10 tabs, version 3 with fact-check corrections and a 24.5-minute narrated tour). Open it locally in a browser next to `visual/audio/`. |
| `visual/audio/01..11-*.mp3` | Narration, one file per tour chapter, in the user's cloned voice. |
| `visual/words/*.json` | Per-word timings from transcription, used to sync captions and page movements. |
| `visual/tooling/` | Build scripts: `build_tour.py` (aligns script to word timings, injects cues), `check_cues.js` and `play_check.js` (Playwright checks), `tour.json` (narration script), `fc/` (fact-check patching tools), plus pre-fact-check snapshots. |

### 4.2 `ai-control-plane/`: the earlier study

| Path | What it is |
|---|---|
| `design.md` | "Design: Federated AI Control Plane" (1 Dec 2026): vendor-neutral reference design. AI gateway's six functions (admission, policy, tool mediation, context envelope, model/cost routing, observability), identity intersection rule, action tiers and MCP, data provenance, platform mapping, adoption roadmap. Section 12 applies it to the `elevenlabs-app` repo. |
| `tour-transcript.md` | Exact transcript of the AI Control Plane narrated tour (11 chapters, 22m17s). |
| `diagrams/*.mmd`, `*.svg` | Architecture, request lifecycle and ElevenLabs-gateway diagrams (Mermaid source and rendered SVG). |

Note: this design doc also exists, uncommitted, in the user's local checkout under `docs/ai-control-plane/`. This folder is its only copy on GitHub.

### 4.3 `media/`

- The tour video `ai-control-plane-tour.mp4` (57 MB, screen recording of the AI Control Plane narrated tour) is not checked in; download it from the repo's [v0.1.0 release](https://github.com/asleekgeek/elevenlabs-app/releases/tag/v0.1.0).
- `sample-eleven_multilingual_v2.mp3`, `sample-eleven_v4.mp3`: voice-model comparison samples. `eleven_v4` was chosen.

### 4.4 The rest of the repo

You are inside **https://github.com/asleekgeek/elevenlabs-app** (private).

What the repo holds: a minimal Node.js (ES modules) starter for the ElevenLabs API (`@elevenlabs/elevenlabs-js` v2), plus the **AI Control Plane Reference** interactive site (`site/index.html`, `site/audio/`), its narration script (`narration/tour.json`), the study guide and its fact check (`guide/`), and build scripts (`scripts/build-narration.js`, `scripts/record-video.js`). The tour video is attached to release v0.1.0.

**Repo rules from its `CLAUDE.md` (strict; follow them):**

- The API key lives in `.env` as `ELEVENLABS_API_KEY`. **Never open, print, `cat` or log `.env` or the key.** Never write it into code, never ask for it or accept it in chat. Verify with `npx -y @elevenlabs/cli@latest onboard check --env-path .env`.
- Run scripts as `node --env-file=.env <file>`; `npm start` runs `index.js` (lists models, free).
- `client.js` exports the single shared client. Don't create another `ElevenLabsClient`; pass no `apiKey`.
- Anything that makes audio spends credits: **ask before running it**.
- SDK v2 fields are camelCase; pick models by `modelId`. Defaults: `eleven_flash_v2_5` (latency), `eleven_multilingual_v2` / `eleven_v3` / `eleven_v4` (quality).
- Don't delete untracked files, don't `git clean`, keep downloads out of the repo.

This folder contains **no `.env`, keys or credentials**.

## 5. Published artifacts (claude.ai)

| Artifact | Link | Source |
|---|---|---|
| **AI Gateway Field Guide** (main visual, narrated) | https://claude.ai/artifact/WWnbEfymY5TXvbDx8csxz4 | `ai-gateway/visual/index.html` + `visual/audio/` |
| AI Control Plane Reference + narrated tour | https://claude.ai/artifact/7ypfCYC1JgWXMTYivoXkq6 | repo `site/index.html` + `site/audio/` |
| AI Control Plane Study Guide | https://claude.ai/artifact/S7kzPzKotehuSxWNrvArKc | repo `guide/study-guide.md` |

Artifacts are **private to the owner's account by default**. If the new project runs under a different account, the owner must share them, or you republish from the source files: publish `index.html` and map each `audio/*.mp3` in the artifact's `files`.

## 6. Open questions (only the team can answer)

These change design decisions. The first three are the most urgent and the user has not answered them yet.

1. **Vertex or Gemini Developer API, which wire format (native `generateContent` or OpenAI-compatible), which model IDs, which Gemini-only features?** Decides the gateway candidate and which calls can never fail over.
2. **In what form does the GPU broker deliver capacity** (VMs, Kubernetes clusters, endpoints), at which vendors, on what terms? Decides almost all of phase 3.
3. **Country, sector and data-residency limits.** Decides whether the backup is a second provider, an EU Gemini pool, Claude on Vertex, or an open model on own GPUs.
4. Peak tokens per minute, streaming share, current 429 rates, spend tier.
5. What "a completely different model" means to stakeholders, and who owns fallback evaluation.
6. Where callers run, and which cannot present a workload identity.
7. Showback or chargeback; hard or soft caps; production priorities.
8. Exact GKE state: version, channel, managed Gateway API bundle, Autopilot or Standard, mesh, GitOps, secrets tooling.
9. Team size to own the gateway and Redis; on-call; is a commercial licence for SSO and audit acceptable?
10. Logging and retention rules for prompt bodies.
11. When agent and MCP workloads arrive.

Points the fact check could **not** verify (say them aloud as unverified when presenting): GPT 6.x on Model Garden's global endpoint; Off-peak PayGo details; a Gateway API v1.6 bundle on GKE 1.36; Vertex retirement date of `gemini-3.6-flash` and its handling of deprecated sampling parameters; whether an agentgateway retry moves to the next priority group; whether the endpoint picker returns 429 or 503 under saturation; whether Agent Router images are signed; LiteLLM's ">25 CVEs" is Thoughtworks' count; extra projects adding no tier capacity is a doc reading; the 8 to 10 week estimate has no published precedent.

## 7. How the narrated tours were made

Proven from a Claude cloud session, 2 Dec 2026:

1. ElevenLabs connector `creative_generate_speech`: model `eleven_v4`, the user's cloned voice **"Bojan"** (`voice_id` `bmuQWy5wvQR0l50oOki3`), one take, one call per chapter, all on one flow. **Never repeat a call to retry**: it charges again.
2. Poll `creative_get_flow_run_status`, then `creative_transcribe_audio` (`eleven_scribe_v1`, `connect_from` the speech node, free) for per-word timings.
3. Download the mp3 and the words file promptly (URLs expire). The cloud environment needed `elevenlabsusercontent.com` allowed; `api.elevenlabs.io` was blocked there.
4. `ai-gateway/visual/tooling/build_tour.py` aligns the script to word timings and injects cues and captions; `check_cues.js` and `play_check.js` verify in Playwright.
5. Publish the page with the mp3s in the artifact's `files` map.

**Cost:** about 0.95 credits per character. The 22,900-character, 24.5-minute gateway tour cost about 21,600 credits. **Get the user's go-ahead per tour.**
**Order:** fact-check and correct content first, then generate audio. A wrong sentence can be cut for free with ffmpeg at the word timings.

## 8. Suggested next steps

The user has not chosen one. Natural candidates, in rough order of value:

1. Get answers to open questions 1 to 3, then rerun the candidate selection rule (report, "The shortlist and the rule that picks the winner").
2. Turn phase 1 (weeks 0 to 2) into a concrete plan: traffic inventory, gate-zero GKE check, PoC harness with the acceptance tests from the report.
3. Write the PoC acceptance tests as runnable checks (failover of the failing request, limits holding across replicas, exit drill).
4. Rerun the gateway comparison in about two quarters (mid-2027): several components are alpha or Preview.

Whatever you deliver: sourced written version **plus** an interactive visual; offer narration; fact-check sceptically before anything is presented.
