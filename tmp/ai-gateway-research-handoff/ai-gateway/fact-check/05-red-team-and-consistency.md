# 05 Red team and consistency check

Checked 2 December 2026. Sources fetched today unless a page date is given. Verdict words for Part A: SURVIVES, NEEDS CAVEAT, WRONG.

## Summary

Part A verdicts: 0 survive untouched, 7 need a caveat, 3 individual claims are wrong. Part B: 51 visual-versus-report mismatches, 20 contradictions inside the report. No finding reverses "run an open gateway on GKE"; several remove the grounds for calling Agent Router "preferred" before the proof of concept.

The six findings that matter most:

1. **The headline incident does not say what the report says.** Google's report for 27 Feb 2026 lists the affected locations as Global, Montréal, São Paulo and five US regions, with "increased error rates". No EU location is listed. The report's "every Gemini model failed together" and "Multi-region routing ... would not have helped" are not supported. Routing Gemini to an EU pool is the cheapest backup for that incident, where residency allows.
2. **The preferred pick's stable API does not cover the feature it is picked for.** Agent Router's stability promise covers five `v1beta1` resources. `QuotaPolicy` is `v1alpha1`, `serviceQuota` "is still not enforced", per-tenant limits charged the wrong bucket until v1.2 (6 Oct 2026). The security row "No advisories surfaced" is wrong: GHSA-4gph-2hhr-5mwg (Moderate, 13 May 2026) is on the project's advisory page.
3. **"No paid tier" is too kind.** Tetrate sells "Agent Router Service" and "Agent Router Enterprise" (SSO, showback and chargeback, admin controls, guardrails), under the open project's name, covering exactly what the open build lacks.
4. **The backup "on a different control plane" has three unexamined holes.** The gateway and the callers sit on GKE, and IAM, Cloud Load Balancing, Compute Engine, Memorystore, Cloud SQL and Artifact Registry were all in the 12 Jun 2025 affected list. A cold second-provider account has ramp limits and a $500 monthly spend cap on Anthropic's Start tier. Anthropic's own API offers inference only in "global" or "us", so it cannot serve an EU-residency-bound call.
5. **Total cost of ownership is not quantified at all.** Apigee gets a dollar figure; the open-source options get none. The research notes say "Staffing: no source gives a number".
6. **The report's own analyst source ranks the candidates the other way round.** Thoughtworks Radar Vol 35 puts LiteLLM in Trial and agentgateway in Assess. Agent Router is not on it.

## Part A

### 1. "Just use Google" — NEEDS CAVEAT; one claim WRONG

Opposing case:
- Apigee's tutorial keeps the client contract as plain OpenAI format (`/v1/chat/completions`). The gateway logic is about eight YAML feature files plus a key-value map. "What's next" recommends "federated JWT, OpenID Connect (OIDC), or Apigee API keys". With JWT or OIDC, leaving Apigee costs clients a base-URL change. The work is re-authoring those policies, the quota configuration and the dashboards. The report asserts "deepest lock-in on the list" and never estimates that work. Source: https://docs.cloud.google.com/apigee/docs/api-platform/fundamentals/build-ai-gateway (page dated 2026-11-12).
- Price is known and small: $3,431 per month per region plus $100 per million Extensible calls (first 50M). At 10M calls a month that is $53,172 a year. Source: https://cloud.google.com/apigee/pricing.
- API Gateway model routing targets "Gemini, Anthropic Claude, or OpenAI GPT family models". Source: https://docs.cloud.google.com/api-gateway/docs/model-routing-overview (2026-11-19). The report's "cannot reach a non-Google model" is WRONG as worded. Correct: it cannot reach an endpoint outside Google's platform, routes "exclusively on the model tag or name", and has no failover on errors.
- Claude on Vertex has an EU multi-region endpoint (`aiplatform.eu.rep.googleapis.com`, Claude 4.7 and later). Anthropic's own API has no EU option (see item 7). For an EU-residency-bound team the Google path may be the only compliant "different model". The report demotes it to "never the only backup". Source: https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/partner-models/use-partner-models.

What still sinks Google-only: Apigee and API Gateway are both in the 12 Jun 2025 affected-products list, and the tutorial's fallback fires on any 4xx or 5xx. The report should reject Apigee on shared fate and the cost floor, and present lock-in as an estimated exit cost in engineer-weeks.

### 2. "Open source is not free" — NEEDS CAVEAT (missing analysis)

The report does not quantify ownership cost. It prices Apigee, GPUs and Provisioned Throughput, and gives no figure for people, on-call, Redis, Postgres or upgrades. Its only staffing sentence concerns self-hosted GPUs ("adding 20% of an engineer more than doubles the monthly figure"). Evidence for the cost side:
- Upgrade cadence of the preferred pick: v1.1 in August, v1.2 on 6 Oct, v1.3 on 18 Nov 2026. Each says "Upgrade Envoy Gateway first" (v1.9.2, then v1.10.0), and "Upgrade from v1.2.x, not directly from v1.1.x". Envoy Gateway v1.10 "has its own breaking changes". Sources: https://theagentrouter.ai/release-notes/v1.3, https://theagentrouter.ai/release-notes/v1.2.
- Token limits need Redis: "requires a Redis instance as its caching layer"; the backend type list is "Redis" only. Source: https://gateway.envoyproxy.io/docs/tasks/traffic/global-rate-limit/.
- Commercial alternatives publish no prices: LiteLLM Enterprise "Talk to sales" (https://www.litellm.ai/pricing), Solo "no single price list" (https://www.solo.io/pricing), Tetrate Agent Router Enterprise by quote and Agent Router Service at "5% fee + model provider cost" (https://tetrate.io/products/tetrate-agent-router-service).

So the only priced option in the whole comparison is the one the report rules out. Add a cost table with an explicit staffing assumption, or say plainly that cost was not compared.

### 3. Maturity of Agent Router — NEEDS CAVEAT; security row WRONG

- API stability: v1.0 declares stable "AIGatewayRoute, AIServiceBackend, BackendSecurityPolicy, GatewayConfig, and MCPRoute, all served at v1beta1". v1.3 marks the `QuotaPolicy` change "v1alpha1 only". The report's "generally available, SemVer-stable Kubernetes API" does not cover team token budgets. Sources: https://aigateway.envoyproxy.io/release-notes/v1.0 (2026-06-23), v1.3 notes (2026-11-18).
- Quota history: before v1.2 "the end-of-stream token cost went into one shared bucket instead of the caller's own". Before v1.3 a 28-token request "deducted 29" and policy changes needed restarts. "`serviceQuota` is still not enforced." Quota-aware failover is "(preview)" and needs an Envoy build that Envoy Gateway v1.10 does not ship. The project titled its own post "Agent Router 1.2: safe to share across users and teams".
- Security: one published advisory, "MCP Message Smuggling Vulnerability", GHSA-4gph-2hhr-5mwg, Moderate, 13 May 2026 (https://github.com/theagentrouter/agent-router/security/advisories; page captured 2026-09-14, so check for newer ones). v1.2 also fixed cross-namespace Secrets "read from other namespaces without any check", credentials of ungranted backends "still written to the external processor's config", and a default seed named `default-insecure-seed`. v1.2.1 (27 Oct) is a "security and stability patch".
- Breaking changes exist in v1.2 and v1.3 despite the 1.x promise (metric label, provider translations, security behaviour). The promise covers CRD schemas only.
- Commercial boundary: Tetrate's FAQ describes "Agent Router Enterprise" with "cross-team cost attribution with showback and chargeback, admin controls ... runtime AI Guardrails, and enterprise SSO" (http://tetrate.io/faq, dated 2026-06-14). The report's "no enterprise tier; Tetrate sells guardrails on top as a separate product" understates this. Its own phase 2 text then asks "whether a finance-facing console justifies a commercial tier".
- Production evidence: stronger than the report cites, but not independent. Bloomberg's own KubeCon Europe slides (23 Mar 2026) state "100+ Application teams", "Multiple Cloud providers", "24/7 Production workloads". Bloomberg co-created the project and runs its own external processors and authorisation servers around it. A Tetrate EnvoyCon talk (14 Oct 2026) reports "memory and config-size walls" and "a low ceiling on how much routing config a gateway can hold, breached by only a handful of tenants". I found no independent write-up of a small GKE team fronting Vertex with it. The AAIF post counts "eleven publicly listed adopters", mostly maintainers' employers. GitHub: 2.1k stars, 143 open issues.
- Analyst view: Radar Vol 35 Platforms lists LiteLLM (Trial) and agentgateway (Assess). No Envoy AI Gateway or Agent Router blip in any quadrant listing retrieved. The Radar's pairing sentence is "To also govern MCP and agent-to-agent traffic, consider combining it with agentgateway", which is not "agentgateway in the outer role". The Radar text supports "more than 25 CVEs"; it does not mention two supply-chain compromises, which the lead cites to it. Source: https://www.thoughtworks.com/radar/platforms.

"Preferred" is defensible as a governance and core-API judgement. It is not a maturity finding. Present it as "lead candidate", and correct the security row.

### 4. The failover premise — NEEDS CAVEAT (underplayed)

- Parameter portability breaks on the report's own pairing. Anthropic's OpenAI-compatibility page: "On Claude 4.7 and later models ..., any value below 1 returns a 400 error" for `temperature`; `strict` "is ignored"; `response_format` other than `json_schema` with `strict: true` "returns a 400 error"; the layer "is not considered a long-term or production-ready solution". The report says callers "routinely set low values for other models". Under the report's rule a 400 "must return to the caller as itself", so an untranslated failover returns an error. Gateways translate natively, but the constraints must be tested. Source: https://platform.claude.com/docs/en/api/openai-sdk.
- Backup capacity is never discussed. Anthropic: new organisations "may start in the Evaluation tier"; Start tier spend cap is $500 a month and at the cap "API usage pauses until ... the first day of the next month"; "Your ramp limit is your organization's highest per-minute usage of the model in the recent past, plus a step". A backup that carries no traffic cannot absorb a failover burst. Source: https://platform.claude.com/docs/en/api/rate-limits.
- Sierra, the report's model case, has an SDK that defines a per-task model order and "15+ purpose-built models". That is a platform organisation. Two product teams have no evaluation sets, and the report calls ownership of them "an organisational decision that the gateway cannot make" while making "one evaluated non-Google fallback" a week-6 exit criterion.
- Cost: failover from Flash to Sonnet is 2.7x per token by the report's own figures. Combined with "fail closed for spend caps", an outage can block the teams it was meant to protect.
- Safety behaviour, refusals and structured-output differences: no evidence either way in the report. It admits measured quality difference "can only come from your own tests".
- The 27 Feb 2026 incident argues for region diversity at least as much as for model diversity (see Summary 1).

### 5. The lock-in test — NEEDS CAVEAT (applied unevenly)

- Envoy Gateway and Gateway API: v1.3 pins Envoy Gateway v1.10.0, Envoy v1.40.2 and Gateway API v1.6.1. GKE installs v1.5 CRDs from 1.35.2-gke.1842000 (GKE release notes, 8 Apr 2026); a November 2026 test shows bundle v1.6.0 on Autopilot 1.36.4. "GKE Gateway only supports the Gateway API Standard release channel" and experimental CRDs cannot be installed on Autopilot. The table still calls Agent Router "Lowest: CRDs in Git".
- The CRDs are project-specific (`aigateway.envoyproxy.io`). Moving to agentgateway is a rewrite, the same kind of exit as Apigee policy files, differing in licence and degree. The exit drill only redeploys the same product.
- Redis: required for token quotas. Redis 7.4 to 7.8 are RSALv2 or SSPLv1; Redis 8 adds AGPLv3 (https://redis.io/legal/licenses). Envoy Gateway's own example deploys `redis:8.6.7`. The report marks Tyk down for AGPL-3.0 and is silent on Redis and Valkey. Memorystore would be a Google managed service on the request path.
- Google IAM: identity, bypass closure, organisation policy, VPC Service Controls, Secret Manager and billing export are all Google-specific controls. The report files them under "commodity infrastructure".
- One foundation: preferred pick and challenger both sit in the Agentic AI Foundation. The preferred pick left Envoy and CNCF for it on 10 Sep 2026 and still ships as `envoyproxy/ai-gateway-*` images.
- The second provider's API (prompt caching, thinking, its own limits) is the same class of dependency as Gemini-only features and gets no lock-in rating.
- The gateway itself is a Google-hosted single point. "Account suspension" and "control-plane incident" are used against Claude on Vertex and not against the gateway.

Rename the test "no proprietary gateway product" and score each option by estimated exit effort.

### 6. Hidden assumptions — NEEDS CAVEAT

| Unknown | What collapses if the answer is the other one |
|---|---|
| Vertex or Developer API | If Developer API: the organisation-pool reasoning, Provisioned Throughput, Priority and Flex headers, global, `us` and `eu` endpoints, keyless Workload Identity access, the IAM bypass closure and the residency statements. That is most of the capacity section and of weeks 3 to 6. The roadmap is written for Vertex only. |
| Wire format | If native `generateContent`: the preferred pick cannot accept it; agentgateway cannot fail it over; LiteLLM, the option with the worst security record, becomes the answer, or the failover driver is unmet. The report calls the OpenAI branch "the expected outcome" with no data. The Google GenAI SDK speaks native format by default. |
| GPU delivery form | Phases 3 and 4 only. If the provider delivers an OpenAI-compatible endpoint there is no second tier to build, so "the two-tier shape is forced" is too strong. |
| Team size and on-call | Whether anything stateful is operable. Listed as a question, not used in the recommendation. |
| GKE version and mode | Agent Router needs Gateway API v1.6; older clusters or Autopilot constraints can block the install. |
| Country and residency | Whether a direct second provider is allowed at all (item 7). |
| Current 429 rate | Whether the load driver needs a gateway. Global endpoint plus the Priority header may meet it with no new component. No baseline or "do nothing" option is given. |

The recommendation is a decision tree whose first branch is unmeasured. Present the inventory first and the product second.

### 7. Compliance and data handling — NEEDS CAVEAT (not sufficient for an EU team)

The team's country and sector are unknown. Ask before presenting. Covered by the report: residency of global versus `us` and `eu`, opt-in body logging, "same contractual footing" for the backup, the Annex III date. Missing:
- Anthropic's own API: `inference_geo` is "global" (default) or "us". No EU value. Source: https://platform.claude.com/docs/en/manage-claude/data-residency. A secondary source adds that data at rest is US only. Transfers rest on standard contractual clauses (https://www.anthropic.com/legal/data-processing-addendum). A direct-contract Claude backup therefore conflicts with EU residency. OpenAI was not checked.
- The `eu` endpoint "strictly covers data residency within EU member states"; the United Kingdom and Switzerland "are excluded". Source: https://docs.cloud.google.com/gemini-enterprise-agent-platform/resources/data-residency (2026-12-01).
- Google retention defaults: prompt logging for abuse monitoring unless an exception is requested; in-memory and durable implicit caching on by default, up to 24 hours; Search grounding stores queries. Source: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/data-governance (2026-10-13).
- EU AI Act: the report cites only 2 Dec 2027. The Commission timeline also shows AI literacy since 2 Feb 2025, Article 50 transparency rules since 2 Aug 2026, and "New prohibitions + Article 50(2) transition" applying on 2 Dec 2026, which is today. Source: https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act.
- Article 26: deployers of high-risk systems keep automatically generated logs "of at least six months". That pulls against bodies "only by opt-in" with undecided retention. Silent model substitution on failover also has to be recorded per decision.
- GDPR basics are absent: the gateway's logs, Redis and Postgres hold personal data; a second provider is a new processor; a data-protection impact assessment and transfer assessment may be needed.
- Third parties in the prompt path: hosted routers are ruled out on that ground, then phase 2 adds per-token aggregators and phase 3 a GPU broker with a single clause on data handling.

### 8. Other points for the meeting

- No availability design for the gateway: replicas, zones, regions, what callers do when it is down. "Direct path closed" and "break-glass account" pull against each other.
- 12 Jun 2025: the report says "about three hours". Google's page header says the incident "ended at 2025-06-12 18:18", and "Vertex AI Online Prediction is full recovered as of 18:18 PDT". For Model Garden models that is about seven and a half hours.
- Bloomberg's published retry list is `[429, 400, 500, 502, 503, 520, 529]`. The only first-hand large adopter of the preferred pick retries on 400, against the report's rule.
- "Fail closed for spend caps and fail open for rate limits": Envoy Gateway documents a single `failClosed` switch on the rate limit service, default false, returning 500 when closed. Whether the two classes can differ on Agent Router is untested.
- Three gateways times nine tests in two weeks, while also "building the configuration below on the preferred one", by a team of unknown size.
- Evidence quality: the main evidence against the challenger is a competitor's review; the 10% regional premium, the 1.8x Priority price, GPU prices and break-evens are secondary or vendor figures; "about half" of Google facts came through an extraction tool; one pricing link carries `authuser=19`.
- Model prices are Developer API prices used inside a Vertex argument.
- TensorZero is ruled out on an unconfirmed archive report; the research notes say its README still answers "Is TensorZero production-ready? Yes". F5 is ruled out with no evidence in the report.
- The LiteLLM arm is the most complex design (Envoy edge, LiteLLM, Postgres, Redis, double counting) and is assigned to the least prepared scenario.

## Part B

### Visual versus report

| Where in visual | What it says | What the report says | Fix |
|---|---|---|---|
| Overview, `SCORE` row 5 and caption | `['Open-source gateway you run on GKE','y','y','y','y']`; "Only software you run yourself passes all four." | No such scoring. Table: Agent Router "OpenAI/Anthropic ingress only", quotas "new in v1.3"; agentgateway "limits per instance; health checks paid" | Mark "to prove in the proof of concept" |
| Overview, `SCORE` row 2 | API Gateway model routing, spread load: "Partly" | "decides only on model name with no weights or error-triggered failover" | "No" |
| Overview, `SCORE` row 3 | GKE Inference Gateway, no lock-in: "Yes" | "Open API, managed implementation"; "Low for the API" | "Partly" |
| Overview, `SCORE` row 4 versus `GOOGLE.capacity` | Lock-in "n/a" in one place, meter 2 of 5 in the other | No rating given | Align |
| Overview, quote | "every Gemini model failed together for 1h58m" | Lead adds "on the global endpoint and US regions"; body says "elevated errors" | "all Gemini models returned elevated errors on the global endpoint and US regions" |
| Overview, fact card | "1 pool ... Spreading traffic across projects adds no capacity." | "a reading of the documentation, not a tested result"; also "a ladder of separate pools" | Add the caveat; drop "1 pool" |
| Capacity, ladder rungs 1 to 4 | Fixed order | "the ordering is this report's synthesis" | Add the caveat |
| Capacity, endpoint table | "About 10% more" for multi-region and for single region | "Regional endpoints also cost about 10% more" from AI Business Weekly | Add "secondary source"; do not split by type |
| Capacity, endpoint table | Single region: "Stays in region" | Residency stated only for `us` and `eu` | Source it or remove |
| Capacity, `SURV` | Direct second provider and own GPUs "Answers" under "Google Cloud API incident" and "account suspension" | Not claimed. Gateway and callers run on GKE | Footnote "if the gateway and callers still run" |
| Capacity, `SURV` | "Another Gemini pool": "Down too" on 27 Feb 2026 | "would not have helped", yet "global endpoint and US regions" | "Partly; EU not listed as affected" |
| Capacity, `SURV` | Priority header "Answers" under contention | "downgrades to Standard only when no spare capacity exists" | "Partly" |
| Capacity, incident text | "Pay-as-you-go customers saw 429s" | "saw mainly 429s" | Add "mainly" |
| Google, `capacity` and `armor` status | "Generally available" | No launch stage given | Source it or remove |
| Google, `capacity` cost | "$2,700 per unit per month" | "a global GSU"; throughput per GSU "not retrieved" | Add both qualifiers |
| Google, `armor` | "Screens up to 65,536 tokens" | "up to 65,536 tokens for injection" | Add "for injection" |
| Google, `apigw`; Landscape, `apigw` | "cannot reach a non-Google backup"; "Cannot reach a non-Google model" | "Routing targets only Model Garden models", which include Claude, Grok and GPT | "cannot reach a model outside Google's platform" |
| Google, `apigw` and `agentgw` cost | "Not researched in detail. The blocker is capability, not price." | Not in report | Label as editorial |
| Google, heading | "Six products" | Apigee plus "Four other Google pieces" | "Five products and Vertex's capacity features" |
| Landscape, `router` plus | "About 2 ms overhead in an independent test" | "Broadcom's VMware team measured 2 ms ... against 14.3 s of upstream latency" | "in a Broadcom test" |
| Landscape, `router` plus and timeline 23 Jun | "a stable API" | "a stable `v1beta1` API" | Add "v1beta1 core" |
| Landscape, `router` team | "token quotas with Redis (new in v1.3)" | `QuotaPolicy` "complete" only in v1.3; token limits existed earlier | "complete only in v1.3" |
| Landscape, `agw` minus | "One independent test found the failing request was not retried" | Review "written by a competing gateway vendor and should be read as such" | "A competitor's review found" |
| Landscape, `agw` minus; Choose, `agw` | "monthly releases and breaking changes"; "monthly breaking changes" | "minors ship roughly monthly and v1.6.0 alone had five breaking changes", competitor source | Reword with source |
| Landscape, `agw` team and minus; Choose, `agw` accept | "Limits are per gateway instance"; global rate limit "in the paid tier" | Solo lists bring-your-own global rate limiting as open source; "the sources conflict" | Add "sources conflict" |
| Landscape, `agw` plus | "the broadest open feature set in its family" | "broader than Agent Router's"; Higress and APISIX add semantic caching | Use the report's wording |
| Landscape, `litellm` plus | "The only maintained open option where an unmodified Google GenAI SDK client gets ... cross-provider fallback" | "LiteLLM and Bifrost accept native Gemini requests and translate them"; visual's own table gives Bifrost Yes and Yes | Reword |
| Landscape, `litellm` minus | "About 110 requests a second on three cores" | "with logging on three cores" | Add "with logging on" |
| Landscape, `bifrost` security | "unauthenticated remote code execution" | "with management authentication off by default" | Add the condition |
| Landscape, `portkey` minus | "Acquired on 29 May 2026 and rebranded" | Acquisition closed; no rebrand stated | Drop "rebranded" |
| Landscape, plus lines | "A capable open routing core"; "Mature API gateway with a wide plugin catalogue"; "Fastest to start"; "Nothing to operate" | None in report | Remove or label |
| Landscape, timeline 10 Sep | "renamed Agent Router and moves foundations" | Rename date only | Add to report (true) or drop |
| Landscape, timeline 1 Dec | "serving retired Gemini model IDs from their replacements" | "serves Developer API requests" | Add "on the Developer API" |
| Landscape, "Also ruled out" | Helicone: "relicensed to GPL-3.0, no functional commits since July 2025" | One secondary source | Add "secondary source" |
| Landscape, "Also ruled out" | F5 | Named twice, no evidence | Cite or drop |
| Landscape, family card | "Policy as CRDs on a proxy. No database." | Token limits "require Redis"; "no SQL database on the request path" | "No SQL database; Redis for limits" |
| Choose, verdict label | "Run this in production" | "Proof-of-concept three candidates" | "Lead candidate" |
| Choose, note | "Whatever the answer, run all three"; "no independent comparison of them" | "run the shortlisted candidates"; comparison gap is between Agent Router and agentgateway | Use the report's wording |
| Choose `router` prove versus Failover triggers | "429 and 5xx are added" versus "Only ... 429, 503" | Same inconsistency in the report | Pick one |
| Failover, mid-stream case | "(a 504 on Agent Router) and retries" | "mid-stream it returns 504" | Drop "and retries" |
| Failover, health card | "A starting point to tune: 60-second window ..." | "one vendor's illustrative settings ... rather than a measured recommendation" | Add the source |
| Failover, "Stays inside Gemini" | "an exact inventory of your remaining dependence on Google" | Said of "aliases that opt out" | "dependence on Gemini-only features" |
| Architecture, `fb` | "The serving model is returned in every response." | A recommendation, not a product capability | "must be returned" |
| Self-hosted, cost card | "$3,205" at $4.39 an hour beside "$14,054" and "$20,075" | Same figures; the last implies $1,825 per GPU-month, about $2.50 an hour | Footnote the different price bases |
| Self-hosted, connectivity | "about $24 for an uncached 200 GiB pull" | "on prices from one secondary report" | Add |
| Self-hosted, intake | Image volumes "are the delivery path that is both node-cached and verifiable" | "that one 2026 paper finds" | Add |
| Self-hosted, vector table | AlloyDB "When scale demands it" | Google's performance claims are "vendor claims" | Add |
| Roadmap, chart | Phase 1 bar spans one month; phase 3 starts at M6 | "Weeks 1 to 6"; "Months 5 to 10" | Fix widths |
| Roadmap, `p2`; Questions, Q7 | Omit "upgrade load tests", "reserved or on-demand terms", "image-volume viability" | Present | Add |
| Questions, callout | Three unknowns | Also "Google's own pages conflict on whether it has a ramp limit" | Add |
| Footer | "Figures are list prices and documentation values" | Several are secondary or vendor figures | Soften |

### Contradictions inside the report

1. Lead: "every Gemini model failed together". Body: "produced elevated errors on the global endpoint and US regions".
2. "Multi-region routing ... would not have helped in the first case" versus the same sentence's scope, "global endpoint and US regions".
3. "a stable `v1beta1` API" versus "the only option with a generally available, SemVer-stable Kubernetes API".
4. "the only actively maintained open option that both translates native Gemini ..." and "LiteLLM is the only maintained open option that does it" versus "LiteLLM and Bifrost accept native Gemini requests and translate them to other providers".
5. Heading "policy as CRDs, no database" versus "require Redis plus rate limiting enabled".
6. Table "`v1alpha1` and monthly breaking changes" versus prose "minors ship roughly monthly and v1.6.0 alone had five breaking changes".
7. "verify before dismissing it" versus "Helicone's gateway and TensorZero are ruled out on project health".
8. "Gravitee, F5 and TrueFoundry are ruled out" with F5 never discussed or cited.
9. Priority PayGo "has no ramp-up period per the current docs" versus "Google's own pages conflict on whether it has a ramp limit".
10. Week 0 to 1: Provisioned Throughput "has to be bought there". Phase 2: buy it "once four to eight weeks of real traffic data exist". Phase 1 still lists a "Gemini capacity ladder" whose first rung it is.
11. "bound to one project, region, model and version" versus "Google's table lists a global GSU".
12. "Six weeks", "Week 0 to 1" and table "Weeks 1 to 6". Also "two to three weeks" of proof of concept versus "Weeks 1 to 3".
13. "429 and the 5xx range must be added deliberately" versus "Triggers are ... only: 429, 503, connection failure and time-to-first-token timeout".
14. H100 at "$4.39 per hour", then "$3.04", then "$20,075 for eleven peak-sized GPUs" (about $2.50 an hour).
15. "Routing targets only Model Garden models" plus "Model Garden lists Anthropic Claude, xAI Grok and OpenAI GPT 6.x" versus "cannot reach a non-Google model".
16. "Lowest: CRDs in Git, Envoy data plane" versus "tightly coupled to specific Envoy Gateway and Gateway API versions".
17. Hosted routers ruled out "because each puts a third party in the prompt path" versus phase 2 "aggregators such as Parasail".
18. Phase 1 "one evaluated non-Google fallback" versus phase 2 "evaluation gate for fallbacks" and "Who owns those evaluation sets is an organisational decision".
19. "the project has no enterprise tier" versus "whether a finance-facing console justifies a commercial tier".
20. Tyk marked down because it "licenses the community edition under AGPL-3.0"; Redis, required by the preferred pick, gets no licence note.

## Part C

Ranked by likelihood of challenge. Each line gives the statement, then the defensible version.

1. "Agent Router ... as the preferred long-term edge." Defensible: Agent Router is the lead candidate on governance and core-API stability; its quota API is still `v1alpha1` and was completed on 18 Nov 2026, so the preference holds only if the quota tests pass.
2. "No Google-native product gives you [all four] at the same time." Defensible: Apigee does the first three for about $53,000 a year per region at 10M calls a month; we reject it for the cost floor, Google-specific policy code and shared fate with Google's API layer.
3. "Own the gateway" (implied: cheaper or safer than buying). Defensible: we have not costed ownership; we need a named owner, an on-call rota and a Redis service before this is a fair comparison with a managed product.
4. "every Gemini model failed together ... Provisioned Throughput customers included." Defensible: on 27 Feb 2026 all Vertex Gemini models returned elevated 429 and 503 errors for 1h58m on the global endpoint and US, Montréal and São Paulo regions, Provisioned Throughput included; EU regions are not listed as affected.
5. "The first backup model should sit on a different provider's control plane." Defensible: only a direct second provider survives a Google API-layer incident, provided our gateway on GKE survives it too, the backup account has raised limits in advance, and residency allows it.
6. "Six weeks put two teams behind a keyless, metered gateway." Defensible: six weeks is my own estimate; it assumes Vertex, OpenAI-format calls, a GKE version with Gateway API v1.6, a signed second-provider contract and one team's evaluation set.
7. "two supply-chain compromises and more than 25 CVEs in 2026" (LiteLLM). Defensible: LiteLLM's own post-mortems confirm two compromised releases and Thoughtworks counts more than 25 CVEs, yet Thoughtworks still rates it Trial, above agentgateway; Agent Router has one published advisory and far less scrutiny.
8. "extra projects ... add ... no baseline capacity." Defensible: Google's page sets the pay-as-you-go baseline per organisation, so more projects should not raise it; we have not tested this and will confirm with the account team.
9. "The calls that can safely fail over ... are plain chat ..., single-turn tool calls and schema-tested structured output." Defensible: those calls can fail over only after the owning team has tested them on the backup model, including parameters the backup rejects, such as a temperature below 1 on current Claude models.
10. "the two-tier shape is forced by the constraints." Defensible: Google's multi-cluster inference routing cannot target clusters outside GKE, so external GPUs are reached as ordinary HTTPS backends; whether we run a second gateway tier depends on how the provider delivers capacity.
