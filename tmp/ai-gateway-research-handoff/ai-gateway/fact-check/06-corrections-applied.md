# 06 Corrections applied

Change log for `AI gateway options on GKE.md`, corrected on 2 December 2026 from fact-check files 01 to 05. The untouched original is `fact-check/report-before-fact-check.md`.

Length: 11,696 words before, 14,030 after (`wc -w`), an increase of 20.0%. This is above the 15% target. No confirmed original content was cut to make room; the section "Original text removed" lists the few sentences that were taken out and why.

Row references: 01 uses A, B and M numbers; 02, 03 and 04 use the numbered table rows and the numbered "Missing" items; 05 uses Part A sections, Part B contradiction numbers and Part C numbers. "Partly" means the finding was applied in a shorter form than the reviewer proposed.

## Findings applied

### File 01: Google and Gemini

| Finding | Report section | Before | After |
|---|---|---|---|
| 01 A1 | Lead; Apigee does everything except stay portable; comparison table | AI policies need a Comprehensive environment at $3,431 a month; 10M calls is about $4,400 | Extensible policies run in Intermediate ($1,460) or Comprehensive ($3,431); 10M calls is about $2,460 or $4,430; lead says $30,000 to $53,000 a year |
| 01 A2 | Lead; Shared-fate incidents; failover policy; questions table | Multi-region routing would not have helped on 27 February 2026 | No EU location was listed as affected; an EU pool may be the cheapest first backup where residency allows; a non-Google model remains the backup for platform-wide faults |
| 01 A3 | Gemini "load distribution"; Weeks 0 to 2; Weeks 2 to 5 | Extra projects add no baseline capacity; "organisation-wide pool" | Tier is a per-model prioritised threshold on the global endpoint, not a hard cap; extra projects should add no tier capacity; "organisation's shared thresholds" |
| 01 A4 | Gemini "load distribution"; Questions (evidence paragraph) | 1.8x from a secondary source; Google pages conflict on a ramp limit | 1.8x on Google's price page; no ramp limit since 10 September 2026; caveat deleted |
| 01 A5 | Gemini "load distribution"; phase table; Phase 2 | Flex is about half price; "Priority and Flex tiers" | Flex is Preview and only for Gemini 3.8 Flash and earlier; Gemini 4 uses Off-peak, Deferred or Batch; classes are Priority, Standard, Off-peak or Deferred |
| 01 A6 | Shared-fate incidents | The mid tier matches Claude Sonnet 5.5 at $2/$10 | Neon $3/$15 and Hydrogen $1.50/$7.50 sit either side of Sonnet; Haiku 5.5 is the cost-neutral Flash fallback |
| 01 A7 | Failover policy; Weeks 0 to 2; questions table | From 1 December Google serves retired IDs from replacements | Rerouting since 8 October; `gemini-2.5-pro` served by `gemini-3.8-flash` since 1 December; Vertex 2.5 family retired 20 October with no documented redirect; inventory records exact model IDs |
| 01 A8 (partly) | Gemini "load distribution"; evidence paragraph | Tokens per second per GSU were not retrieved | 260 tokens per second per GSU for Gemini 4 Argon; PT buys priority, not a discount (only the Argon figure is quoted) |
| 01 A9 | Gemini "load distribution"; Weeks 0 to 2 | PT is the only option that isolates you from the shared pool; bound to project, region, model, version | PT is not isolation from platform faults; bound to project, location, model, version; can be re-scoped; orders can take weeks |
| 01 B1 | Lead; Shared-fate incidents | Every Gemini model failed together | Elevated error rates for 1h58m: 429 on pay-as-you-go, 503 on Provisioned Throughput; Global, Montréal, São Paulo and US regions |
| 01 B2 | Shared-fate incidents | 12 June 2025 lasted about three hours | About three hours for the core outage and about 7.5 hours for Model Garden models |
| 01 B3 | Gemini "load distribution" | Regional endpoints cost about 10% more (secondary source) | Every non-global endpoint, `us` and `eu` included, costs 10% more since 1 July 2026 (Google price page) |
| 01 B4 | Four other Google pieces; What to rule out; comparison table | Cannot reach a non-Google model | Routes by model name to Google-hosted endpoints only, Claude and GPT included; no error-triggered failover |
| 01 B5 | Four other Google pieces; What to rule out | Agent Gateway is out of scope for model traffic | Governs agent traffic, agent-to-model calls included, by identity; neither meters nor routes across providers; relevant in phase 4 |
| 01 B6 | Four other Google pieces | Adaptive attacks succeed more than 90% | About 90% against Model Armor and at least 90% against two other detectors |
| 01 M1 | Weeks 5 to 10 | Not mentioned | Migrate team by team, because of per-project acceleration limits |
| 01 M2 | Gemini "load distribution" | Not mentioned | Priority gives 10M or 50M TPM per model at once on global, `us` and `eu` |
| 01 M3 | Gemini "load distribution"; Phase 2 | Not mentioned | Off-peak PayGo and the Deferred tier named, details marked unverified |
| 01 M4 (partly) | Shared-fate incidents; Failover policy | Neon and Hydrogen never named | Both named with prices; `gemini-3.7-flash` retires 28 January 2027 |
| 01 M5 | Shared-fate incidents | Not mentioned | Claude on Vertex runs on fixed per-endpoint quotas that must be sized first |
| 01 M6 | Shared-fate incidents | Flash-to-Sonnet is the only cost comparison | Haiku 5.5 at $0.10/$0.50 added |
| 01 M8 (partly) | Gemini "load distribution" | Not mentioned | Preview models have no published threshold |
| 01 M11 | Four other Google pieces | Not mentioned | Agent Gateway is Preview on GKE, Limited Preview cross-cloud |

### File 02: Kubernetes-native gateways

| Finding | Report section | Before | After |
|---|---|---|---|
| 02 #1 | Lead; LiteLLM's 2026 security record; comparison table; shortlist | No advisories surfaced for Agent Router or agentgateway | Agent Router 24 advisories (5 High); agentgateway 12 (1 High); run only patched releases |
| 02 #2 | Kubernetes-native gateways; shortlist; Weeks 0 to 2; comparison table; questions table | GKE's Gateway API version was not established; a first-week check | GKE manages v1.5.0 at best and reverts hand-applied CRDs; Agent Router v1.2 and v1.3 need v1.6.1; three ways out; gate zero with the `kubectl` check |
| 02 #3 | Kubernetes-native gateways; comparison table; shortlist | agentgateway has per-key USD or token budgets in the open build | No budgets on Kubernetes; standalone binary or paid `EnterpriseAgentgatewayBudget` only |
| 02 #4 | Kubernetes-native gateways | At v1.7.0 since 27 October 2026 | At v1.8.1 since 1 December 2026; v1.8.0 moved to Gateway API v1.7.0 |
| 02 #5 | Lead; Kubernetes-native gateways; shortlist; comparison table; Phase 2 | No enterprise tier; "no paid tier" | No open-core split, but Tetrate sells Agent Router Service and Enterprise with what the open project lacks |
| 02 #6 | Kubernetes-native gateways; comparison table; shortlist; Weeks 2 to 5; acceptance tests; conclusion | Generally available, SemVer-stable API; quota system new in v1.3 | Five core CRDs stable at `v1beta1`; per-team limits via `BackendTrafficPolicy` and Redis; `QuotaPolicy` is `v1alpha1` and fails open by default |
| 02 #7 | Kubernetes-native gateways; comparison table; shortlist | agentgateway limits per instance, health checks paid; sources conflict | Global limits need your own rate limit service, as with Agent Router; only active probes and built-in services are paid; both gateways must prove limits across replicas |
| 02 #8 | Open-source gateways (intro) | Quote attributed to the wrong page | Quotes the announcement: "Same code. Same maintainers. New home." |
| 02 #9 | Kubernetes-native gateways | Stable `v1beta1` API and no breaking changes in 1.x | Promise covers CRD schemas; behaviour changes in minors; supported for two releases, so an upgrade roughly every four months |
| 02 #10 | Kubernetes-native gateways | OpenAI- and Anthropic-compatible only | Plus a few provider-specific paths; still no native Gemini ingress |
| 02 #11 | Weeks 2 to 5 | The provider key is the one static secret | Unless the backup is OpenAI, where v1.3 can federate workload identity |
| 02 #12 | Kubernetes-native gateways | A competitor reports Kong frozen on 3.9 | Kong's repository has no release beyond the 3.9 line, which still gets patches (primary source) |
| 02 #13 | Kubernetes-native gateways | APISIX brings etcd | Defaults to etcd; a standalone mode avoids it |
| 02 #14 | Kubernetes-native gateways; shortlist; acceptance tests | Missing retry presented as an agentgateway defect | Neither gateway retries without an explicit policy; agentgateway has `traffic.retry`; retry target is an acceptance test |
| 02 #15 | Kubernetes-native gateways | Cited a moved page | Link updated; documented for the standalone binary, to be confirmed on Kubernetes |
| 02 #16 | Kubernetes-native gateways | Istio and NGINX Gateway Fabric have no provider translation | Listed Inference Extension gateways; this research found none documented |
| 02 #17 | Kubernetes-native gateways | Five breaking changes, per a third-party review | Release notes: five in v1.6.0, five in v1.7.0, four in v1.8.0 |
| 02 Missing 1 | Shortlist | Not mentioned | v1.1 is out of support |
| 02 Missing 2 | LiteLLM's 2026 security record | Not mentioned | Three advisories affect multi-team isolation and token accounting |
| 02 Missing 3 | Kubernetes-native gateways | Not mentioned | Native Gemini ingress requested since March 2026 and unshipped (PR #1961) |
| 02 Missing 8 | What to rule out (new table) | Not mentioned | Kuadrant row |
| 02 Missing 9 | What to rule out (new table) | Not mentioned | kgateway and Envoy Gateway row |
| 02 Missing 10 | Kubernetes-native gateways; comparison table | Higress listed as Apache-2.0 only | Higress is a CNCF Sandbox project |

### File 03: LLM-native proxies, hosted services, omissions

| Finding | Report section | Before | After |
|---|---|---|---|
| 03 #1 | LiteLLM's 2026 security record; comparison table; shortlist | Bifrost has one major advisory; reserve "if LiteLLM fails your security review" | Three advisories, one Critical unauthenticated RCE fixed in 2.1.0; reserve "subject to the same security review" |
| 03 #2 | LiteLLM's 2026 security record; comparison table | One CISA-listed command injection | Three LiteLLM CVEs on CISA's known-exploited list |
| 03 #3 | LiteLLM's 2026 security record | Advisory list ends on 26 August | Seven more advisories between 30 September and 24 November, two Critical |
| 03 #4 | LiteLLM's 2026 security record; comparison table | Three qualifications | Fourth added: Enterprise-first fixes since October 2026, first embargo three weeks |
| 03 #5 | LiteLLM's 2026 security record | "Upgraded on a delay behind load tests" | Pinned to the LTS line (1.108.x) or current stable; upgrades within days |
| 03 #6 | Lead | Two compromises and 25+ CVEs cited to Thoughtworks | Compromises cited to LiteLLM's own posts; 25+ CVEs "by Thoughtworks' count", which still rates it Trial |
| 03 #7 | Lead; shortlist | LiteLLM is the only maintained open option that does both | The only one that does both with limits shared across replicas |
| 03 #8 | LLM-native proxies; comparison table | Bifrost open build is single-node (secondary quote) | No shared state: one replica, or stateless replicas with per-pod counters (Bifrost docs) |
| 03 #9 | LLM-native proxies | Documented example answers Gemini from Claude on fallback | Example is an alias remap; two traps to test |
| 03 #10 | Open-source gateways (intro) | Stripe agreed to acquire OpenRouter | Announced 19 August, closed 10 November 2026 |
| 03 #11 | Open-source gateways (intro) | Mintlify put Helicone in maintenance mode | Plus: by November its site says "part of Experiential Labs" |
| 03 #12 | LLM-native proxies | TensorZero archive unconfirmed; "verify before dismissing" | Archived by its owner on 12 June 2026; hedge removed |
| 03 #13 | LLM-native proxies | Redis 7 cited to a page that gives no version | Cited to the production guide; "beyond one instance or worker" |
| 03 #14 | LiteLLM's 2026 security record | A critical JWT authentication bypass | Authentication bypass in OIDC token caching (CVE-2026-35030) and a missing role check (CVE-2026-35029) |
| 03 #15 | Shortlist | Thoughtworks suggests agentgateway in the outer role | Suggests combining the two, without saying which sits in front |
| 03 #16 | Weeks 2 to 5 | A slow Redis "once turned" 30-second timeouts into an outage | The vendor describes the failure mode, with 20 to 30 second timeouts |
| 03 #17 | LLM-native proxies; Weeks 2 to 5 | A version bump cut throughput 48% | A version bump exposed a Redis configuration bug that cut throughput about 48% |
| 03 #18 (partly) | Weeks 2 to 5 | Autoscale on CPU, never memory (blog source) | Autoscale on request and token rate as well as CPU; do not copy Zalando's restart flag onto single-worker pods (vendor guide) |
| 03 #19 | LLM-native proxies; comparison table; What to rule out | Portkey: none in open build | None in the released 1.x build; 2.0 pre-release untagged; "the open Portkey repository" |
| 03 Missing 2 | What to rule out (one-line list) | Not mentioned | Pydantic AI Gateway, archived |
| 03 Missing 5 | LLM-native proxies | Rust path described as planned; old link | Milestone shipped in v1.112.0 for `/v1/messages` only; link updated |
| 03 Missing 6 | What to rule out (new table and line) | Not mentioned | "Also checked and not shortlisted" table and one-line list |

### File 04: plan, self-hosted models, roadmap

| Finding | Report section | Before | After |
|---|---|---|---|
| 04 #1 | Shortlist; Weeks 0 to 2 | A day-one check that can cost a week | A documented conflict; three ways out; gate zero of the first step |
| 04 #2 | Failover policy | Keep temperature at 1.0 for Gemini 3 and later | Strip `temperature`, `top_p`, `top_k` toward Gemini 3.6 and later; set explicit values toward the fallback; confirm on Vertex |
| 04 #3 | Weeks 5 to 10; phase table | Grant `roles/aiplatform.user` only to the gateway | `constraints/gcp.restrictServiceUsage` first, egress deny second, audit of every holder of `aiplatform.endpoints.predict` third |
| 04 #4 | Weeks 5 to 10 | Google's mesh guidance treats IAM as the control | Claim and citation removed; the paragraph now says IAM alone does not close the path |
| 04 #5 (partly) | Weeks 5 to 10 | AI Studio keys have to be found and revoked by hand | Organisation policy inside the organisation; egress deny and secret scanning for keys made outside it |
| 04 #6 | Section heading; milestone paragraph; step headings; phase table | Six weeks; exit criteria without definitions | Eight to ten weeks from a December start, the author's estimate; four outside dependencies; four measurable exit criteria |
| 04 #7 | Phase 3 | Break-even between 11% and 41% for 27B models | 11% and 41% on a $1.40 spot H100; about 35% and none at $4.39 |
| 04 #8 (partly) | Phase 3 | 80 to 460 seconds uncached | 80 to 460 seconds with default settings on AWS hardware, about 60 seconds tuned; expect worse across clouds |
| 04 #9 | Failover policy | Same claim as 01 A7 | See 01 A7 |
| 04 #10 | Weeks 5 to 10 | No published description of fallback drills | Guidance is thin and vendor-authored; Runix recommends quarterly game days |
| 04 #11 | Weeks 5 to 10 | Expect leakage regardless (Wealthsimple 20%) | Where there is no hard block, expect leakage; Wealthsimple's gateway was voluntary, 2023 to 2024 |
| 04 #12 (partly) | Shortlist; Weeks 2 to 5 | Zalando at 250 teams | Zalando's proxy serves about 2,000 engineers' coding tools (restart rule not added, see disagreements) |
| 04 #13 | Failover policy | Fix was two maps | Plus: Exowatt now keeps capacity fallbacks inside one vendor, a stricter policy |
| 04 #14 | Phase 3 | llm-d recommends KEDA | HPA with Prometheus Adapter, or the Workload Variant Autoscaler |
| 04 #15 | Weeks 2 to 5 | Same claim as 03 #16 | See 03 #16 |
| 04 #16 | Phase 3 | Cross-Cloud Interconnect is not an option | Classic covers four clouds; Partner Cross-Cloud Interconnect is extending to neoclouds but is not generally available |
| 04 #17 | Three further phases | DoorDash: gateway, batch inference, MCP, agent templates | Gateway, self-hosted open-weights models on a managed GPU cloud, MCP gateway that became an agent gateway |
| 04 #18 | Model repository | Image volumes are node-cached and admission-verifiable | Plus: verifiers need custom configuration; the pull writes weights to disk twice |
| 04 #19 | Phase 3 | About $3,205 per month | About $2,200 to $3,200 per month, depending on the index; use the broker's price |
| 04 #20 | Phase 3 | Open models top out at 256K to 262K context | Single-GPU models have 256K to 262K native context; 1M-context open models need multi-GPU servers |
| 04 #21 | Phase 4 | Graduated since 7 September 2026 | Since September 2026 |
| 04 Missing 1 | Weeks 5 to 10 | Not mentioned | Organisation-policy controls named |
| 04 Missing 2 | Weeks 2 to 5 | Not mentioned | Raise the 30-second `timeoutSec` default on GKE's internal Application Load Balancer |
| 04 Missing 3 (partly) | Failover policy; Weeks 0 to 2 | Not mentioned | Retirement dates and exact model IDs |
| 04 Missing 4 (partly) | Kubernetes-native gateways; shortlist; Weeks 0 to 2 | Not mentioned | Upgrade roughly every four months; named owner and on-call rota; delay must fit the support windows |
| 04 Missing 6 | Weeks 2 to 5; questions table | Not mentioned | Redis is a hard dependency that needs an owner, a target and a tested slow-Redis timeout |
| 04 Missing 7 (partly) | Milestone paragraph; Weeks 0 to 2; Shared-fate incidents | Second provider is "one static secret" | Contract and data terms are an outside dependency and a long-lead item; backup account needs raised limits |
| 04 Missing 8 (partly) | Weeks 0 to 2; Phase 4 | Only Annex III 2027 cited | Data-protection review of the logging policy; Article 50 rules in force since 2 August 2026 |
| 04 Missing 9 (partly) | Weeks 2 to 5 | Map namespace and service account to a team | Map cluster issuer, namespace and service account |
| 04 Missing 10 (partly) | Weeks 0 to 2 | Signatures verified at admission | "By a named verifier" |
| 04 Missing 11 (partly) | Weeks 0 to 2 | The gateway project rations the pool | Other projects can drain the thresholds until the bypass is closed |
| 04 Missing 12 (partly) | Phase 3 | Not mentioned | A managed GPU cloud hosting the model, as DoorDash does, is just another backend |
| 04 Missing 13 | Milestone paragraph; phase table | Untestable exit criteria and triggers | Measurable exit criteria; phase 3 trigger tied to the recomputed break-even |

### File 05: red team and consistency

| Finding | Report section | Before | After |
|---|---|---|---|
| 05 B 1, 2 | Lead; Shared-fate incidents | Lead and body disagree on the 27 February incident | One wording in both places (see 01 A2, B1) |
| 05 B 3 | Shortlist | "`v1beta1`" versus "generally available, SemVer-stable" | "Five core CRDs stable at `v1beta1`" |
| 05 B 4 | Lead; shortlist; wire-format section | "Only option" versus "LiteLLM and Bifrost accept native Gemini" | "Only one with limits shared across replicas"; "Bifrost does so by model prefix" |
| 05 B 5 (partly) | Open-source gateways (intro) | Heading "no database" versus "require Redis" | Intro says "with Redis but no SQL database"; heading kept as instructed |
| 05 B 6 | Comparison table | "Monthly breaking changes" versus "roughly monthly minors" | "Roughly monthly minors with breaking changes" |
| 05 B 7 | LLM-native proxies | "Verify before dismissing" versus ruled out | Archive confirmed (03 #12) |
| 05 B 8 | Lead; What to rule out | F5 ruled out with no evidence | F5 removed from the rule-out list; "not evaluated, licence and packaging could not be verified" |
| 05 B 9 | Gemini "load distribution"; evidence paragraph | No ramp-up period versus "pages conflict" | One statement (01 A4) |
| 05 B 10 | Weeks 0 to 2; failover policy | Buy PT in week 0 to 1 and in phase 2 | PT in phase 2, or now if the inventory shows sustained 429s; ladder reordered |
| 05 B 11 | Gemini "load distribution"; Weeks 0 to 2 | "Region" versus a global GSU | "Location (a region, `us`, `eu` or `global`)" |
| 05 B 12 | Headings; phase table; lead | Six weeks, Week 0 to 1, Weeks 1 to 6, two to three weeks | Eight to ten weeks; Weeks 0 to 2, 2 to 5, 5 to 10; table "Weeks 0 to 10"; proof of concept about three weeks |
| 05 B 13 | Kubernetes-native gateways; Weeks 2 to 5 | "5xx range" versus "503" | "429 and 503 are added explicitly" in both places |
| 05 B 14 | Phase 3 | $4.39, $3.04 and an implied $2.50 | Range stated; the hybrid example is labelled "about $2.50 per GPU-hour" |
| 05 B 15 | Four other Google pieces; What to rule out | Model Garden lists Claude and GPT versus "cannot reach a non-Google model" | See 01 B4 |
| 05 B 16 | Comparison table | "Lowest: CRDs in Git" versus tight version coupling | "Low: CRDs in Git, but project-specific and tied to a Gateway API version GKE does not yet manage" |
| 05 B 17 | Phase 2 | Third party in the prompt path rules out routers but not aggregators | Aggregator endpoint "needs the same data terms as any backup" |
| 05 B 18 | Milestone paragraph; phase table; Phase 2 | Evaluated fallback in phase 1, evaluation ownership undecided | "Evaluated by the owning team"; in phase 1 the two product teams own the evaluation sets |
| 05 B 19 | Kubernetes-native gateways; Phase 2 | "No enterprise tier" versus "commercial tier" | See 02 #5 |
| 05 B 20 | Kubernetes-native gateways | Tyk marked down for AGPL, Redis not | Redis licence note added |
| 05 C 1 | Lead; shortlist; comparison table; Weeks 2 to 5 | "Preferred" | "Lead candidate to prove in the proof of concept", with three preconditions |
| 05 C 2 | Lead; What to rule out | "No Google-native product gives you all four" | Apigee does the first three for $30,000 to $53,000 a year; rejected for cost floor, policy code and shared fate |
| 05 C 3 | Lead; shortlist | Ownership cost implied to be lower | "The cost of owning it was not compared"; needs an owner, an on-call rota, Redis and an availability design |
| 05 C 4 | Lead; Shared-fate incidents | See 01 B1 | See 01 B1 |
| 05 C 5 | Shared-fate incidents | A different control plane is the only real backup | Holds only if the gateway survives too, the backup account has raised limits and residency allows it |
| 05 C 6 | Milestone paragraph | Six weeks | Eight to ten weeks, as decided (see disagreements) |
| 05 C 7 | Lead; LiteLLM's 2026 security record | See 03 #6 | See 03 #6, with 24 advisories for Agent Router, not one |
| 05 C 8 | Gemini "load distribution" | Extra projects add no baseline capacity | "Should add no tier capacity"; a documentation reading to confirm with the account team |
| 05 C 9 | Wire-format section | Listed calls can safely fail over | Only after the owning team has tested them on the backup; Claude returns 400 for a temperature below 1 |
| 05 C 10 | Lead; conclusion | The two-tier shape is forced | External GPUs are reached as HTTPS backends; a second tier depends on how the provider delivers capacity |
| 05 A 1 | Apigee section; What to rule out | Claude on Vertex "never as the only backup" | "As the only backup only where EU residency leaves no compliant alternative"; Apigee was on the 12 June 2025 affected list; exit cost not estimated |
| 05 A 4 | Shared-fate incidents | Backup capacity not discussed | A cold account cannot absorb a failover burst (Anthropic ramp limit) |
| 05 A 5 | Four requirements; conclusion | "Proprietary lock-in" test | Test (d) is "a proprietary gateway product"; reversible "at the price of rewriting project-specific configuration" |
| 05 A 6 | Weeks 0 to 2; shortlist | OpenAI branch is "the expected outcome"; no baseline | Current 429 rate recorded; a low rate may need no gateway; nothing yet shows the OpenAI branch is likely |
| 05 A 7 | Gemini "load distribution"; Shared-fate incidents; questions table | EU points missing | United Kingdom and Switzerland outside `eu`; Anthropic's own API has no EU inference location; country and sector added to the questions |
| 05 A 8 | Weeks 2 to 5 | Fail closed for caps, fail open for limits | Envoy Gateway documents one `failClosed` switch, so test whether the classes can differ |

### Claims softened because they could not be verified

| Source | Report section | Before | After |
|---|---|---|---|
| 01 could not verify | Shared-fate incidents | GPT 6.x has global-endpoint availability | "Preview; its global-endpoint availability is unverified" |
| 01 could not verify | Apigee section | Guide "by Google staff" | "Authorship unverified" |
| 01 could not verify | Four other Google pieces | GKE Inference Gateway is GA | "Carries no Preview label" |
| 02 could not verify | Kubernetes-native gateways | Model Armor prompt guard in the open agentgateway build | Marked unverified |
| 03 could not verify | LLM-native proxies | Per-hop parameter overrides | Marked unverified |
| 03 could not verify | Wire-format section | SDKs accept a base-URL override | "Verified for Python, Java, Go and .NET" |
| 03 could not verify | Vector layer | Only LiteLLM exposes a vector-store API | "Was found to expose" |
| 04 could not verify | Phase 3 | Marketplace machines may be exposed to the internet | "Reportedly" |
| 04 could not verify | Phase 3 | Flow control queues instead of returning 429 or 503 | "Reportedly without returning 429 or 503"; fallback "may not fire" |
| 04 could not verify | Phase 3 | Partner Interconnect to the sellers that support it | "Which sellers offer Partner Interconnect was not verified" |
| 04 could not verify | Phase 4 | Analysts treat MCP as the next boundary (GigaOm) | "Reportedly" |
| 04 could not verify | Shortlist; Weeks 5 to 10 | Gateway-anatomy notes quoted as a source | Attributed to a community list |
| 01 to 04 | Questions (evidence paragraph) | Stale caveats | Rewritten: seven items still unverified, and a pointer to the "Could not verify" lists |

## Findings not applied

| Finding | What it says | Reason |
|---|---|---|
| 01 M7 | 50% PT promotional credit to 31 December 2026 | Nice to know; expires before any purchase in this plan |
| 01 M9 | Google's GKE path pulls in Apigee for keys and quotas | Supports the existing conclusion; no change to what the team does |
| 01 M10 | Further Preview limits of API Gateway model routing | The product is already ruled out |
| 01 M4, M8 (rest) | Hydrogen as the named replacement for 3.6 and 3.7 Flash; Custom Tier | Length; the retirement date and prices are in |
| 02 #18 | Thoughtworks blip is positive about self-hosted use | Verdict is CONFIRMED; context only |
| 02 Missing 4 | Agent Router Python SDK | Nice to know |
| 02 Missing 5 | Google's blog now points at Agent Router | Nice to know |
| 02 Missing 6 | Agent Router absent from the Inference Extension conformance list | Phase 3 reaches remote pools as HTTPS backends, so it does not change the plan |
| 02 Missing 7 | agentgateway v1.8 has CoreWeave and Nebius providers | Nice to know |
| 02 #14 (rest) | HTTPRoute-level retries need Gateway API v1.7 | Length; the acceptance test covers the retry policy |
| 03 Missing 1 | Hugging Face Inference Providers runs on OpenRouter | Nice to know |
| 03 Missing 3 | LiteLLM v1.100.0 out-of-memory incident | Length; the Pfizer case already carries the rule |
| 03 Missing 4 | AWS's reference gateway is LiteLLM | Nice to know |
| 03 #16, #18 (rest) | Circuit breaker default since v1.82.0; 1 vCPU and 4 GiB; dedicated job worker | Length |
| 04 Missing 5 | Quota-aware failover and InferencePool weights need unreleased builds | Length; not on the phase 1 path |
| 04 #5 (rest) | Service-account-bound key ban exempts Gemini-API keys | Length; the egress deny covers the path |
| 04 #8 (rest) | 64 GiB model timings | Length |
| 04 Missing 10 (rest) | Envoy Gateway images are cosign-signed; GKE Sigstore check is Preview | Length; "named verifier" kept |
| 04 Missing 12 (rest) | SkyPilot Endpoints; no egress charge at neoclouds; multi-cluster gateway lacks Model Armor | Nice to know |
| 04 Missing 13 (rest) | Phase 4 triggers are not testable | No replacement wording proposed |
| 05 A 2 | Add a cost table with a staffing assumption | No source gives a number; the report now says plainly that cost was not compared |
| 05 A 5 | Score each option by exit effort | No estimate available; table cells reworded instead |
| 05 A 6 | Present the inventory first and the product second | Would change the heading structure, which was to be kept |
| 05 A 4 | Sierra is a platform organisation; failover cost combined with fail-closed caps | Argument, not a factual correction |
| 05 A 7 | Article 26 log retention; Google retention defaults; GDPR detail | Country and sector unknown; a data-protection review is now in the plan |
| 05 A 8 | Bloomberg retries on 400; proof-of-concept workload; LiteLLM arm complexity; Developer API prices in a Vertex argument | Arguments for the meeting, not corrections |
| 05 B (visual) | 51 visual-versus-report mismatches | Out of scope; the visual is corrected separately |
| 05 B 5 (heading) | Heading still says "no database" | Heading structure was to be kept; body text corrected |

## Where reviewers disagreed

| Topic | Positions | Used |
|---|---|---|
| Agent Router advisories | 05: one advisory (page captured 14 September 2026). 02: 24 advisories (seen 2 December 2026) | 02, more recent |
| Apigee annual cost | 05: $53,172 (Comprehensive only). 01: Intermediate also runs the AI policies | 01, quotes the policy reference; range $30,000 to $53,000 |
| First-phase length | 05 C 6: keep six weeks as an estimate. 04 #6: eight to ten weeks | 04, as decided |
| Redis timeouts | 03 #16: 20 to 30 seconds. 04 #15: 30 seconds | 03, quotes the post |
| Zalando restart rule | 04 #12: add restart every 20,000 requests. 03 #18: vendor says not to combine it with one worker per pod | 03, vendor documentation |
| `gemini-3.6-flash` on Vertex | 04: retired 19 November 2026. 01 M4: 3.6 and 3.7 retire 28 January 2027 | Only the 3.7 date is stated; the 3.6 date is listed as unverified |
| Retired IDs on Vertex | 04: retired IDs fail. 01: no redirect is documented | "No documented redirect" |
| Agent Router fallback example | 02: retries only on HTTP 500. 04: 5xx and connect failure | "Does not retry on 429 or 503", which both support |
| Date of Google's Gateway API table | 02: 10 November. 04: 25 November | No date quoted in the report |

## Original text removed

| Report section | Removed | Reason |
|---|---|---|
| Phase 3 | Sentence on a documentation conflict about mixing an InferencePool with other backends | 02 and 04 could not verify it, and the report said it did not matter |
| Phase 3 | "For containers that run vLLM and SGLang engines underneath" | 04 did not find it in the cited source |
| Vector layer | APISIX "not a complete AI platform" quote | 04 did not fetch it; the point stands without the quote |
| Gemini "load distribution" | "The one-year term is 26% cheaper than one month" and "combine PT with PayGo" | Cited page is stale (01 A4); the per-term prices follow in the next sentence |
| Weeks 2 to 5 | lo0 blog citation for worker and autoscaling advice | Replaced by the vendor guide (03 #18) |
| Weeks 5 to 10 | Mesh-guidance sentence and citation | 04 #4 |
| Weeks 5 to 10 | "Slack nudges changed little" and the list of incentives | 04 #11 replacement text |
| Kubernetes-native gateways | "The sources conflict on that last point" | 02 #7: there is no conflict on rate limits; the cache question is kept |

## Aligned with the visual after the report pass

| Where | Change | Why |
|---|---|---|
| Phase table | Later phases moved to months 3 to 6, 6 to 11 and 11 onward | Phase 1 now ends at week 10, and the visual guide already used these timings |
