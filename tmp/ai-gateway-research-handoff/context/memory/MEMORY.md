# Project memory

## Person & org context
- ASleekGeek leads an MLOps team. Infra: GCP / GKE; partial GKE setup exists. GPUs are NOT Google's: a third-party provider sources and provisions GPUs across vendors.
- Goal: AI Gateway first (product teams call their current models, likely Gemini, through it with load distribution and a fallback to a different model), then gradually a full AI platform (model repos, vector stores, etc.) for many teams.
- Strong preference: avoid long-term lock-in to proprietary managed services for the gateway; favor open-source/third-party options. Day-one needs: security, role/team-based access, usage control.
- Wants in-depth, concrete answers (30+ yrs experience).
- Every research deliverable must also come as a visual, interactive artifact (like the AI Control Plane Reference), not just a long text report. Visual catch-up is far faster for them.

## Work so far
- Design doc from the AI Control Plane tour lives in local repo elevenlabs-app under docs/ai-control-plane/.
- AI gateway options research (GKE, open-source first), fact-checked 2026-12-02: report, fact check and narrated visual under /mnt/project-files/ai-gateway/; artifact "AI Gateway Field Guide". Recommendation: self-hosted OSS gateway on GKE; Agent Router lead candidate to prove (three preconditions), agentgateway challenger, hardened LiteLLM fallback; phase one is eight to ten weeks. See ai-gateway-research-deliverables.md.
- Narrated tours in the user's cloned voice: pipeline in narrated-tour-pipeline.md. The user wants a narrated tour and a sceptical fact check on research they will present.
