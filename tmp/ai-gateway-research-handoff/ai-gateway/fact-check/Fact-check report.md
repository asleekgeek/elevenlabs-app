# Fact-check report: AI gateway options on GKE

The recommendation survives: run a self-hosted open-source gateway on GKE. Agent Router is now the lead candidate to prove in the proof of concept, with three preconditions, and the first phase takes eight to ten weeks, not six.

## How the check ran

On 2 December 2026 five independent reviewers read the report with a sceptical brief. Four took one part each and checked every claim against primary sources: vendor documentation, price pages, release notes, incident reports and security advisories. The fifth attacked the ten central claims and checked internal consistency. Corrections are applied in place. Change log: `06-corrections-applied.md`. Original: `report-before-fact-check.md`.

## Verdicts per reviewer

| Reviewer | Wrong | Outdated | Imprecise | Unsupported | Missing | Confirmed | Could not verify |
|---|---|---|---|---|---|---|---|
| 01 Google and Gemini | 1 | 2 | 10 | 1 | 12 | 30 | 6 |
| 02 Kubernetes-native gateways | 2 | 2 | 12 | 1 | 10 | 35 | 10 |
| 03 LLM-native, hosted, omissions | 1 | 2 | 9 | 2 | 10 | 47 | 8 |
| 04 Plan, self-hosted, roadmap | 2 | 1 | 16 | 1 | 14 | 49 | 21 |
| Total | 6 | 7 | 47 | 5 | 46 | 161 | 45 |

Reviewer 05, the red team: of ten central claims, none stood untouched, seven needed a caveat and three were wrong. It also found 20 internal contradictions.

We applied 136 findings, softened 13 unverified claims and left out 28 findings, mostly nice-to-know additions.

## Corrections that change a recommendation or a headline number

Each line gives what we said, then what is true.

1. Agent Router is the preferred long-term edge, with no install caveat. GKE manages the Gateway API CRDs at v1.5.0 and reverts manual changes; Agent Router v1.2 and v1.3 need v1.6.1. This check is now gate zero. [GKE](https://docs.cloud.google.com/kubernetes-engine/docs/how-to/gatewayclass-capabilities), [compatibility](https://theagentrouter.ai/docs/compatibility)
2. No advisories surfaced for Agent Router or agentgateway. They published 24 (5 High) and 12 (1 High) in 2026; run only patched releases. [Agent Router](https://github.com/theagentrouter/agent-router/security/advisories), [agentgateway](https://github.com/agentgateway/agentgateway/security/advisories)
3. `QuotaPolicy` gives teams token budgets. It is `v1alpha1`, caps spend per upstream and fails open by default; per-team limits use `BackendTrafficPolicy` with Redis. [QuotaPolicy](https://theagentrouter.ai/docs/capabilities/traffic/quota-policy)
4. Agent Router has no paid tier. The repository has no open-core split, but Tetrate sells enterprise editions. [Tetrate](https://tetrate.io/faq)
5. agentgateway has per-key budgets. Not in the open Kubernetes build. [Solo](https://docs.solo.io/agentgateway/kubernetes/2026.11.1/documentation/about/overview/)
6. LiteLLM has one vulnerability on CISA's exploited list. It has three, plus seven later advisories, and the most severe fixes now reach Enterprise customers first; pin to LTS or current stable. [CISA](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?field_cve=CVE-2026-42271), [advisories](https://github.com/BerriAI/litellm/security/advisories), [registry](https://docs.litellm.ai/blog/litellm-private-registry)
7. Bifrost has one high-severity advisory. It has three, one a Critical unauthenticated remote-code-execution path; it stays in reserve under the same security review. [Bifrost](https://github.com/maximhq/bifrost/security/advisories)
8. On 27 February 2026 multi-region routing would not have helped. It hit the global endpoint and the Montréal, São Paulo and US regions for 1 h 58 min; no EU location was listed, so an EU pool may be the cheapest first backup where residency allows. [incident](http://status.cloud.google.com/incidents/41E5S3mkTGDfkZuJZH5k)
9. The 12 June 2025 outage lasted about three hours. For Model Garden models it lasted about 7.5 hours. [incident](https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW)
10. Priority PayGo's 1.8x price is second-hand and its ramp limit unclear. Google's price page says 1.8x; there is no ramp limit, and every organisation gets 10M or 50M TPM per model at once. [Priority PayGo](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/priority-paygo)
11. Apigee needs a Comprehensive environment, about $4,400 a month. Intermediate also qualifies, so the floor is $30,000 to $53,000 a year per region; still ruled out. [policies](https://docs.cloud.google.com/apigee/docs/api-platform/reference/policies/reference-overview-policy), [pricing](https://cloud.google.com/apigee/pricing)
12. IAM closes the direct path to Gemini. IAM alone does not: use `constraints/gcp.restrictServiceUsage`, an egress deny for `generativelanguage.googleapis.com`, then an IAM audit. [restrict services](https://docs.cloud.google.com/organization-policy/restrict-services), [API keys](https://ai.google.dev/gemini-api/docs/api-key)
13. Override temperature per target. From Gemini 3.6 the sampling parameters are deprecated and ignored; strip them toward Gemini and set them toward the fallback. [Gemini 3.6](https://aistudio.google.com/docs/whats-new-gemini-3.6)
14. A standby H100 costs $3,205 a month and breaks even at 11% to 41% of capacity. It costs $2,200 to $3,200, and at $4.39 an hour break-even is about 35% or never. [GPUwerk](https://gpuwerk.com/blog/h100-h200-b200-rental-prices), [gpucompare](https://gpucompare.com/price-index), [Lium](https://lium.io/blog/cost-per-million-tokens-self-host-vs-api)
15. Six weeks to the first milestone. Eight to ten from a December start: the author's estimate, with four outside dependencies and four measurable exit criteria. Reviewer 04, row 6.

## What was confirmed

- No Google-native product meets all four requirements.
- The Standard PayGo tier table, and that Provisioned Throughput is bound to one project, location, model and version. PT customers received 503s on 27 February 2026.
- LiteLLM's two supply-chain compromises in 2026.
- Agent Router's foundation governance and maintainer spread.
- Portkey, Helicone and OpenRouter were acquired; TensorZero was archived.

## Say aloud as unverified

- GPT 6.x on Model Garden's global endpoint.
- Off-peak PayGo details.
- A Gateway API v1.6 bundle on GKE 1.36: one third-party report only.
- The Vertex retirement date of `gemini-3.6-flash`, and Vertex handling of the deprecated sampling parameters.
- Whether an agentgateway retry moves to the next priority group.
- Whether the endpoint picker returns 429 or 503 under saturation.
- Whether Agent Router's images are signed.
- "More than 25 CVEs" for LiteLLM is Thoughtworks' count.
- That extra projects add no tier capacity is a documentation reading, not a test.
- The eight-to-ten-week estimate has no published precedent.
