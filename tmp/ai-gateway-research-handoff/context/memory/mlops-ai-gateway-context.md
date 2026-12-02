---
name: mlops-ai-gateway-context
description: The real-world goal behind AI-Gateway Research - MLOps team on GKE building an AI gateway for product teams (stated 2026-12-02)
metadata:
  type: project
  modified: 2026-12-02T05:25:30.882Z
---

Stated by the user on 2026-12-02. This supersedes the earlier in-repo prototype direction in [[ai-gateway-plan-direction]] as the main goal.

- The user is on an **MLOps team** that must let a couple of product teams call the models they use today (user thinks **Gemini**) **through an AI gateway**. Drivers: **distributed load behind the gateway** and **a completely different model as backup**.
- Infrastructure: **GCP / GKE**, parts of the GKE setup already exist. They **do not use Google GPUs**; a **third-party provider** acquires and provisions GPUs for them and negotiates with several vendors.
- Day-one requirements: security, role/team-based access, control over usage.
- Later, as more teams onboard (many teams): model repos, vector stores, advanced MLOps features; the gateway grows into a proper AI gateway and eventually a full AI platform.
- Strong preference: **no lock-in to a proprietary managed service** for this layer; wants Google's options evaluated but especially third-party / open-source ones.

**How to apply:** frame recommendations for a GKE-hosted, open-source-first gateway that can route to Gemini, other SaaS models and external-GPU self-hosted models. Research report: `/mnt/project-files/ai-gateway/` (written 2026-12-02; notes in the thread "Research AI gateway options for GKE").

## Research delivered 2026-12-02

Report: `/mnt/project-files/ai-gateway/AI gateway options on GKE.md` (about 11,700 words, sourced); raw notes in `/mnt/project-files/ai-gateway/research-notes/` (six files). Recommendation in the report, not yet confirmed by the user:
- Run an open-source gateway on GKE; treat Google as capacity supplier (global endpoint, Provisioned Throughput + spillover, Priority PayGo). Apigee ruled out as foundation (lock-in).
- PoC shortlist: Agent Router (renamed Envoy AI Gateway) preferred, agentgateway challenger, hardened LiteLLM only if native Gemini `generateContent` calls must fail over cross-provider or a keys/budgets UI is needed day one. Bifrost in reserve.
- Backup model must be on a non-Google control plane; two-tier design (identity/quota gateway on GKE + inference gateway per external GPU cluster) for self-hosted models later.
- Visual companion (interactive artifact "AI Gateway Field Guide", 10 tabs, published 2026-12-02): https://claude.ai/artifact/WWnbEfymY5TXvbDx8csxz4 ; source `/mnt/project-files/ai-gateway/visual/index.html` (republish that path with `url` set to update in place).
- Open questions still unanswered by the user: Vertex vs Gemini Developer API and wire format; form in which the GPU provider delivers capacity (VMs, Kubernetes, endpoints).
