# LLM-native AI gateways / LLM proxies for self-hosting on GKE (state as of early December 2026)

Research date: 2026-12-02. All "as of" statements refer to what sources showed between late October and 2 December 2026 unless dated otherwise. Vendor-authored sources are labelled "(vendor)". Several comparison sites cited here are themselves gateway vendors (Requesty, INFRO, Experiential Labs, enterpilot/GoModel, Ragmux, Maxim) and are labelled as such.

Headline changes in 2026 that reshape the shortlist (details and sources in the sections below):
- LiteLLM suffered two supply-chain compromises in 2026 (PyPI in March; PyPI plus official Docker images in October) and a run of proxy CVEs; it is mid-migration from Python to a Rust core.
- Portkey was acquired by Palo Alto Networks (closed 29 May 2026) and rebranded "Prisma AIRS AI Gateway"; its open-source repo has had no tagged release since January 2026.
- Helicone was acquired by Mintlify (March 2026, maintenance mode), and by November 2026 its site says it is part of Experiential Labs; its Rust AI Gateway repo is GPL-3.0 and effectively unmaintained.
- OpenRouter agreed to be acquired by Stripe (announced 19 August 2026).
- TensorZero: two secondary sources say the GitHub repo was archived on 12 June 2026; this could not be confirmed from the repo page itself (see conflicts).
- Bifrost (Maxim AI) is the most active Apache-2.0 challenger, but HA clustering, SSO, RBAC, guardrails and audit logs are Enterprise-only.

## Product landscape: architecture, licence, deployment model, pricing, maturity and project health

### Takeaway
Only three purpose-built LLM gateways are both actively developed and genuinely self-hostable on Kubernetes without a vendor control plane: LiteLLM (MIT core plus commercial `enterprise/` folder, Python moving to Rust), Bifrost (Apache-2.0 Go, open-core) and, with caveats about release activity, the Portkey OSS gateway (MIT, Node.js). OpenRouter, Cloudflare AI Gateway, Vercel AI Gateway, Requesty, Unify, Martian and Databricks Unity Gateway are SaaS-only; TrueFoundry self-hosting is Enterprise-tier only; Helicone's gateway and (possibly) TensorZero are no longer safe bets for new adoption.

### Cited Findings

**LiteLLM (BerriAI)**
- Positioning: open-source AI gateway (proxy server) plus Python SDK; one OpenAI-format (or native-format) API for 100+ providers; README now describes it as "Rust core with Python SDK" (vendor) — [GitHub BerriAI/litellm](https://github.com/BerriAI/litellm)
- Licence: gateway and SDK are MIT; code under the `enterprise/` directory is under a commercial licence and needs a paid licence key in production — [Geekflare review, 22 Oct 2026](https://geekflare.com/open-source/litellm/); [litellm.ai/about (vendor)](https://www.litellm.ai/about); [Experiential Labs comparison (competitor), Nov 2026](https://www.experientiallabs.ai/blog/openrouter-vs-litellm)
- Pricing: Open Source $0 self-hosted "forever"; Enterprise is an annual licence "sized to your annual gateway request capacity, deployment architecture, and support needs — never per token"; 30-day trial key; air-gapped available (vendor) — [litellm.ai/pricing](https://www.litellm.ai/pricing); [litellm.ai/enterprise](https://www.litellm.ai/enterprise)
- Enterprise and open source use one image and one version number; the licence key enables Enterprise features (vendor) — [LiteLLM version support](https://docs.litellm.ai/docs/enterprise/version_support)
- Scale/health signals (vendor-reported, Oct–Nov 2026): 58.8k–60K+ GitHub stars, 140+ providers, 92M+ PyPI downloads/month, 58,048 commits, ~1.4k open issues and ~4.2k open PRs — [litellm.ai/about](https://www.litellm.ai/about); [GitHub BerriAI/litellm](https://github.com/berriai/litellm); [GHSA page showing issue/PR counts](https://github.com/BerriAI/litellm/security/advisories/GHSA-3cv6-jpf6-8222)
- Release cadence: nightly `dev`, weekly `rc`, weekly stable minor line (moved from Saturday to Tuesday from the week of 2 Nov 2026); an LTS pilot on the 1.108 line started Nov 2026 with an `lts` image tag; policy of patching the four most recent stable lines is paused during the pilot (vendor) — [Release cycle](https://docs.litellm.ai/docs/proxy/release_cycle); [LTS pilot blog, 2 Nov 2026](https://docs.litellm.ai/blog/release-cadence-and-lts-pilot); [Version support](https://docs.litellm.ai/docs/enterprise/version_support)
- Company: YC W23; founders Krrish Dholakia and Ishaan Jaffer; a third-party profile reports a $1.6M seed and ~$7M ARR but flags these as uncorroborated — [GitHub README badge](https://github.com/berriai/litellm); [jaredwatkins.com profile, Aug 2026](https://www.jaredwatkins.com/research/compute-marketplaces/litellm)
- Rust migration: announced 22 Jun 2026 as "not a v2 and not a rewrite" (same config.yaml, DB, client API); migration tracker shows 39%–53% of "Major APIs" built depending on page version; the 1 Dec 2026 milestone covers only `/v1/messages` with simple-shuffle routing for Anthropic models on Anthropic/Bedrock/Vertex with supported callbacks — "Other endpoints, routing strategies, providers, and unsupported callbacks stay on Python" (vendor) — [Rust launch blog](https://docs.litellm.ai/blog/litellm-rust-launch); [Rust migration tracker](https://docs.litellm.ai/rust-migration); [Rust gateway docs](https://docs.litellm.ai/docs/proxy/rust_gateway)
- Independent review (Geekflare, tested v1.106.2): "a Python proxy that wants 4 GB of RAM per worker while the Rust core is still in beta, SSO and audit logs behind a licence, and two compromised releases on PyPI and Docker in 2026"; no published managed cloud plan — [Geekflare](https://geekflare.com/open-source/litellm/)
- A sign-up-gated "LiteLLM Cloud Beta" exists per a competitor's write-up — [Experiential Labs (competitor)](https://www.experientiallabs.ai/blog/openrouter-vs-litellm)

**Portkey (now Palo Alto Networks "Prisma AIRS AI Gateway")**
- Acquisition: Palo Alto Networks announced the deal 30 Apr 2026 and closed it 29 May 2026; Portkey becomes the AI gateway of Prisma AIRS — [PANW investor release](https://investors.paloaltonetworks.com/news-releases/news-release-details/palo-alto-networks-completes-acquisition-portkey-secure-ai); terms undisclosed, The Economic Times reported $120–140M citing sources — [GatewayScore, Aug–Sep 2026](https://gatewayscore.com/providers/portkey)
- OSS gateway: TypeScript/Node.js, MIT, runs via `npx @portkey-ai/gateway`, Docker, Node server or Cloudflare Workers; 3,457 commits — [GitHub Portkey-AI/gateway](https://github.com/Portkey-AI/gateway); [vdf.ai, Oct 2026](https://vdf.ai/blog/litellm-alternatives/)
- OSS project health: 13,250 stars; last release v1.15.2 on 12 Jan 2026; last commit 25 May 2026 (checked 22 Oct 2026) — "If you plan to self-host Portkey's gateway, ask the vendor where open-source development now happens" — [AI Tools Bakery, 22 Oct 2026](https://aitoolsbakery.com/blog/best-ai-llm-gateways/); no tagged release since 12 Jan 2026 confirmed by [GatewayScore](https://gatewayscore.com/providers/portkey)
- README announces "Gateway 2.0 (Pre-Release)": "Portkey's core enterprise gateway is merging into open-source with our 2.0 release" on a `2.0.0` branch — [GitHub Portkey-AI/gateway](https://github.com/Portkey-AI/gateway); GatewayScore says Gateway 2.0 moved circuit breakers, semantic cache, budget limits, model catalog, metadata governance and config management into open source while an "On-Prem Enterprise Gateway (gRPC, SSO, SCIM, AWS KMS, RBAC, JWT, audit logs, multi-workspace) is sold separately" — [GatewayScore](https://gatewayscore.com/providers/portkey)
- What the OSS build lacks: observability/logging are part of the hosted platform; budgets, rate limits, semantic caching, logging and tracing are listed for hosted/enterprise versions — [INFRO (competitor), Jul 2026](https://infro.io/blog/openrouter-alternatives-2026); [vdf.ai](https://vdf.ai/blog/litellm-alternatives/); LiteLLM's benchmark states "Portkey's open-source gateway has none of these features" (virtual keys, budgets, RPM/TPM, spend logs, Prometheus) (vendor/competitor) — [LiteLLM Better Benchmarks](https://docs.litellm.ai/blog/better-benchmarks)
- Hosted pricing (page dated 15 Sep 2026): Developer free (10k recorded logs/month, 3-day log retention, "not suitable for production"); Production $49/month (100k logs, +$9 per extra 100k, RBAC, service-account keys, semantic caching); Enterprise custom (SSO, VPC hosting, private tenancy) — [portkey.ai/pricing](https://portkey.ai/pricing); by 19 Nov 2026 the pricing and sign-up pages redirected to a Palo Alto Networks contact form — [INFRO (competitor), "Who owns your AI gateway"](https://infro.io/blog/who-owns-your-ai-gateway-2026); Prisma AIRS AI Gateway is described as consumption-based, licensed through Software NGFW credits, quote required — [AI.info, read 19 Nov 2026](https://ai.info/tools/portkey-ai-gateway)
- Enterprise "hybrid" deployment: data plane (gateway containers via Helm, Redis cache, log store in S3/GCS/Azure Blob or document DB) in the customer VPC; control plane (dashboard, configs, analytics) hosted in Portkey's VPC; gateway sends anonymised metrics to the control plane — [Portkey enterprise architecture docs](https://portkey.ai/docs/product/enterprise-offering/private-cloud-deployments)

**Bifrost (Maxim AI)**
- Architecture/licence: Go, Apache-2.0, repo created 19 Mar 2025, 9,526 commits; runs via npx, Docker, Kubernetes or as a Go SDK; default branch `dev` — [GitHub maximhq/bifrost](https://github.com/maximhq/bifrost)
- Stars: 7,339 on 16 Aug 2026 — [druce.ai vendor wiki](https://druce.ai/governance/wiki/vendors/bifrost); 9,577 on 16 Nov 2026 — [LLM Ops Guide, 19 Nov 2026](https://llmopsguide.com/articles/bifrost-ai-gateway)
- Open-core split: OSS "is a complete single-node gateway with no usage cap"; Enterprise (custom pricing, 14-day trial, private-registry images) adds clustering, adaptive routing, circuit breaker, SSO/OIDC, SCIM, RBAC, guardrails/redaction, signed audit logs, log export, Vault/cloud secret managers, Datadog/Kafka/BigQuery/PubSub/Splunk connectors; Enterprise requires PostgreSQL — [LLM Ops Guide](https://llmopsguide.com/articles/bifrost-ai-gateway); [Bifrost Enterprise overview (vendor)](https://docs.getbifrost.ai/enterprise/overview); [getmaxim.ai/llm-info (vendor)](https://www.getmaxim.ai/llm-info)
- Company risk: Maxim AI founded 2023, $3M seed (Elevation Capital, announced 18 Jun 2024), no later round or M&A as of 16 Aug 2026 — "a seed-stage company on a ~$3M raise from mid-2024 is maintaining infrastructure you would put on the critical path of every model call" — [druce.ai](https://druce.ai/governance/wiki/vendors/bifrost)
- Compliance claims: SOC 2 Type II, ISO 27001, HIPAA, GDPR (vendor) — [getmaxim.ai/llm-info](https://www.getmaxim.ai/llm-info)

**TensorZero**
- Rust gateway inside an "LLMOps platform" (gateway, observability, evaluation, optimisation, experimentation); Apache-2.0; "100% self-hosted and open-source"; paid complement is "TensorZero Autopilot"; 4,100 commits; README still says "Is TensorZero production-ready? Yes" — [GitHub tensorzero/tensorzero](https://github.com/tensorzero/tensorzero)
- CONFLICT: "GitHub shows the tensorzero/tensorzero repository as archived by its owner on 12 June 2026, read-only" — [INFRO (competitor)](https://infro.io/blog/who-owns-your-ai-gateway-2026); also "Apache 2.0; archived in June 2026" — [vdf.ai](https://vdf.ai/blog/litellm-alternatives/). The repo page fetched for this research (snapshot 28 Nov 2026) showed the normal README and did not surface an archive notice in the extracted text — [GitHub tensorzero/tensorzero](https://github.com/tensorzero/tensorzero). A third-party benchmark in Nov 2026 still tested `tensorzero/gateway:latest` at version 2026.6.0, i.e. no release newer than June 2026 — [ENTERPILOT benchmark](https://github.com/ENTERPILOT/ai-gateway-reproducible-benchmark)

**Helicone AI Gateway**
- Mintlify announced acquisition 3 Mar 2026; "Helicone will continue operating in maintenance mode—security updates, bug fixes, and new models will keep shipping" and customers will be supported in "a smooth migration to another platform" — [Mintlify blog](https://www.mintlify.com/blog/mintlify-acquires-helicone)
- By Nov 2026 helicone.ai carries the banner "Helicone is now part of Experiential Labs. Details to come soon" — [AgentsCamp, reviewed 27 Nov 2026](https://agentscamp.com/tools/helicone); confirmed by [Experiential Labs docs (new owner)](https://docs.experientiallabs.ai/kb/compare/helicone)
- The self-hostable Rust router `Helicone/ai-gateway`: last functional commit 30 Jul 2025; only later commit is "Update license from Apache 2.0 to GPL v3.0" on 21 Nov 2025; newest release v0.2.0-beta.30 (21 Jul 2025); 622 stars — [Continuum review, Aug 2026](https://continuumcode.ai/guides/helicone-review); GPL-3.0 confirmed by [Ragmux (competitor)](https://ragmux.com/learn/self-hosted-ai-gateway-comparison)
- Main platform repo `Helicone/helicone` remains Apache-2.0 (~6,300 stars Nov 2026), but newest self-hosted Docker images date from Aug 2025 — [AgentsCamp](https://agentscamp.com/tools/helicone)

**OpenRouter (SaaS aggregator)**
- Proprietary hosted service; no self-hosted edition listed — [Experiential Labs (competitor)](https://www.experientiallabs.ai/blog/openrouter-vs-litellm)
- Pricing: inference at provider list price; platform fee charged on credit purchases — 5.5% Standard, 8% Business, Enterprise by contract; BYOK free up to $25,000/month of list-price inference then 5% — [openrouter.ai/pricing](https://openrouter.ai/pricing)
- Scale (vendor, Aug 2026): 10+ trillion tokens/day, 400+ models, ~90 staff — [OpenRouter "Joining Stripe"](https://openrouter.ai/blog/announcements/openrouter-is-joining-stripe)
- Acquisition: agreement announced 19 Aug 2026, "subject to customary closing conditions" — [OpenRouter blog](https://openrouter.ai/blog/announcements/openrouter-is-joining-stripe). CONFLICT on completion: INFRO says no completion notice from either company as of 16 Nov 2026 — [INFRO](https://infro.io/blog/who-owns-your-ai-gateway-2026); Experiential Labs says it "became part of Stripe on November 10, 2026" — [Experiential Labs](https://www.experientiallabs.ai/blog/openrouter-vs-litellm)

**Cloudflare AI Gateway (SaaS)**
- Runs on Cloudflare's network, all plans; core features (analytics, caching, rate limiting) free; Unified Billing adds a 5% fee on credit purchases with provider pricing passed through; guardrails billed as Workers AI inference (Llama Guard 3); DLP scanning free with two predefined profiles — [Cloudflare AI Gateway pricing](https://developers.cloudflare.com/ai-gateway/pricing)
- Logs: accounts created on/after 24 Sep 2026 use Workers Logs pricing; legacy limits are 100,000 logs total (Free) and 10M logs per gateway (Paid) — [Cloudflare AI Gateway pricing](https://developers.cloudflare.com/ai-gateway/pricing)

**Vercel AI Gateway (SaaS)**
- Proprietary, Vercel-hosted but callable from any infrastructure; "no markup and no platform fee on tokens" including BYOK; $5/month free credit on a model subset; add-ons priced per request (team-wide ZDR $0.10/1k requests, provider allowlist $0.10/1k, custom reporting, trace drains) — [Vercel AI Gateway pricing](https://vercel.com/docs/ai-gateway/pricing); [Vercel AI Gateway docs](https://vercel.com/docs/ai-gateway)

**Other entrants**
- TrueFoundry AI Gateway: proprietary; Developer free (3 users), Pro $25/user/month (20K requests+tool calls per user, $20 per extra 100K, SSO and custom roles), Enterprise custom — VPC/on-prem, air-gapped, data residency and audit logs are Enterprise-only — [TrueFoundry pricing](https://www.truefoundry.com/pricing); deployment options "SaaS, hybrid, or fully self-hosted in your own VPC" (vendor) — [TrueFoundry docs](https://www.truefoundry.com/docs/ai-gateway); acquired Seldon in 2026 — [CloudZero, Sep 2026](https://www.cloudzero.com/blog/llm-gateways)
- MLflow AI Gateway: Apache-2.0, ships inside the MLflow tracking server (`pip install 'mlflow[genai]'`), 50+ providers, traffic splitting, fallback chains, every request recorded as an MLflow trace, endpoints and API keys managed in the UI (vendor) — [mlflow.org AI Gateway](https://mlflow.org/genai/ai-gateway); Databricks describes it as offering "rate limits, fallbacks, guardrails and traffic splitting" — [Databricks answers page (vendor), Oct 2026](https://answers.databricks.com/open-source-ai-gateway)
- Databricks Unity Gateway (the Databricks-managed gateway product, tied to Unity Catalog privileges): SaaS on the Databricks platform, usage-based pricing; budgets, rate limits, guardrails, load balancing with fallbacks, MCP governance (vendor) — [Databricks Unity Gateway](https://www.databricks.com/product/artificial-intelligence/unity-gateway)
- Requesty: hosted only ("No open-source self-hosted deployment"), 5% markup on provider pricing including BYOK, EU (Frankfurt)/US/AP gateways, SSO/RBAC/audit logs in Enterprise (vendor) — [Requesty pricing](https://www.requesty.ai/pricing); [Requesty comparison](https://www.requesty.ai/blog/best-ai-gateways-2026)
- Unify and Martian: hosted model routers (benchmark-driven and per-request cost/quality routing respectively) — [CloudZero listicle, Sep 2026](https://www.cloudzero.com/blog/llm-gateways)
- new-api (QuantumNous): Go, self-hosted, OpenAI-/Claude-/Gemini-compatible APIs, upstreams include Gemini and Vertex AI; AGPL-3.0 with additional Section 7 terms (must preserve attribution and a visible link in the UI); commercial licence available on request; forked from One API — [GitHub QuantumNous/new-api](https://github.com/QuantumNous/new-api)
- one-api (songquanpeng): MIT, Go single binary, key management and redistribution with channels/groups/quotas; 1,210 commits; ships with default root password `123456` that must be changed — [GitHub songquanpeng/one-api](https://github.com/songquanpeng/one-api)
- Olla (thushan): Apache-2.0 Go proxy/load balancer for self-hosted inference (Ollama, vLLM, llama.cpp, etc.); explicitly "Local-First" — remote authenticated cloud APIs "are not a first-class use case"; designed to sit alongside LiteLLM — [Olla docs](https://thushan.github.io/olla); [GitHub thushan/olla](https://github.com/thushan/olla)
- GoModel (enterpilot): Go, MIT, repo created Dec 2025, ~1.1k stars, Helm directory in repo, providers include Gemini and Vertex AI; a commercial "GoModel Pro" adds OIDC SSO, prompt compression and intelligent routing under a separate licence — [GitHub ENTERPILOT/GoModel](https://github.com/ENTERPILOT/GoModel); [GoModel licence page](https://gomodel.enterpilot.io/docs/about/license)
- Also seen in 2026 tests: OmniRoute, LLMGateway (theopenco), and a "Langfuse AI Gateway" — [ENTERPILOT benchmark](https://github.com/ENTERPILOT/ai-gateway-reproducible-benchmark); [SitePoint, Nov 2026](https://www.sitepoint.com/what-breaks-when-a-self-hosted-llm-gateway-hits-1-000-concurrent-streams/)

### Inferences
- For a GKE team that wants no proprietary control plane, the realistic shortlist is LiteLLM OSS (or Enterprise licence on the same image) and Bifrost OSS (or Enterprise); Portkey OSS is a lightweight stateless router whose roadmap now belongs to a security vendor and whose richer features require either the unreleased 2.0 branch or a Palo Alto contract.
- TensorZero and Helicone's gateway should be treated as "verify before adopting": at minimum, neither shows evidence of releases in the second half of 2026.
- TrueFoundry and Portkey Enterprise can run a data plane on GKE but are commercial, sales-led products; this conflicts with the stated preference to avoid proprietary lock-in.

### Gaps
- Could not confirm TensorZero's archive status first-hand (GitHub archive banner not visible in the extracted page); needs a direct check of the repo before the report states it as fact.
- No reliable primary source found for BerriAI/LiteLLM funding beyond YC W23; no primary source for Portkey's deal value.
- Enterprise list prices for LiteLLM, Bifrost, Portkey/Prisma AIRS and TrueFoundry are not published.
- Did not find a first-hand statement from Palo Alto Networks on the future of the MIT Portkey gateway repo or the Gateway 2.0 open-source branch.
- GitHub star counts for TensorZero, one-api and new-api were not captured.

## Load balancing and reliability: routing across many deployments of one model, retries, cooldowns, circuit breaking, fallback chains, streaming failover

### Takeaway
LiteLLM has the deepest documented routing model for "many deployments of the same model" (weights, RPM/TPM-aware, latency, cost, priority orders, cooldowns shared via Redis, typed fallbacks, and optional mid-stream continuation), and it is all in the MIT build. Bifrost OSS does weighted key selection, retries and fallback chains, but adaptive (health-based) routing and the circuit breaker are Enterprise features; Portkey OSS covers weighted load balancing, fallbacks and retries via declarative configs.

### Cited Findings

**LiteLLM**
- Routing strategies (all after filters such as cooldown/pre-call checks): `simple-shuffle` (default; weighted random using per-request weights, then `weight`, then `rpm`, then `tpm`), `least-busy`, `usage-based-routing-v2` (lowest TPM this minute that stays under TPM/RPM), `latency-based-routing` (lowest recent latency; time-to-first-token for streams), `cost-based-routing`, plus custom strategies and plugins — [LiteLLM strategies docs](https://docs.litellm.ai/docs/router/learn/strategies)
- Per-key/per-team routing weights are supported, so one team can send most traffic to one deployment without a separate router — [LiteLLM strategies docs](https://docs.litellm.ai/docs/router/learn/strategies)
- The load-balancing page recommends `simple-shuffle` and labels `usage-based-routing` "(bad for perf)" — [LiteLLM load balancing](https://docs.litellm.ai/docs/proxy/load_balancing)
- Deployment priority: `order` levels inside a model group (e.g. provisioned throughput first, pay-as-you-go second); a failure walks down orders before leaving the group; each order level gets its own retry loop — [LiteLLM reliability docs](https://docs.litellm.ai/docs/router/learn/reliability)
- Retries/fallbacks defaults: `num_retries` 2; `max_fallbacks` 5; separate `fallbacks`, `context_window_fallbacks`, `content_policy_fallbacks`, `default_fallbacks`; `enable_weighted_failover` (re-pick among healthy siblings before falling back to another group); per-error-type `retry_policy` — [LiteLLM router configuration reference](https://docs.litellm.ai/docs/router/api_reference/configuration)
- Fallback targets can be a completely different model group/provider, with per-hop parameter overrides — [LiteLLM reliability docs](https://docs.litellm.ai/docs/router/learn/reliability)
- Cooldowns: default `cooldown_time` 5 s; `allowed_fails` (3) or per-error `allowed_fails_policy`; a cooldown is a TTL key `deployment:{id}:cooldown`; "There is no probe request and no early reset on success" (i.e. not a half-open circuit breaker) — [LiteLLM reliability docs](https://docs.litellm.ai/docs/router/learn/reliability); [configuration reference](https://docs.litellm.ai/docs/router/api_reference/configuration)
- Optional background health-check routing (`enable_health_check_routing`) drops deployments failing health checks — [configuration reference](https://docs.litellm.ai/docs/router/api_reference/configuration)
- Streaming failover: if a stream breaks before any content reaches the caller the router retries/falls back transparently; after content has been sent the stream fails unless `enable_mid_stream_fallback_continuation` is set, in which case a plain-text chat stream is continued on a fallback deployment using assistant prefill; streams that already emitted tool calls, thinking blocks, audio/images or constrained JSON output are never continued — [LiteLLM reliability docs](https://docs.litellm.ai/docs/router/learn/reliability)
- Multi-replica semantics: cooldowns are shared through Redis within about a second; deployment-level `rpm`/`tpm` limits are "soft" (counters incremented after responses, so bursts can overshoot); the default error-rate cooldown is decided per process — [LiteLLM shared state docs](https://docs.litellm.ai/docs/router/learn/shared_state)
- Independent test (ComputingForGeeks, Nov 2026, LiteLLM v1.106.6 vs Bifrost v2.4.0): with a backend killed 10 s into a 30 s run both gateways achieved 100% success (p99 66 ms Bifrost vs 179 ms LiteLLM); with one key always returning HTTP 429 both achieved 100% success over 3,000 requests (p99 661 ms vs 1,283 ms) — [ComputingForGeeks](https://computingforgeeks.com/litellm-vs-bifrost/)

**Bifrost**
- OSS: retries and fallbacks "separate per-key failures, such as a 429, from provider outages, rotate keys, and then move down a fallback chain"; CEL-expression routing rules; a complexity router; session affinity — [LLM Ops Guide](https://llmopsguide.com/articles/bifrost-ai-gateway)
- Weighted API keys per provider (`weight` on each key; ~10 ns weighted key selection claimed) and per-virtual-key provider weights — [Bifrost provider config](https://docs.getbifrost.ai/deployment-guides/config-json/providers); [Bifrost governance config](https://docs.getbifrost.ai/deployment-guides/config-json/governance); [GitHub README (vendor)](https://github.com/maximhq/bifrost)
- When a provider config under a virtual key exceeds its rate limit, that provider is excluded from routing while other providers on the same key remain available — [Bifrost budget and limits](https://docs.getbifrost.ai/features/governance/budget-and-limits)
- Enterprise-only: adaptive routing (routes to the healthiest provider/key, holds back refused keys), circuit breaker (failover when an endpoint signals degradation), clustering — [Bifrost Enterprise overview](https://docs.getbifrost.ai/enterprise/overview); [LLM Ops Guide table](https://llmopsguide.com/articles/bifrost-ai-gateway)
- Vendor description of the Enterprise breaker: keys above 2% error rate are marked Degraded, above 5% Failed with automatic rerouting; recovery with "90% penalty reduction in 30 seconds" — [Bifrost enterprise scalability page (vendor)](https://getmaxim.ai/bifrost/resources/enterprise-scalability)

**Portkey**
- OSS gateway: fallbacks to another provider/model on failure, automatic retries up to five attempts with exponential backoff, load balancing, conditional routing — [INFRO (competitor)](https://infro.io/blog/openrouter-alternatives-2026); [vdf.ai](https://vdf.ai/blog/litellm-alternatives/)
- Platform feature list also includes per-strategy circuit breaker, canary testing, request timeouts and budget limits — [Portkey feature overview](https://docs.portkey.ai/docs/introduction/feature-overview)

**TensorZero**
- Gateway provides routing, retries, fallbacks (to other providers or to entirely different "variants"), load balancing and granular timeouts; built-in A/B experimentation between variants — [TensorZero gateway docs](https://github.com/tensorzero/tensorzero/blob/main/docs/gateway/index.mdx); [GitHub README](https://github.com/tensorzero/tensorzero)

**SaaS gateways**
- OpenRouter: per-request `provider` object with `order`, `allow_fallbacks`, `only`, `ignore`, `sort` (price/throughput/latency), `max_price`, `zdr`, `data_collection`; default load-balancing weighted toward cheaper providers; `models` array for model-level fallbacks — [Metarix comparison, Oct–Nov 2026](https://metarix.io/ai-gateways-compared)
- OpenRouter BYOK caveat: when your keys fail or are rate limited, requests fall back to OpenRouter's shared capacity by default (spending credits) unless disabled per provider — [INFRO (competitor)](https://infro.io/blog/ai-gateway-pricing-models-compared)
- Cloudflare: request retries and model fallback; "Dynamic routes" are versioned flows with conditional, percentage-split, model, rate-limit and budget-limit nodes — [Cloudflare dynamic routing docs](https://developers.cloudflare.com/ai-gateway/features/dynamic-routing); dynamic routes currently accept the OpenAI chat-completions shape and require BYOK — [Metarix](https://metarix.io/ai-gateways-compared)
- Vercel: default routing orders providers by priority adjusted for recent health; `order` (preference with failover), `only` (hard filter), per-provider timeouts, model fallbacks — [Vercel provider options docs](https://vercel.com/docs/ai-gateway/models-and-providers/provider-options); failed BYOK requests are retried on Vercel's system credentials and billed to credits — [Vercel pricing docs](https://vercel.com/docs/ai-gateway/pricing)

### Inferences
- For "many Gemini regions/projects/keys behind one model name", LiteLLM's model-group abstraction (multiple `vertex_ai/...` deployments with different `vertex_project`/`vertex_location`, each with `rpm`/`tpm`, `weight` and `order`) maps directly onto the requirement, with cross-provider fallback as a second layer. Bifrost models the same thing as multiple weighted keys (each with its own `vertex_key_config` project/region) under the `vertex` provider.
- LiteLLM's cooldown is a time-boxed ejection rather than a true circuit breaker with half-open probing; teams wanting probe-based recovery need health-check routing or an Enterprise Bifrost/other mesh-level breaker.
- Mid-stream failover is inherently limited everywhere; LiteLLM's prefill-continuation is the only documented attempt found, and it excludes tool-call and thinking streams, which are common with Gemini agents.

### Gaps
- No documentation found on Bifrost's or Portkey's behaviour when a stream breaks mid-response.
- Whether LiteLLM's mid-stream continuation works with Gemini (which has limited assistant-prefill support) is not stated in the docs retrieved.
- No detail retrieved on TensorZero's load-balancing algorithms (weights vs latency) or on cooldown semantics.

## Google support: Vertex AI Gemini and Gemini Developer API, native passthrough vs OpenAI translation, Vertex auth (service accounts / Workload Identity), Gemini feature coverage

### Takeaway
LiteLLM and Bifrost both offer native Google-format endpoints so Google GenAI SDK clients keep working (LiteLLM: `/v1beta/...:generateContent` with load balancing and fallbacks, plus a raw `/vertex_ai` passthrough; Bifrost: `/genai` drop-in), alongside OpenAI-format translation. Bifrost documents GKE Workload Identity explicitly; LiteLLM documents service-account files and Application Default Credentials. Portkey supports Vertex via service-account JSON and regional/global endpoints, but its Google-native surface is passthrough-style.

### Cited Findings

**LiteLLM**
- Native Gemini endpoint: `/generateContent` "is a drop-in for Google's Generative Language REST API"; supports cost tracking, logging, end-user tracking, streaming, fallbacks and load balancing "between supported models"; top-level `safetySettings`, `toolConfig`, `cachedContent` and `labels` are forwarded verbatim — [LiteLLM /generateContent docs](https://docs.litellm.ai/docs/generateContent)
- Google GenAI SDK works by setting `GOOGLE_GEMINI_BASE_URL` to the proxy and using a LiteLLM virtual key as `GEMINI_API_KEY` — [LiteLLM /generateContent docs](https://docs.litellm.ai/docs/generateContent)
- Vertex AI passthrough (`/vertex_ai` → `{location}-aiplatform.googleapis.com`), "native format (no translation)": cost tracking on `/generateContent`, logging and streaming supported; end-user tracking not supported; covers Gemini API, Embeddings, Imagen, batch prediction, tuning and CountTokens; credentials can be mapped per project/region (`use_in_pass_through: true`), default, or client-side — [LiteLLM Vertex passthrough docs](https://docs.litellm.ai/docs/pass_through/vertex_ai)
- Live API: `/vertex_ai/live` WebSocket passthrough (BidiGenerateContent) with automatic cost tracking, and a unified `/realtime` endpoint that speaks the OpenAI Realtime protocol to Gemini Live; multi-region locations supported since v1.106.0 — [Live WebSocket passthrough](https://docs.litellm.ai/docs/pass_through/vertex_ai_live_websocket); [Vertex Gemini Live realtime](https://docs.litellm.ai/docs/providers/vertex_realtime)
- Context caching through the unified (OpenAI-format) endpoint using `cache_control` markers, for both Vertex and AI Studio — [LiteLLM Vertex provider docs](https://docs.litellm.ai/docs/providers/vertex)
- Batch: Vertex `batchPredictionJobs` passthrough with cost tracking; managed batches accept OpenAI format and convert; "Unmanaged Vertex AI Batches" (native JSONL direct to GCS with cost tracking) is an Enterprise feature — [Vertex batch passthrough](https://docs.litellm.ai/docs/vertex_batch_passthrough); [Unmanaged Vertex batches](https://docs.litellm.ai/docs/proxy/unmanaged_vertex_batches)
- Auth: `vertex_credentials` (service-account JSON path or env reference) per deployment, or Google Application Default Credentials (`gcloud auth application-default login` / `GOOGLE_APPLICATION_CREDENTIALS`); "LiteLLM uses your Google Cloud credentials (OAuth2 Bearer token), not an API key" for Vertex — [Vertex Gemini Live realtime](https://docs.litellm.ai/docs/providers/vertex_realtime); [Vertex passthrough docs](https://docs.litellm.ai/docs/pass_through/vertex_ai)
- Official Terraform module for GCP (gateway/backend/UI split, managed Postgres and Redis, keys in Secret Manager) — [GitHub README](https://github.com/BerriAI/litellm)
- Google secret stores (Google KMS, Google Secret Manager) as LiteLLM secret managers are Enterprise features — [LiteLLM Enterprise docs](https://docs.litellm.ai/docs/enterprise)

**Bifrost**
- Google GenAI SDK drop-in at `/genai` (set `HttpOptions(base_url=".../genai")`); "protocol adaptation" with request transformation and response normalisation so governance, load balancing and caching apply; docs mention dynamic thinking budget — [Bifrost GenAI SDK integration](https://docs.getbifrost.ai/integrations/genai-sdk)
- Virtual keys can be presented in the `x-goog-api-key` header (Gemini style) as well as OpenAI/Anthropic-style headers — [Bifrost virtual keys](https://docs.getbifrost.ai/features/governance/virtual-keys)
- Vertex provider: Gemini, Anthropic and third-party models; `vertex_key_config` with `project_id`, `region` (regional or `global`), `auth_credentials` (service-account JSON) — [Bifrost Vertex provider docs](https://docs.getbifrost.ai/providers/supported-providers/vertex)
- "GKE Workload Identity / ADC: When auth_credentials is omitted, Bifrost calls google.FindDefaultCredentials - which resolves to GKE Workload Identity, GCE metadata server, or gcloud auth application-default login"; also AWS→GCP Workload Identity Federation — [Bifrost provider config](https://docs.getbifrost.ai/deployment-guides/config-json/providers)
- Gemini Live on Vertex is served both as OpenAI Realtime (`/v1/realtime?model=vertex/...`) and natively; TTS works on OpenAI-compatible and GenAI routes — [Bifrost Vertex provider docs](https://docs.getbifrost.ai/providers/supported-providers/vertex)
- Enterprise guardrails include Google Model Armor — [Bifrost overview](https://docs.getbifrost.ai/overview)

**Portkey**
- Vertex AI integration authenticates via uploaded service-account JSON (recommended) or project ID + region with a per-request OAuth2 token; region accepts regional, multi-regional (`us`, `eu`) or `global` — [Portkey Vertex AI docs](https://portkey.ai/docs/integrations/llms/vertex-ai); [Portkey AI gateway Vertex docs](https://portkey.ai/docs/aigw/integrations/llms/vertex-ai)
- Explicit context caching by proxying the Vertex `cachedContents` endpoint through the gateway with a custom-host header — [Portkey AI gateway Vertex docs](https://portkey.ai/docs/aigw/integrations/llms/vertex-ai)

**TensorZero and others**
- TensorZero natively supports "GCP Vertex AI Gemini", "GCP Vertex AI Anthropic" and "Google AI Studio (Gemini API)" providers; features listed include tool use, structured outputs, batch, embeddings, multimodal and caching — [TensorZero gateway docs](https://github.com/tensorzero/tensorzero/blob/main/docs/gateway/index.mdx); [GitHub README](https://github.com/tensorzero/tensorzero)
- In a Nov 2026 third-party benchmark TensorZero passed only 2 of 6 API variants (OpenAI chat stream/non-stream; Responses and Anthropic Messages variants failed), indicating a narrower client-facing API surface — [ENTERPILOT benchmark summary](https://github.com/ENTERPILOT/ai-gateway-reproducible-benchmark/blob/main/results/20261111-140559/summary.md)
- Cloudflare AI Gateway exposes provider-native endpoints for Google AI Studio (`:generateContent`, `:streamGenerateContent`, `:embedContent`) and Google Vertex AI (bearer token or service-account credentials) — [Cloudflare Unified Billing docs](https://developers.cloudflare.com/ai-gateway/features/unified-billing)
- Vercel AI Gateway client formats are AI SDK, OpenAI Chat Completions, OpenAI Responses and Anthropic Messages (no Gemini-native format listed) — [Vercel AI Gateway docs](https://vercel.com/docs/ai-gateway)
- new-api advertises OpenAI-, Claude- and Gemini-compatible client APIs with Gemini and Vertex AI upstreams — [GitHub QuantumNous/new-api](https://github.com/QuantumNous/new-api)
- The hosted Experiential gateway (Helicone's new owner) advertises native Gemini `generateContent` at `/v1beta` — [Experiential docs (vendor)](https://docs.experientiallabs.ai/kb/compare/helicone)

### Inferences
- LiteLLM on GKE can very likely use Workload Identity by omitting `vertex_credentials` and relying on ADC, since its docs describe ADC as a supported path; however no LiteLLM page retrieved names GKE Workload Identity explicitly, whereas Bifrost's does.
- In LiteLLM, the two Google-native paths have different properties: `/v1beta/...:generateContent` goes through the router (load balancing, fallbacks, key/team attribution), while the raw `/vertex_ai/...` passthrough targets a specific project/region and its docs list only cost tracking, logging and streaming. Teams wanting multi-region balancing for GenAI SDK clients should use the former.
- Grounding (Google Search), thinking configuration, structured output and tool calling are passed natively on the Google-format routes because they are part of the forwarded `GenerateContentRequest`; coverage through OpenAI-format translation depends on each gateway's parameter mapping and needs testing per feature.

### Gaps
- No explicit per-feature matrix was retrieved for grounding with Google Search, thinking/thought signatures, or the Files API for any gateway; these need hands-on verification.
- Whether Bifrost's `/genai` route supports explicit `cachedContents` CRUD and Vertex batch jobs was not confirmed.
- Whether LiteLLM's Rust path handles any Gemini traffic by late 2026 is unconfirmed; the documented December milestone is Anthropic-only.
- Portkey support for GKE Workload Identity (as opposed to service-account JSON) was not found.
- LiteLLM cost-tracking accuracy for Gemini specifics (context-cache discounts, thinking tokens, tiered pricing above 200K tokens, Live audio tokens) was not independently verified.

## Governance: virtual keys, teams/orgs/projects, RBAC, SSO/OIDC/SCIM, budgets, per-team rate limits, cost tracking, audit logs

### Takeaway
LiteLLM's free tier is the most complete for multi-team governance (virtual keys, users, teams, budgets, RPM/TPM, spend tracking, admin UI), with SSO beyond 5 users, SCIM, JWT/OIDC auth, audit logs, org/team admins, secret managers and tag budgets behind the Enterprise licence. Bifrost OSS provides virtual keys with a customer → team → key budget and rate-limit hierarchy but only a single dashboard password; SSO, SCIM, RBAC and audit logs are Enterprise. Portkey's OSS gateway has essentially no governance layer.

### Cited Findings

**LiteLLM**
- Free (MIT): virtual keys, users and teams, budgets and rate limits, spend tracking by key/user/team/org, admin UI, LLM fallbacks, request/response logging, Prometheus metrics — [litellm.ai/pricing](https://www.litellm.ai/pricing); [LiteLLM Enterprise docs tier diagram](https://docs.litellm.ai/docs/enterprise)
- Enterprise-only: SSO for the Admin UI beyond 5 users ("SSO is free for up to 5 users"), SCIM, JWT-based auth, audit logs with retention, RBAC with organisations/org and team admins, public/private route controls, IP allowlists, key rotation, secret managers (AWS, Azure, Google KMS/Secret Manager, HashiCorp Vault, CyberArk), projects, tag-based budgets, model-specific budgets per key, temporary budget increases, soft-budget email alerts, spend reports, team-based logging and per-team logging opt-out, log export to GCS/Azure Blob, guardrails per key/team, enforced required params, max request size limits — [LiteLLM Enterprise docs](https://docs.litellm.ai/docs/enterprise)
- CONFLICT on RBAC: Geekflare lists "Roles and permissions: Free edition" while noting "org and team admin roles" need Enterprise — [Geekflare](https://geekflare.com/open-source/litellm/); the vendor's pricing table lists "RBAC · org & team admins" under Enterprise — [litellm.ai/pricing](https://www.litellm.ai/pricing)
- Rate limits: key, team, user and end-user TPM/RPM and max parallel requests; without Redis they are per worker ("a limit of 100 requests per minute across 4 workers really lets through 400"); key/team limiter uses atomic Lua scripts in Redis — [What needs Redis](https://docs.litellm.ai/docs/proxy/redis_requirements); [Shared state](https://docs.litellm.ai/docs/router/learn/shared_state)
- Budgets: without Redis, concurrent requests on different workers "can overshoot a hard budget before the database catches up" — [What needs Redis](https://docs.litellm.ai/docs/proxy/redis_requirements)
- Audit logs are on by default once licensed — [Enterprise quickstart](https://docs.litellm.ai/docs/learn/enterprise_quickstart)
- Workloads can authenticate with IdP-issued JWTs mapped to users/teams instead of long-lived virtual keys (Enterprise) — [Enterprise quickstart](https://docs.litellm.ai/docs/learn/enterprise_quickstart)
- Cost data: per-request cost returned in response headers; pricing map file `model_prices_and_context_window.json` in the repo — [Geekflare](https://geekflare.com/open-source/litellm/); [GitHub README file list](https://github.com/berriai/litellm)

**Bifrost**
- OSS hierarchy: Customer → Team → Virtual Key → Provider Config, each with independent budgets; rate limits (requests and tokens per window) at provider-config, virtual-key, team and customer levels; budget overrides; calendar-aligned resets; model/provider filtering per key — [Bifrost budget and limits](https://docs.getbifrost.ai/features/governance/budget-and-limits); [Bifrost virtual keys](https://docs.getbifrost.ai/features/governance/virtual-keys)
- Note: budget is checked before the request and updated after, so the request that crosses the limit completes and the next is blocked — [Bifrost budget and limits](https://docs.getbifrost.ai/features/governance/budget-and-limits)
- OSS admin access is "One dashboard password"; "SSO over OIDC, SCIM provisioning, RBAC" are Enterprise; so are business units, projects, access profiles, user-level attribution, data access control and signed audit logs — [LLM Ops Guide](https://llmopsguide.com/articles/bifrost-ai-gateway); [Bifrost Enterprise overview](https://docs.getbifrost.ai/enterprise/overview)
- Governance can be declared in Helm values / `config.json` (budgets, rate limits, customers, teams, virtual keys) and is seeded into the database at startup (GitOps-friendly) — [Bifrost Helm governance](https://docs.getbifrost.ai/deployment-guides/helm/governance)
- The docs acknowledge the split candidly: "that is part of how we draw the OSS vs Enterprise line" — [Bifrost budget and limits](https://docs.getbifrost.ai/features/governance/budget-and-limits)

**Portkey**
- OSS README does not describe budgets counting spend on your own keys — [INFRO (competitor)](https://infro.io/blog/best-ai-gateways-2026)
- Hosted Production plan includes RBAC and service-account API keys; SSO, org management, granular budgets/rate limits and private deployment are Enterprise — [portkey.ai/pricing](https://portkey.ai/pricing); [AI.info](https://ai.info/tools/portkey-ai-gateway)
- On-prem Enterprise Gateway features: SSO, SCIM, AWS KMS, RBAC, JWT, audit logs, multi-workspace — [GatewayScore](https://gatewayscore.com/providers/portkey)

**TensorZero and others**
- TensorZero: usage/cost tracking, custom rate limits "with granular scopes (e.g. tags)", and gateway auth so clients do not hold provider keys; no SSO/RBAC/teams described in the README — [GitHub tensorzero/tensorzero](https://github.com/tensorzero/tensorzero)
- Vercel: budgets per team/project/API key/member cover system-credential spend only; "BYOK spend isn't counted in budgets"; budgets are soft caps — [INFRO (competitor)](https://infro.io/blog/openrouter-alternatives-2026); [Vercel docs](https://vercel.com/docs/ai-gateway)
- Cloudflare: spend limits apply to Unified Billing and BYOK requests for priced models, return 429 when exceeded, and are "eventually consistent"; cost tracking is a best-effort estimate — [INFRO (competitor)](https://infro.io/blog/openrouter-alternatives-2026); [INFRO best gateways](https://infro.io/blog/best-ai-gateways-2026)
- OpenRouter: SSO/SAML, SCIM and SLAs on Enterprise; up to 1,000 workspaces and EU/US in-region routing on Business — [Experiential Labs (competitor)](https://www.experientiallabs.ai/blog/openrouter-vs-litellm); [Metarix](https://metarix.io/ai-gateways-compared)
- TrueFoundry: SSO and custom roles from Pro; audit logs, external IdP mapping, VPC/on-prem only on Enterprise — [TrueFoundry pricing](https://www.truefoundry.com/pricing)

### Inferences
- If SSO for more than five admin-UI users, SCIM or audit logs are hard requirements, no actively maintained LLM-native gateway provides them in its open-source build: LiteLLM, Bifrost and Portkey all gate them commercially. A fully-OSS deployment would need to put the admin UI behind an identity-aware proxy (e.g. IAP/oauth2-proxy) and accept no in-product per-user RBAC or audit trail.
- For per-team RPM/TPM and budgets with zero licence cost, LiteLLM OSS is the stronger fit (teams/users are first-class and limits are Redis-coordinated across replicas); Bifrost OSS has the hierarchy but lacks shared state across replicas (see scaling section).

### Gaps
- No independent audit of cost-tracking accuracy for any gateway was found; Cloudflare self-describes as best-effort.
- Exact scope of free RBAC roles in LiteLLM OSS (which roles exist without a licence) is not settled by the sources.
- Whether the Portkey Gateway 2.0 open-source branch includes virtual keys and budgets in a usable, released form is unverified.

## Observability: OpenTelemetry, Prometheus, logging integrations, request/response logging and PII controls

### Takeaway
LiteLLM and Bifrost both ship Prometheus metrics and OpenTelemetry export in their free builds; LiteLLM has the broadest set of logging callbacks (Langfuse, Datadog, OTel, LangSmith, Arize, MLflow, S3/GCS). Portkey's logs, traces and analytics live in its hosted/enterprise platform, not the OSS gateway. Per-team log routing and log redaction controls tend to be enterprise-tier.

### Cited Findings
- LiteLLM integrations: Langfuse, Datadog, Grafana Cloud, OpenTelemetry, LangSmith, Arize/Phoenix, Helicone, MLflow, W&B, PostHog; Prometheus, PagerDuty, Slack/Teams alerting, Pyroscope profiling — [LiteLLM integrations](https://docs.litellm.ai/docs/integrations)
- LiteLLM OSS tier lists "Request/response logging" and "Prometheus metrics" — [litellm.ai/pricing](https://www.litellm.ai/pricing)
- LiteLLM Enterprise: team-based logging (each team's logs to its own Langfuse project), disable logging per team, log export to GCS/Azure Blob — [LiteLLM Enterprise docs](https://docs.litellm.ai/docs/enterprise)
- LiteLLM stores per-request rows in `LiteLLM_SpendLogs`; prompt storage in spend logs (`store_prompts_in_spend_logs`) is opt-in and increases memory use; spend logs can be disabled (`disable_spend_logs`) with cost data kept in logging integrations — [LiteLLM DB sizing](https://docs.litellm.ai/docs/proxy/db_sizing)
- LiteLLM PII: Presidio PII masking and custom guardrails are free; "some integrations need Enterprise" — [Geekflare](https://geekflare.com/open-source/litellm/); secret detection and PII masking listed as guardrail providers — [LiteLLM integrations](https://docs.litellm.ai/docs/integrations)
- Bifrost OSS: native Prometheus metrics (scrape or Push Gateway), OTLP export (Grafana, New Relic, Honeycomb), built-in log store and UI; Helm chart 2.1.49 adds an optional Prometheus Operator ServiceMonitor — [Bifrost overview](https://docs.getbifrost.ai/overview); [Bifrost Helm README (dev)](https://github.com/maximhq/bifrost/blob/dev/helm-charts/bifrost/README.md)
- Bifrost OTel spans follow `gen_ai.*` conventions, include full input/output content by default, with profile-level `disable_content_logging`, per-virtual-key content suppression and `excluded_attributes`; A2A operations are exported as spans too; guardrail-based trace redaction is Enterprise — [Bifrost OTel docs](https://docs.getbifrost.ai/features/observability/otel)
- Bifrost Enterprise only: Datadog, Kafka, BigQuery, Pub/Sub, Splunk connectors; log export to S3/GCS/BigQuery; signed audit logs — [LLM Ops Guide](https://llmopsguide.com/articles/bifrost-ai-gateway); [Bifrost Enterprise overview](https://docs.getbifrost.ai/enterprise/overview)
- Portkey: "OpenTelemetry-compliant" logs, traces, analytics, feedback and metadata filters in the platform — [Portkey feature overview](https://docs.portkey.ai/docs/introduction/feature-overview); observability and logging are part of the hosted platform rather than the OSS gateway — [INFRO (competitor)](https://infro.io/blog/openrouter-alternatives-2026); option to disable storage of request/response bodies; PII anonymiser on higher plans — [Portkey docs home](https://docs.portkey.ai/); [portkey.ai/pricing](https://portkey.ai/pricing)
- TensorZero: stores structured inferences and feedback in your own Postgres or ClickHouse; observability is optional and disabled if neither DB is configured; pseudonymous usage analytics can be disabled with `TENSORZERO_DISABLE_PSEUDONYMOUS_USAGE_ANALYTICS=1` — [TensorZero gateway deployment docs](https://github.com/tensorzero/tensorzero/blob/main/docs/deployment/tensorzero-gateway.mdx)
- MLflow AI Gateway records every request as an MLflow trace with volume, latency percentiles, tokens and cost dashboards (vendor) — [mlflow.org](https://mlflow.org/genai/ai-gateway)
- Cloudflare: analytics, logs, Logpush export, free DLP scanning (two profiles without Zero Trust); OpenRouter "Broadcast" sends traces to Langfuse, Datadog, OTel collector, S3, webhooks; Vercel request logs plus paid OTel Trace Drains — [Metarix](https://metarix.io/ai-gateways-compared); [Cloudflare pricing](https://developers.cloudflare.com/ai-gateway/pricing)

### Inferences
- A self-hosted LiteLLM or Bifrost can feed an existing Prometheus/Grafana and OTel collector on GKE without licences; LiteLLM plus self-hosted Langfuse is a commonly described pairing (Langfuse itself was acquired by ClickHouse in January 2026 per [Ragmux](https://ragmux.com/learn/self-hosted-ai-gateway-comparison)).
- Bifrost exports prompt/response content in spans by default, so content logging must be switched off deliberately if prompts are sensitive.

### Gaps
- No source retrieved enumerating LiteLLM's Prometheus metric names or cardinality behaviour at scale.
- Whether LiteLLM's Rust path supports all logging callbacks is explicitly incomplete ("Every enabled callback must be supported" for the fast path) — only S3 logs and spend logging are named — [Rust gateway docs](https://docs.litellm.ai/docs/proxy/rust_gateway).

## Extras: caching (exact/semantic), guardrails, prompt management, MCP gateway, A2A/agent support

### Takeaway
By late 2026 LiteLLM and Bifrost both position themselves as combined LLM + MCP + A2A agent gateways, and both ship an MCP gateway in the open-source image (independently tested). Semantic caching is free in both; guardrails are free-but-limited in LiteLLM and Enterprise-only in Bifrost. Portkey leads on guardrail breadth and prompt management but mostly in its hosted/enterprise product.

### Cited Findings
- LiteLLM: one control plane for LLMs (`model_list`), MCP servers (`mcp_servers`) and A2A agents (A2A routes), sharing auth, rate limiting and the usage dashboard; per-key and per-team MCP tool permissions; MCP guardrails (`pre_mcp_call`, `during_mcp_call`, `post_mcp_call`) including PII masking of tool results — [LiteLLM MCP deployment guide](https://docs.litellm.ai/docs/mcp_deployment); [LiteLLM MCP guardrails](https://docs.litellm.ai/docs/mcp_guardrail); [LiteLLM docs home](https://docs.litellm.ai/)
- LiteLLM MCP default worth noting: registered MCP servers default to `available_on_public_internet: true` and "By default all authenticated callers can call all MCP tools" — [LiteLLM MCP deployment guide](https://docs.litellm.ai/docs/mcp_deployment)
- LiteLLM caching: exact and semantic, with Redis, Qdrant, Valkey, S3 or GCS backends; "Semantic caching needs Redis outright" — [Geekflare](https://geekflare.com/open-source/litellm/); [What needs Redis](https://docs.litellm.ai/docs/proxy/redis_requirements)
- LiteLLM guardrail providers: Lakera, Azure Content Safety, Bedrock Guardrails, OpenAI Moderation, secret detection, PII masking; "Guardrails per key/team" is Enterprise — [LiteLLM integrations](https://docs.litellm.ai/docs/integrations); [LiteLLM Enterprise docs](https://docs.litellm.ai/docs/enterprise)
- LiteLLM add-ons: Auto Router (cost-based model selection, "add-on"), AI Hub (Enterprise), and "LiteLLM Lens" agent-trace product in early access from 1 Oct 2026 — [LiteLLM docs home](https://docs.litellm.ai/); [litellm.ai/about](https://www.litellm.ai/about)
- Bifrost OSS: semantic caching; MCP gateway acting as both MCP client and server, with agent mode, "Code Mode", tool hosting, per-virtual-key tool filtering and five MCP auth types including per-user OAuth; custom plugins in Go or WASM — [Bifrost overview](https://docs.getbifrost.ai/overview); [vdf.ai](https://vdf.ai/blog/litellm-alternatives/)
- Bifrost Agent Gateway for A2A agents: available in OSS with access by virtual key; Enterprise adds access profiles, projects and user attribution; MCP token exchange with your IdP and "Virtual MCPs" are Enterprise — [LLM Ops Guide](https://llmopsguide.com/articles/bifrost-ai-gateway); [Bifrost Enterprise overview](https://docs.getbifrost.ai/enterprise/overview)
- CONFLICT on Bifrost MCP in OSS: an Aug 2026 wiki entry and the GitHub README's enterprise paragraph list "MCP gateway" among paid capabilities — [druce.ai](https://druce.ai/governance/wiki/vendors/bifrost); [GitHub README](https://github.com/maximhq/bifrost); an independent hands-on test in Nov 2026 found "MCP gateway in the open source image: Yes, tested" for both Bifrost and LiteLLM — [ComputingForGeeks](https://computingforgeeks.com/litellm-vs-bifrost/)
- Bifrost guardrails (AWS Bedrock Guardrails, Azure Content Safety, Google Model Armor, Patronus AI) are Enterprise — [Bifrost overview](https://docs.getbifrost.ai/overview)
- Bifrost vendor claim: MCP Code Mode cut a 508-tool run from $377 to $29 (vendor) — [getmaxim.ai/llm-info](https://www.getmaxim.ai/llm-info)
- Portkey: simple and semantic caching, 50+ guardrails (deterministic, LLM-based, partner, bring-your-own), prompt library with templates/partials/versioning, agent-framework integrations — [Portkey feature overview](https://docs.portkey.ai/docs/introduction/feature-overview); OSS build includes simple caching and 40+ guardrails, with semantic caching in hosted/enterprise — [vdf.ai](https://vdf.ai/blog/litellm-alternatives/)
- Portkey MCP Gateway: OAuth 2.1/API-token/header auth, central registry, RBAC per org/workspace/team/user, audit of tool invocations; "Self-host, deploy to your cloud, or run fully managed" (vendor) — [Portkey MCP Gateway](https://portkey.ai/features/mcp)
- TensorZero: prompt templates and schemas, inference caching, evaluations, experimentation (A/B), optimisation workflows — [GitHub tensorzero/tensorzero](https://github.com/tensorzero/tensorzero)
- TrueFoundry: MCP gateway, virtual MCP servers, agent registry, skills registry, prompt management — [TrueFoundry docs](https://www.truefoundry.com/docs/ai-gateway)
- Vercel offers provider prompt caching (`caching: 'auto'`) but not full-response caching; Cloudflare offers response caching as a core free feature — [Vercel docs](https://vercel.com/docs/ai-gateway); [Cloudflare pricing](https://developers.cloudflare.com/ai-gateway/pricing)

### Inferences
- MCP and A2A governance have become table stakes for this category in 2026; a gateway chosen now will likely also become the MCP control point, which raises the security stakes of the gateway's own defaults (see LiteLLM and Bifrost default-open settings).
- Prompt management is strongest in Portkey (hosted) and TensorZero; LiteLLM and Bifrost treat it as secondary.

### Gaps
- No retrieved documentation on LiteLLM prompt-management features or on semantic-cache quality/false-hit rates for any gateway.
- A2A protocol version support and maturity were not assessed for either LiteLLM or Bifrost.

## State and scaling: datastores, HA, Helm charts, scaling limits, published benchmarks and their credibility

### Takeaway
LiteLLM needs Postgres plus Redis (7+) for any multi-replica deployment and scales horizontally, but its Python proxy is heavy: independent tests put it at roughly 100–200 requests/s per 2–3 vCPUs with 10–55 ms added latency and 1.5–2 GB RAM, versus roughly 1,500–2,100 req/s and 2–4 ms for Bifrost on the same hardware. Bifrost OSS, however, has no shared state between replicas (clustering is Enterprise). Vendor headline numbers (Bifrost "11 µs", LiteLLM Rust "0.66 ms p99") are narrow micro-benchmarks and have been publicly disputed.

### Cited Findings

**LiteLLM state/HA**
- Postgres holds admin UI data, virtual keys, MCP/agent registries and budget tracking; Redis 7.0+ is needed "when you run more than one instance or more than one worker"; `LITELLM_SALT_KEY` must be set before adding the first model and never changed — [Enterprise quickstart](https://docs.litellm.ai/docs/learn/enterprise_quickstart)
- Deployment assets: official Helm chart, Terraform modules for AWS and GCP (componentised gateway/backend/UI services, managed Postgres writer+reader, Redis, migration job running `prisma migrate deploy`), Docker images including non-root variants — [GitHub README](https://github.com/BerriAI/litellm); [litellm.ai (vendor)](https://www.litellm.ai/)
- DB sizing guidance (planning estimates): up to 1K RPS ≈ 4 vCPU/16 GiB Postgres; 1K–5K ≈ 8 vCPU/32 GiB; 5K–10K ≈ 16 vCPU/64 GiB; batched spend writes and a Redis transaction buffer recommended above ~1K RPS; 10K logged RPS ≈ 0.86–1.73 TB of log data/day at 1–2 KB per request — [LiteLLM DB sizing](https://docs.litellm.ai/docs/proxy/db_sizing)
- Vendor benchmark: 3,000 RPS with 100% HTTP 200, gateway latency p50 30.6 ms / p95 54.0 ms / p99 91.6 ms, using 33 gateway pods (4 workers, 4 vCPU, 16 GiB each), in-process mock model, Postgres and Redis, budgets and spend tracking on, 50K–100K-token prompts — [LiteLLM benchmarks](https://docs.litellm.ai/docs/benchmarks)
- README still claims "8ms P95 latency at 1k RPS" (vendor) — [GitHub README](https://github.com/BerriAI/litellm)
- Production guide asks for 1 vCPU and 4 GB RAM per proxy worker; measured idle ~642 MB (proxy + Postgres), +18 ms per request against a mock, 55 req/s with 32 clients on one worker (v1.106.2) — [Geekflare](https://geekflare.com/open-source/litellm/)

**Independent and third-party LiteLLM measurements**
- ComputingForGeeks (independent, Nov 2026; LiteLLM v1.106.6 with 3 workers, Postgres, Redis vs Bifrost v2.4.0, each pinned to 3 cores): added p50 at 100 req/s +2.4 ms Bifrost vs +30.5 to +54.9 ms LiteLLM; peak served throughput with logging 1,540 vs 110 req/s; idle memory 319 MB vs 2.1 GB; fresh start 12.7–20.9 s vs 44.7–112.8 s; image 412 MB vs 1.72 GB; streaming TTFT through Ollama 274 ms vs 290 ms (direct 254 ms) — [ComputingForGeeks](https://computingforgeeks.com/litellm-vs-bifrost/)
- ENTERPILOT reproducible benchmark (authored by the vendor of GoModel, a competing gateway; scripts and raw results public; AWS c7i.large 2 vCPU; 11 Nov 2026 run): p50/p99 ms and peak req/s — GoModel 1.98/5.81/5,171; Bifrost 2.5.1 4.08/19.42/2,136; Portkey 1.15.2 8.86/27.22/1,030; LiteLLM 1.109.0 (2 workers) 51.95/68.47/192; peak RAM 76 MB / 374 MB / 132 MB / 1,785 MB; TensorZero 2026.6.0 reached 4,878 req/s only at concurrency 256 with ~50 ms non-streaming p50 — [ENTERPILOT benchmark](https://github.com/ENTERPILOT/ai-gateway-reproducible-benchmark); [11 Nov summary](https://github.com/ENTERPILOT/ai-gateway-reproducible-benchmark/blob/main/results/20261111-140559/summary.md)
- Big Iron (independent, single worker, Debian VM, with Postgres): LiteLLM p50 added latency ~9–16 ms and 66–122 req/s across versions 1.80.17–1.95.0; "a database cuts throughput by roughly a fifth to a half on the same version" because of spend-log writes — [Big Iron](https://www.bigiron.cc/guides/llm-gateway-upgrade-regressions-pin-benchmark-then-upgrade)
- SitePoint (Nov 2026): 1,000 simultaneous streaming calls at a 2-CPU gateway — as shipped LiteLLM completed 403 (Docker's 1,024 open-file default plus a cold key cache causing a burst of DB lookups that hit a 10-second deadline); after raising ulimits and using 2 workers, LiteLLM completed 250/250 but 380/500 (120 × 503) at 500 concurrent streams — [SitePoint](https://www.sitepoint.com/what-breaks-when-a-self-hosted-llm-gateway-hits-1-000-concurrent-streams/)
- Production incident log (Office Claws, Oct 2026): a moving image tag pulled a heavier build and OOM-looped; LiteLLM's Prisma migrations dropped another application's tables in a shared Postgres database (fix: dedicated database); recommendation to pin by digest — [Office Claws](https://officeclaws.com/en/blog/llm-gateway-production-incidents)

**LiteLLM Rust claims and critique**
- Vendor claims: Rust gateway 0.66 ms p99 added latency, ~22 MB memory, 2,800+ req/s at ~21% CPU vs Portkey 2.29 ms and Bifrost 4.54 ms (forwarding-only test, no logging, spend tracking or persistence) — [litellm.ai](https://www.litellm.ai/); [Rust gateway docs](https://docs.litellm.ai/docs/proxy/rust_gateway)
- Vendor "Better Benchmarks" (13 Nov 2026) at 50 req/s with full features (1,000 virtual keys, budgets, RPM/TPM, spend logs, Prometheus, S3 logs): median added latency Rust 0.9 ms, Bifrost 1.2 ms, Portkey 2.1 ms (no features), LiteLLM Python 79.3 ms; p99 1.8 / 4.2 / 5.3 / 1,587.8 ms; Python "was overloaded and served only 78.9% of requests at 75 rps and 29.3% at 100 rps" (4 cores, 16 GiB per pod) — [Rust migration tracker](https://docs.litellm.ai/rust-migration); [Better Benchmarks blog](https://docs.litellm.ai/blog/better-benchmarks)
- Critique (The Frontier Wire, 3–5 Nov 2026, no new tests run): LiteLLM's own data show "a latency and throughput near-tie" between LiteLLM Rust and Bifrost; the "7x" claim rests on a 4.54 ms figure that "appears in no row of LiteLLM's own sweep"; the 9x memory figure is the widest of several pairs and is peak RSS mislabelled "memory at rest"; the same data show the Python proxy adding 546 ms p99 at concurrency 64 and reaching ~180 RPS — [The Frontier Wire](https://thefrontierwire.com/articles/litellm-rust-benchmark-checked/)

**Bifrost state/HA and benchmarks**
- Official Helm chart (v2.1.48/2.1.49, on Artifact Hub); minimal install is a StatefulSet with a 10Gi PVC for SQLite; values examples include `production-ha.yaml` and `external-postgres.yaml`; `image.tag` must be set explicitly; Kubernetes 1.19+ — [Bifrost Helm quick start](https://docs.getbifrost.ai/deployment-guides/helm); [Helm README](https://github.com/maximhq/bifrost/blob/main/helm-charts/bifrost/README.md)
- OSS multi-node limitation: "Several nodes with shared state: No. Nodes share a read-only config.json"; Enterprise provides peer-to-peer gossip clustering; config/log DB is SQLite or PostgreSQL in OSS, PostgreSQL only in Enterprise — [LLM Ops Guide](https://llmopsguide.com/articles/bifrost-ai-gateway)
- Vendor benchmark: 11 µs overhead per request at 5,000 RPS on a t3.xlarge (59 µs on t3.medium), 100% success, mocked OpenAI upstream; the same page shows separate JSON marshaling (26.8 µs) and response parsing (2.11 ms) costs and peak memory of 3,340 MB — [Bifrost benchmarking docs](https://docs.getbifrost.ai/benchmarking/getting-started)
- Independent reading of that claim: "The 11-microsecond figure excludes JSON marshaling and the provider call and was measured against a mock, so it describes the gateway's internal work, not end-to-end latency" — [LLM Ops Guide](https://llmopsguide.com/articles/bifrost-ai-gateway); the repo description now says "under 200µs of overhead at 5k RPS" — [GitHub maximhq/bifrost](https://github.com/maximhq/bifrost)
- Vendor comparison vs LiteLLM (500 concurrent users, t3.medium): 424 vs 44.84 req/s, p99 1.68 s vs 90.72 s (vendor) — [getmaxim.ai/llm-info](https://www.getmaxim.ai/llm-info)
- Bifrost cold start is slow for a Go binary (12.7–20.9 s; mostly config-store and log-store migrations) — [ComputingForGeeks](https://computingforgeeks.com/litellm-vs-bifrost/)

**Portkey, TensorZero**
- Portkey OSS gateway is a stateless Node process (no database); enterprise data plane adds Redis cache and a log store, deployed with Helm on Kubernetes 1.24+ — [GatewayScore](https://gatewayscore.com/providers/portkey); [Portkey enterprise architecture](https://portkey.ai/docs/product/enterprise-offering/private-cloud-deployments)
- TensorZero: single Rust container configured by TOML files (glob patterns supported); observability optional via Postgres or ClickHouse ("We recommend using ClickHouse if you're handling >100 inferences per second"); sharded self-hosted ClickHouse not supported; vendor claim "<1ms p99 latency overhead at 10k+ QPS" — [TensorZero gateway deployment](https://github.com/tensorzero/tensorzero/blob/main/docs/deployment/tensorzero-gateway.mdx); [ClickHouse deployment doc](https://github.com/tensorzero/tensorzero/blob/main/docs/deployment/clickhouse.mdx); [GitHub README](https://github.com/tensorzero/tensorzero)

### Inferences
- Gateway overhead of tens of milliseconds is small relative to Gemini response times, so LiteLLM's Python latency matters less than its throughput-per-core and memory: at ~100–200 req/s per 2–3 vCPU, a few thousand RPS means tens of pods (the vendor's own 3,000 RPS run used 33 pods × 4 vCPU), plus a sizeable Postgres. This is workable on GKE with HPA but is a real cost line.
- Bifrost OSS can be run as multiple replicas against Postgres, but without clustering in-memory counters (rate limits, budgets, key health) are not coordinated, so per-team RPM/TPM limits would be per-replica approximations. This materially weakens OSS Bifrost for HA governance and pushes HA users towards the Enterprise build.
- No benchmark found is fully neutral: Bifrost's and LiteLLM's are vendor-run, ENTERPILOT's is run by a competitor (though reproducible), and only ComputingForGeeks, Geekflare, Big Iron and SitePoint are unaffiliated; all use mock or local upstreams, not real Gemini traffic.
- LiteLLM's Rust path could change the performance picture in 2027, but as of December 2026 it does not cover Gemini routes or non-default routing strategies.

### Gaps
- No public report found of a named company running any of these gateways at >10K RPS on GKE specifically.
- No evidence retrieved on how Bifrost OSS behaves with several replicas sharing one Postgres (e.g. budget accuracy), beyond the "no shared state" statement.
- No TensorZero or Portkey Helm chart details were retrieved (TensorZero's repo contains `artifacthub-repo.yml`, suggesting a chart exists, but this was not verified).
- Long-run stability data (memory growth over days) for LiteLLM in 2026 versions was not found.

## Licensing and lock-in risk: licence types, licence changes and acquisitions in 2025–2026

### Takeaway
The category consolidated sharply in 2026 (Portkey → Palo Alto Networks, Helicone → Mintlify → Experiential Labs, OpenRouter → Stripe, Langfuse → ClickHouse), and the only observed relicensing was Helicone's AI Gateway moving from Apache-2.0 to GPL-3.0. LiteLLM (MIT + commercial folder) and Bifrost (Apache-2.0 + separate enterprise build) remain independent, VC-backed open-core projects; both are single-vendor, so relicensing or feature-gating risk is governance risk, not legal risk today.

### Cited Findings
- Licence summary: LiteLLM MIT outside `enterprise/`; Bifrost Apache-2.0; Portkey gateway MIT; Kong core Apache-2.0 — [AI Tools Bakery, Oct 2026](https://aitoolsbakery.com/blog/best-ai-llm-gateways/)
- Bifrost Enterprise "is a separate commercial build on top of that core", distributed as dedicated images from a private registry — [LLM Ops Guide](https://llmopsguide.com/articles/bifrost-ai-gateway); [Bifrost Helm quick start](https://docs.getbifrost.ai/deployment-guides/helm); vendor states Enterprise is "a strict superset of the open-source gateway" with the same `config.json` schema — [Bifrost Enterprise overview](https://docs.getbifrost.ai/enterprise/overview)
- LiteLLM Enterprise is the same image unlocked by a licence key — [LiteLLM version support](https://docs.litellm.ai/docs/enterprise/version_support)
- Portkey OSS repo "showed no change of license on 2026-10-13" (still MIT) — [INFRO (competitor)](https://infro.io/blog/openrouter-alternatives-2026); Palo Alto "said it will continue to support existing and new Portkey customers, and the commercial Enterprise Gateway is still shipping" — [GatewayScore](https://gatewayscore.com/providers/portkey)
- Portkey enterprise hybrid model keeps the control plane in the vendor's cloud — [Portkey enterprise architecture](https://portkey.ai/docs/product/enterprise-offering/private-cloud-deployments)
- Helicone AI Gateway relicensed Apache-2.0 → GPL-3.0 on 21 Nov 2025 with no functional commits since Jul 2025 — [Continuum](https://continuumcode.ai/guides/helicone-review)
- 2026 ownership/status changes list: ClickHouse acquired Langfuse; Mintlify acquired Helicone (now Experiential Labs); Palo Alto closed Portkey; Stripe agreed to acquire OpenRouter; TensorZero repository archived; Envoy AI Gateway became "Agent Router" under the Agentic AI Foundation on 10 Sep 2026 (Apache-2.0 retained, same maintainers) — [INFRO (competitor)](https://infro.io/blog/who-owns-your-ai-gateway-2026)
- new-api is AGPL-3.0 with additional attribution/link-preservation terms and offers a commercial licence for organisations that cannot use AGPL — [GitHub QuantumNous/new-api](https://github.com/QuantumNous/new-api)
- GoModel's vendor openly frames some Pro features as negotiable for open-sourcing — [GoModel licence page](https://gomodel.enterpilot.io/docs/about/license)
- API-level portability: LiteLLM, Bifrost, Portkey, OpenRouter, Cloudflare and Vercel all accept the OpenAI request format, so "switching is mostly a base-URL change" at the client level — [Metarix](https://metarix.io/ai-gateways-compared); Bifrost advertises "automatic migration off LiteLLM" (vendor) — [getmaxim.ai/llm-info](https://www.getmaxim.ai/llm-info)

### Inferences
- Client-side lock-in is low across the category (OpenAI/Anthropic/Gemini wire formats); the real lock-in is in governance state (virtual keys, teams, budgets, spend history in each product's own Postgres schema) and routing config syntax. Exportability of that state should be a selection criterion.
- Open-core boundary drift is the main licence-adjacent risk for both LiteLLM and Bifrost: the features a platform team eventually needs (SSO, audit, HA clustering) are exactly the gated ones. Bifrost gating HA clustering is a more fundamental constraint for a GKE platform than LiteLLM gating SSO/audit.
- Portkey under a network-security vendor is likely to be steered towards Prisma AIRS bundling (NGFW-credit licensing); the stalled OSS releases support treating the MIT gateway as "use as-is, expect to maintain a fork".

### Gaps
- No statement found from BerriAI or Maxim committing to keep current free features free (no licence-stability pledge found).
- Could not verify contractual change-of-control terms for any vendor.

## Security track record: CVEs and supply-chain incidents in 2025–2026 and vendor responses

### Takeaway
LiteLLM has by far the worst 2026 security record in the category: two malicious releases via compromised release pipelines (24 March — PyPI only; 21 October — PyPI and the official Docker images including `latest` and `main-stable`), plus a critical JWT auth bypass, a SQL injection in key verification and an authenticated SSRF/credential-exfiltration flaw. The vendor's disclosures were fast and detailed and it has since added audits, a bug bounty, signed images and keyless signing, but the second incident occurred after the first round of hardening. Bifrost and new-api also had serious advisories in 2026.

### Cited Findings

**LiteLLM — supply chain**
- 24 March 2026: malicious `litellm==1.82.7` and `1.82.8` on PyPI, live ~40 minutes from 10:39 UTC before PyPI quarantine; payload was a credential stealer (env vars, SSH keys, AWS/GCP/Azure credentials, Kubernetes tokens, DB passwords) exfiltrating to `models.litellm.cloud`; 1.82.8 added a `.pth` file; "Customers running the official LiteLLM Proxy Docker image were not impacted" — [LiteLLM security update, March 2026](https://docs.litellm.ai/blog/security-update-march-2026)
- Root cause per vendor: compromised Trivy scanner dependency in CI/CD; contributing factors were a shared CircleCI environment, static release credentials in env vars, and an unpinned Trivy dependency; response was a "CI/CD v2" pipeline with isolated environments and v1.83.0 — [Security townhall updates, 27 Mar 2026](https://docs.litellm.ai/blog/security-townhall-updates)
- 21 October 2026: release pipeline compromised; malicious `litellm==1.107.0` on PyPI live ~2 hours (11:39–13:23 UTC); Docker Hub and GHCR tags `v1.107.0`, `latest`, `main-latest` and `main-stable` pointed to compromised images from 11:46 UTC until ~13:51 (GHCR) / 14:20 (Docker Hub); "compiled malware which steals credentials and loads remote-code execution tools"; "Enterprise Customers running the private enterprise release of LiteLLM were not impacted" — [LiteLLM incident post, 21 Oct 2026](https://docs.litellm.ai/blog/security-incident-oct-21-2026)
- Attack chain per vendor: an admin key for an internal "LiteLLM Agent Platform" deployment was committed to a public repo on 27 May 2026 and never revoked ("human error"); attacker later used stolen GitHub tokens of the owner and two maintainers, overrode branch protection on the release repo, built from a lookalike `Berri-AI/litellm` fork, approved the production gate with a second maintainer's token, then deleted run records and force-pushed history; a community member's issue (#47826) identified the compromise before LiteLLM began incident response at 13:02 UTC — [Attack chain post, 23 Oct 2026](https://docs.litellm.ai/blog/security-incident-oct-21-2026-attack-chain)
- Wiz: ~49,000 downloads of the malicious version per ClickPy; payload used both `.pth` files and `sitecustomize.py` ("first documented case in the wild" of the dual technique), a 16-module stealer targeting browsers, cloud (including GCP service-account keys and ADC) and AI secrets, plus dormant C2; last safe version v1.106.2 — [Wiz blog, 21 Oct 2026](https://www.wiz.io/blog/litellm-compromised-steals-credentials)
- Microsoft: payload ran at Python interpreter start — "An application did not need to import LiteLLM for the payload to run"; notes the gateway position gives access to "model-provider API keys, database connection strings, workload identities, routing configuration, and tenant policy data"; "Removing the package or a release tag is not sufficient recovery" — [Microsoft Security Blog, 23 Oct 2026](https://www.microsoft.com/en-us/security/blog/2026/10/23/inside-the-litellm-1-107-0-supply-chain-compromise-credential-theft-through-python-startup-hooks)
- The compromised v1.107.0 images "carry a valid signature from the previous key"; the cosign key was rotated on 23 Oct 2026; from v1.111.0-dev.3 (15 Nov 2026) images and the Helm chart use keyless cosign signing bound to the release workflow identity and logged in Rekor — [LiteLLM incident post (updates)](https://docs.litellm.ai/blog/security-incident-oct-21-2026); [Docker image security guide](https://docs.litellm.ai/docs/proxy/docker_image_security)
- GHCR images have been cosign-signed since v1.83.0; the vendor recommends pinning by digest and enforcing verification with Sigstore Policy Controller on Kubernetes — [Docker image security guide](https://docs.litellm.ai/docs/proxy/docker_image_security)

**LiteLLM — vulnerabilities (2026)**
- CVE-2026-35030 (Critical): authentication bypass via OIDC userinfo cache collision when `enable_jwt_auth` is on (off by default); CVE-2026-35029 (High): any authenticated user could call `/config/update` (leading to file read, admin takeover or RCE); GHSA-69x8-hrgq-fjj8 (High): unsalted SHA-256/plaintext password storage, hash exposure and pass-the-hash login; all fixed in v1.83.0; vendor engaged Veria Labs for an ongoing audit and launched a bug bounty — [Security hardening post, 3 Apr 2026](https://docs.litellm.ai/blog/security-hardening-april-2026)
- CVE-2026-42208: SQL injection in the proxy's API-key verification path, affecting v1.81.16–v1.83.6, fixed in v1.83.7; CVE-2026-48710 fixed in v1.84.0 with follow-up path-handling hardening backported; CVE-2026-30623 (command injection via Anthropic's MCP SDK) also addressed; 19 security-tagged posts on the vendor blog — [LiteLLM security blog index](https://docs.litellm.ai/blog/tags/security)
- GHSA-3cv6-jpf6-8222 (Moderate, 26 Aug 2026): any authenticated proxy user could redirect an outbound provider call and exfiltrate the operator's upstream provider credentials, and perform SSRF; affected <1.94.0, fixed in 1.96.2 with backports to 1.88.x; workaround `allow_client_side_credentials: false` — [GitHub advisory](https://github.com/BerriAI/litellm/security/advisories/GHSA-3cv6-jpf6-8222)
- LiteLLM now lists a Director of Security among incident-post authors and claims SOC 2 Type II — [Incident post](https://docs.litellm.ai/blog/security-incident-oct-21-2026); [LiteLLM Enterprise docs](https://docs.litellm.ai/docs/enterprise)

**Bifrost**
- GHSA-2qp8-4xgm-fw6g (High, CVSS 8.1, published 23 Sep 2026, no CVE assigned): unauthenticated RCE — with management auth disabled (the default at the time), `POST /api/plugins` accepted a custom plugin from an HTTP URL and loaded it via Go `plugin.Open` on dynamically linked builds; on the default static Docker image the impact is limited to blind SSRF; affected <1.6.3, patched in 2.1.0 — [GitHub advisory](https://github.com/maximhq/bifrost/security/advisories/GHSA-2qp8-4xgm-fw6g)
- Bifrost docs warn that with `enforce_auth_on_inference` off, "a call that sends no credential at all is forwarded without any access check"; new deployments have it on by default, existing ones keep their stored value — [Bifrost virtual keys](https://docs.getbifrost.ai/features/governance/virtual-keys)

**Others**
- new-api: CVE-2026-71479 (Critical, CVSS 9.1) integer overflow in quota billing allowing self-crediting, confirmed exploited in the wild; fix released ~2 hours after the report (v1.0.0-rc.18, 7 Jul 2026) — [GitHub advisory](https://github.com/QuantumNous/new-api/security/advisories/GHSA-8r8v-xf7q-rcpr)
- one-api ships with a default root password that operators must change — [GitHub songquanpeng/one-api](https://github.com/songquanpeng/one-api)
- Helicone: repository commits through Nov 2026 are "mostly security fixes and hardening, synced from a private repo", but published self-host images date from Aug 2025 — [AgentsCamp](https://agentscamp.com/tools/helicone)
- May 2026 "Mini Shai-Hulud" attack compromised `mistralai==2.4.6` on PyPI among 170+ packages; LiteLLM stated it was not impacted because it calls Mistral over HTTP — [LiteLLM security blog index](https://docs.litellm.ai/blog/tags/security)

### Inferences
- An LLM gateway holds every provider credential and (on GKE) a workload identity; the October 2026 LiteLLM incident shows that tracking `latest`/`main-stable` tags of a gateway image is unsafe. Mandatory mitigations for any choice: pin by digest, verify signatures at admission, delay adoption of new releases, restrict egress from gateway pods, and scope the Workload Identity service account narrowly.
- In October 2026 a valid signature from the then-current key was not sufficient protection (the attacker signed through the real pipeline); keyless signing tied to workflow identity narrows but does not eliminate this class of risk if the workflow repo itself is compromised again.
- LiteLLM's high advisory count partly reflects its popularity and bug bounty, but several issues (unsalted password hashes, missing role check on `/config/update`, SQL injection in key verification) indicate historically weak secure-development practice in the proxy; the Rust rewrite and audit may improve this, with no evidence yet.
- Bifrost's smaller advisory count should not be read as stronger security: it is a much younger project with less scrutiny, and its one major advisory stemmed from insecure-by-default management auth.

### Gaps
- No CVEs or advisories were found for the Portkey OSS gateway or TensorZero in 2025–2026; absence of findings may reflect search coverage rather than absence of issues.
- No independent confirmation of the number of organisations actually compromised in either LiteLLM incident; the ~49,000 download figure is from one source (Wiz/ClickPy).
- Did not retrieve LiteLLM's post-October remediation roadmap beyond signing changes (e.g. changes to maintainer token hygiene, release approvals).
- Whether LiteLLM's "private enterprise release" channel (stated as unaffected) is available to all Enterprise licensees, and how it differs from public images, was not documented in sources retrieved.
