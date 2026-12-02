---
name: ai-gateway-research-deliverables
description: Where the AI gateway research, fact check and narrated visual live, and what the fact check changed (2026-12-02)
metadata:
  type: project
  modified: 2026-12-02T06:55:46.710Z
---

AI gateway options research for the user's MLOps team (GCP/GKE, third-party GPUs, no proprietary lock-in). See [[mlops-ai-gateway-context]].

**Files** (all under `/mnt/project-files/ai-gateway/`):
- `AI gateway options on GKE.md`: the written report. `fact-check/report-before-fact-check.md` is the untouched pre-check copy.
- `fact-check/`: `BRIEF.md`, five reviewer files `01`..`05`, plus `06-corrections-applied.md` (change log) and `Fact-check report.md` (reader summary: 15 headline corrections, ten points to say aloud as unverified).
- `visual/index.html`: source of the published artifact "AI Gateway Field Guide", https://claude.ai/artifact/WWnbEfymY5TXvbDx8csxz4 (version 3 has the fact-check corrections and a 24.5-minute narrated tour). `visual/audio/`, `visual/words/`, `visual/tooling/` hold the narration, word timings and build scripts. See [[narrated-tour-pipeline]].

**Recommendation after the fact check (2026-12-02):** self-hosted open-source gateway on GKE. Agent Router (renamed Envoy AI Gateway) is the lead candidate *to prove*, agentgateway the challenger, hardened LiteLLM behind an Envoy edge the fallback. No omitted product displaced these.

**What the fact check changed:**
- Phase one is eight to ten weeks, not six, with measurable exit criteria.
- Three preconditions for Agent Router: GKE manages Gateway API v1.5.0 at best while supported Agent Router releases need v1.6.1; run only patched releases (24 advisories in 2026); use `BackendTrafficPolicy` plus Redis, not the alpha `QuotaPolicy`.
- agentgateway is at v1.8.1 and has no budgets in its open build on Kubernetes. Bifrost needs the same security review as LiteLLM.
- The 27 Feb 2026 Gemini incident hit Global and US regions, not the EU.
- Closing the bypass needs an organisation policy plus an egress rule, not removing one IAM role.

**Still unanswered by the user:** Vertex or Gemini Developer API and which wire format; in what form the GPU broker delivers capacity; the team's country and data-residency limits.
