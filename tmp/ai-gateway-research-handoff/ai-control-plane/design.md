# Design: Federated AI Control Plane

| | |
| --- | --- |
| Status | Draft for review |
| Date | 1 December 2026 |
| Sources | *AI Control Plane Tour* video (11 chapters, 22m 17s, narration transcribed in [tour-transcript.md](tour-transcript.md)) and *AI Control Plane Study Guide* (27 Nov 2026) |
| Scope | Vendor-neutral reference design, plus a concrete application to this repository (section 12) |
| Diagrams | [architecture.svg](diagrams/architecture.svg), [lifecycle.svg](diagrams/lifecycle.svg), [elevenlabs-gateway.svg](diagrams/elevenlabs-gateway.svg) (Mermaid sources alongside) |

Product names in section 10 were fact-checked against primary sources on 27 November 2026. They change roughly monthly; re-verify before quoting externally.

---

## 1. Problem

Enterprises are connecting LLM agents to business systems by wrapping existing APIs (increasingly as MCP servers) and handing them to models. That gives protocol interoperability and nothing else. An MCP wrapper answers *how to call* a system. It does not answer:

- whether the answer is semantically correct, or the source data current;
- whether this user may see each record, or this agent may perform this action;
- whether retrieved content carries a prompt injection;
- whether the action is reversible, and whether we can later prove why it happened;
- whether two systems agree on what "customer" or "revenue" means.

Left to the model, those questions turn the model into an **accidental policy engine and transaction coordinator**: probabilistic, unauditable, and steerable by any text it reads.

The two failure modes at either extreme:

1. **The "god gateway"**: one central component that owns every business rule. It becomes the bottleneck and silently turns into a second system of record.
2. **Bot-per-team**: every team ships its own chatbot with its own keys and direct API access. No shared identity, policy, audit or spend control; shadow clients bypass everything.

## 2. Goals and non-goals

**Goals**

- A single, deterministic enforcement point for all model traffic and all tool traffic.
- Effective permission computed as the **intersection** of user, agent, application and tool authority, with full attribution along the identity chain.
- Capabilities exposed as typed, owned, versioned business operations with an explicit risk tier.
- Answers grounded in authoritative sources, trimmed by permission before the model sees them, interpreted through governed definitions, and returned with provenance.
- One trace per request, from admission to action, sufficient to replay any answer months later and to allocate cost.
- Portability across Azure, Google Cloud, AWS and on-prem by building on open seams (MCP, OpenAPI, OAuth/OIDC + RFC 8693, OpenTelemetry, OPA/Cedar, SPIFFE, A2A).

**Non-goals**

- Making every enterprise system available to AI. The goal is the *right* capabilities, for the right identity, purpose and context, under auditable policy.
- Centralising business logic or data. Domains keep ownership of truth and of their capabilities.
- Autonomy as a starting point. Automation is earned one rung at a time (section 11).

## 3. Principles

| # | Principle | Design consequence |
| --- | --- | --- |
| P1 | **MCP is a protocol, not the architecture.** | MCP is the capability interface. It is not the source of truth, identity system, semantic layer, policy engine or transaction manager. Each of those is a separate component. |
| P2 | **The model proposes, policy decides.** | Every tool call the model emits is a *proposal*. A deterministic PDP returns `allow`, `pause` (obligation: approval) or `deny`. No model, of any size, makes an access-control decision. |
| P3 | **The gateway governs access; domains own truth.** | Systems of record remain authoritative. The platform holds traces, caches and indexes, never canonical business state. |
| P4 | Federated, not centralised. | Governance (identity, policy, registry, observability) is central. Capabilities, semantic models and domain agents are owned by domain teams. |
| P5 | Reading is separate from acting. | Every capability has a tier (0–5). Each step up requires more evidence, approval and a rollback path. |
| P6 | Untrusted by default. | Clients, retrieved documents, tool outputs, tool *descriptions*, other agents' outputs and long-term memory are all untrusted input. The primary control against injection is that injected text cannot widen the envelope or bypass the PDP. Detection is a secondary, probabilistic layer. |

## 4. Reference architecture

![Reference architecture](diagrams/architecture.svg)

Nine layers sit above the systems of record. Six are in the request path; three cut across all of them.

| # | Layer | Owns | Owner (federated model) | If skipped |
| --- | --- | --- | --- | --- |
| 1 | Experience | Where people and apps ask: chat, IDE, collaboration tools, business apps. Untrusted until admitted. | Product teams | Shadow clients talk straight to models and tools, bypassing every control. |
| 2 | AI access gateway | Admission, policy enforcement, tool mediation, context envelope, routing, quotas, inspection, audit. The PEP. | Platform team | Bot-per-team, per-team keys, no shared policy or spend control. |
| 3 | Agent runtime | Classify, plan retrieval, interpret semantically, propose tool calls, delegate, hold state, drive approval workflows. **Proposes; never authorises.** | Platform (runtime) + domains (agents) | Orchestration leaks into prompts; the model becomes the policy engine. |
| 4 | Context and retrieval | Permission-trimmed search with provenance, version and freshness. | Platform (pattern) + domains (sources) | Superseded or unauthorised content reaches the model. |
| 5 | Capability plane | Typed, versioned business operations and domain agents (MCP / OpenAPI), curated once in a registry and reused by many agents. | Domain teams | Raw APIs and generic pass-through tools; the model can misuse anything the API allows. |
| 6 | Semantic layer | Governed entities, metrics, relationships, time semantics, source authority, RLS behaviour. | Domain data owners | Agents improvise definitions from raw tables and return confident, inconsistent numbers. |
| 7 | Identity and authorization *(cross-cutting)* | Human, agent, application and workload identity; delegation; the intersection rule. | Identity team | One broad service account; attribution lost; access over-granted. |
| 8 | Governance and security *(cross-cutting)* | Classification, DLP on the way *out*, injection defence, threat detection, SOC feed, red teaming. | Security | Access checked at the source but not on egress; exfiltration and attacks unseen. |
| 9 | Observability and economics *(cross-cutting)* | One trace per request; quality, safety, latency and cost metrics; cost allocation. | Platform + FinOps | No incident evidence, no attribution, no proof of why an answer was produced. |
| – | Systems of record *(foundation)* | Authoritative data and transactions. | Domain system owners | The AI platform quietly becomes a second system of record. |

Two structural rules make the diagram load-bearing rather than decorative:

- **Every tool call re-enters the gateway.** The runtime never holds credentials to the capability plane. It emits a proposal; the gateway authorises, mints the downstream token and executes.
- **PEP/PDP split.** The gateway is the policy *enforcement* point. The decision is made by a separate, deterministic PDP (OPA, Cedar, OpenFGA, or a cloud equivalent) so that policy is code, versioned, testable and portable.

## 5. The AI gateway

Calling it an "API gateway" understates the job. It performs six functions on every request.

| # | Function | Must do | Must never do |
| --- | --- | --- | --- |
| 1 | Identity-aware admission | Authenticate user and client, attach the agent identity, mint the correlation ID. | Admit an unknown client or a shared key. |
| 2 | Policy enforcement | Evaluate user, agent, app, capability, classification, purpose, environment, risk, time via the PDP. | Ask the model whether a call is allowed. |
| 3 | Tool mediation | Expose a curated, typed allowlist per agent; mint a delegated token per downstream tool. | Expose a whole MCP server, a generic pass-through tool, or forward the caller's token. |
| 4 | Context orchestration | Classify first; build a minimal context envelope. | Forward the whole conversation and every tool description. |
| 5 | Model and cost routing | Send each task to the cheapest safe route. | Let any model make an access-control decision. |
| 6 | Full observability | Trace request → classification → context → model calls → tool selection → authz decisions → tool I/O → answer → approval/action. | Leave gaps that prevent replaying an answer. |

### 5.1 Context envelope

Classification runs *before* the main reasoning model sees the request, using rules or a small classifier constrained to a fixed taxonomy: conversational knowledge, document retrieval, structured analytics, operational lookup, recommendation, transaction, multi-step process, high-impact action.

The gateway then computes the envelope from identity, purpose and class. The model consumes it; it can never widen it.

```json
{
  "request_id": "req_8f21",
  "subject": { "user_id": "u_1042", "department": "sales", "tenant_id": "t_acme" },
  "purpose": "customer_account_review",
  "authorized_domains": ["crm", "contracts"],
  "data_classification_ceiling": "internal",
  "time_scope": { "from": "2026-01-01", "to": "2026-11-25" },
  "allowed_operations": ["read"],
  "authoritative_sources": ["crm.production", "contract_registry"],
  "requires_provenance": true,
  "requires_human_approval": false
}
```

Implementation notes:

- Treat the envelope as a signed, immutable object (e.g. JWS) carried on every downstream call, so tools and retrieval can enforce it independently rather than trusting the runtime.
- The tool list presented to the model is *derived from* the envelope (`authorized_domains` × agent allowlist × `allowed_operations`), not from whatever the MCP server advertises. This also shrinks prompt size and the injection surface.

### 5.2 Model and cost routing

| Request needs | Route to |
| --- | --- |
| Classification | Rules or a small model |
| Extraction, summarisation | Cheap model |
| Ambiguous cross-domain reasoning | Strong reasoning model |
| Structured analytics | Model writes a query against the semantic layer; the semantic layer computes |
| Calculations | Deterministic code |
| Access-control decisions | Policy engine. Never a model. |
| High-impact action | Human approval |

### 5.3 Caching without bypassing authorization

Hard rule: **a cached answer must never reach someone who could not have produced it.**

Cache key components and what dropping each one breaks:

| Component | If dropped |
| --- | --- |
| tenant, user/entitlement set, agent, application/channel (its ceiling), purpose | **Authorization bypass**: an answer built from permissions the requester lacks. |
| normalized query | Different questions share one answer. |
| source version, freshness boundary | Stale answers (correctness, not a breach). |

Cache classes must be handled differently: broadly reusable, user-specific, permission-sensitive retrieval, time-sensitive operational, and action/transaction results (generally never cached). The key is defence in depth, **not** the control: re-run the authorization check on every hit.

### 5.4 Observability

One OpenTelemetry trace per request, correlation ID minted at admission. Suggested span tree (GenAI semantic conventions where they exist, custom attributes where they don't yet):

```
request (correlation_id, user, client, agent, tenant)
├─ classify (class, domains, classifier_version)
├─ envelope.build (envelope_hash)
├─ retrieval.plan
├─ tool.propose (capability, params_hash)
│  └─ policy.decide (decision, tier, failed_authority, policy_bundle_version)
│     └─ approval (approver, approved_hash)        # only when paused
├─ tool.execute (token_type=obo|agent, source_system, rows, latency)
├─ output.validate (schema_ok, injection_score, dlp_action, provenance)
├─ llm.generate (model, input_tokens, output_tokens, cost)
└─ answer (citations, unsupported_claims)
```

Metrics:

- **Quality:** grounded-answer rate, citation completeness, retrieval precision/recall, unsupported-claim rate.
- **Safety:** authorization denials (by failing authority), injection detections, approval frequency, time to recover from failed actions.
- **Operations and cost:** tool-call success, time to answer, tokens by agent / department / model / use case, cache hit rate, **cost per successful task**.

## 6. One request, end to end

![Request lifecycle](diagrams/lifecycle.svg)

Question: *"Which services is customer X buying from us today?"* Eleven steps; **six are deterministic code, four involve a model, one is a human.** Every step that enforces something is code.

| # | Step | Actor | What happens |
| --- | --- | --- | --- |
| 1 | Admit | Code | Authenticate user and client, attach agent identity, mint correlation ID. Unknown clients rejected here. |
| 2 | Classify | Model (small) / rules | Fixed taxonomy only. Result: operational lookup, domains CRM + contracts. |
| 3 | Build envelope | Code | From identity, purpose, class. The model never widens it. |
| 4 | Plan retrieval | Model | Authoritative sources first, documents last. |
| 5 | Propose call | Model | Typed call from the allowlist: `list_active_contracts("C-4471")`. |
| 6 | Authorize | Code (PDP) | Intersect user ∩ agent ∩ app ∩ tool with class, purpose, tier. Here: `allow`, tier 1. |
| 7 | Approve | Human | Actions only. Tier 5, and tier 4 without a pre-approved scope, return `pause`. Approval binds to exact parameters. Skipped for this read. |
| 8 | Execute | Code | Typed tool runs with delegated identity; source applies its own row-level security. |
| 9 | Validate output | Code | Schema check, injection scoring, DLP against the channel ceiling, attach provenance and freshness. |
| 10 | Compose | Model | Grounded answer with citations; confirmed services kept apart from contracted, historical, proposed and inferred. |
| 11 | Record | Code | Seal the trace with tokens, cost, latency, decisions. |

## 7. Identity and authorization

### 7.1 The intersection rule

Effective permission is the **intersection** of four authorities, never their union. If any one says no, the call does not happen.

| Authority | Question | Example limit |
| --- | --- | --- |
| User | What may this human access? | A sales rep sees only accounts in their territory. |
| Agent | What is this agent technically allowed to do? | A read-only assistant cannot use action tools. |
| Application (channel) | What may this client request and display? | An unmanaged laptop may show internal data, not confidential. |
| Tool | What does this capability permit, for which purpose, with which approval? | `apply_approved_contract_amendment` runs only with a bound approval. |

Full rule:

```
Allow = user ∧ agent ∧ application ∧ capability ∧ classification
        ∧ purpose ∧ environment ∧ risk ∧ time
```

A Cedar sketch of the shape (illustrative, not a validated policy set; classification is modelled as an ordinal `Long`):

```cedar
// Tier 1-2 reads: every authority must agree. Default deny does the rest.
permit (principal is Agent, action == Action::"invoke", resource is Capability)
when {
  resource.tier <= 2 &&
  principal.allowlist.contains(resource) &&                // agent authority
  context.user.domains.contains(resource.domain) &&        // user authority
  context.channel.ceiling >= resource.classification &&    // application authority
  resource.purposes.contains(context.envelope.purpose)     // tool authority
};

// Actions: permitted only inside a pre-approved scope (tier 4) or with an approval bound to these exact params.
// When neither holds, the PEP maps the resulting deny + reason "approval_missing" to "pause".
permit (principal is Agent, action == Action::"invoke", resource is Capability)
when {
  resource.tier >= 4 && principal.allowlist.contains(resource) &&
  ( (resource.tier == 4 && context.scope_grant.covers) ||
    (context has approval && context.approval.hash == context.params_hash) )
};

forbid (principal, action, resource) when { resource.generic_passthrough };  // e.g. execute_sql
```

In a real deployment, OPA/Rego with partial evaluation or Cedar with a policy store both work; the important properties are default-deny, a reason code naming the failing authority (feeds the `authorization denials` metric), and the bundle version recorded in the trace.

### 7.2 The identity chain

`human user → client application → gateway → orchestrator → agent identity → tool → source system`

The system must be able to answer, per request: who started it; which app, agent and model handled it; which tools were called and under whose authority; whether each call was **user-delegated or agent-owned**; what data came back; what action resulted.

### 7.3 Delegated vs agent-owned

| Mode | When | Mechanism | User term in the intersection |
| --- | --- | --- | --- |
| Delegated | Default for reads on user-specific systems | OAuth on-behalf-of or RFC 8693 token exchange; source applies the user's own RLS | The user |
| Agent-owned | Background agents with no user | Distinct workload identity (SPIFFE, managed identity, IAM role) with a named owner, narrow scopes and a lifecycle | Replaced by the pre-approved scope and time window granted by the agent's owner |
| Shared service account | **Never** | – | Destroys attribution, over-grants |

Two hard rules: never pass the caller's token through to a tool (mint a token audienced for that downstream API), and be able to revoke one agent immediately without touching any other.

## 8. Capabilities, action tiers and MCP

### 8.1 Action tiers

| Tier | Capability | Default posture | Example | Guardrails |
| --- | --- | --- | --- | --- |
| 0 | Public or static | Automatic | Published product docs | Rate limits, basic audit |
| 1 | Internal read-only | Automatic, user-authorised | Active contracts for a customer the user may see | Delegated identity, RLS at source |
| 2 | Sensitive read-only | Automatic, stronger policy and logging | Invoice totals, employee records | Classification ceiling per channel, DLP on output, extra audit |
| 3 | Drafting or simulation | Automatic, clearly marked draft | Draft a contract amendment | Output labelled; nothing executes |
| 4 | Reversible, low impact | Confirmation or tightly scoped automation | Create a support case | User confirmation or pre-approved scope + window; undo path exists |
| 5 | Irreversible or high impact | Human approval, dual control, or prohibited | Change contracts, delete records, payments, access rights, external sharing, external commitments, prod infra | Approval bound to exact parameters, dual control, kill switch, full replay |

### 8.2 Tools as business operations

| Weak | Stronger |
| --- | --- |
| `execute_sql(query)` | `find_customer_by_external_id(id)`, `list_active_contracts(customer_id)`, `get_current_subscription(customer_id)` |
| `perform_any_crm_action(payload)` | `create_support_case(customer_id, category, description)` |
| `crm_request(method, path, body)` | All of the above, each with its own tier, scopes and registry entry |

Typed tools make intent explicit, so you can validate parameters, authorise per capability, enforce input limits, audit meaningfully and return results with provenance.

### 8.3 Approval bound to exact parameters

A tier-5 action is split into three capabilities, each with its own tier and approver:

1. `draft_contract_amendment(...)` – tier 3
2. `submit_contract_amendment_for_approval(...)` – computes `h = SHA-256(canonical_json(params))`, a human approves `h`
3. `apply_approved_contract_amendment(...)` – tier 5; executes only if `SHA-256(canonical_json(params)) == approved_h`

Worked case from the tour: the EUR 12,000 amendment is approved; the agent recalculates to EUR 48,000 before applying. Hash mismatch, so the PDP returns `pause` and the approval must be requested again. The agent cannot change an approved action without a new approval. Canonicalisation (RFC 8785 JCS or equivalent) matters: without it, key order or whitespace changes break legitimate approvals.

### 8.4 MCP onboarding checklist

Before any MCP server is reachable by any agent:

- [ ] Listed in **your own** curated registry (implement the MCP Registry API; do not trust the public registry, which is barely moderated)
- [ ] Named owner; publisher and provenance metadata
- [ ] Versioned tool schemas
- [ ] Tool-level allowlists per agent
- [ ] Authentication requirements and required scopes per tool
- [ ] Data classification per tool; read / write / delete classification
- [ ] Rate and volume limits; audit requirements
- [ ] Security review
- [ ] **Change control for tool descriptions**
- [ ] Kill switch and incident procedure

Tool metadata is a security input. Models read names, descriptions, schemas and annotations, and descriptions can steer behaviour. Review a description change like a prompt change or a code change. Treat server-supplied annotations (`readOnlyHint`, `destructiveHint`) as untrusted claims; the tier lives in **your** registry. Pin tool-description hashes at onboarding and alert on drift.

## 9. Data, provenance and semantics

### 9.1 Authoritative sources first

For "which services is customer X currently buying?", the retrieval plan is fixed:

1. CRM customer record
2. Active subscription or contract system
3. Billing or entitlement system
4. Approved account documents, for explanatory context only

The answer separates five kinds of item: **confirmed active** (the answer), **contracted, not yet active** (listed separately), **historical** and **proposed/discussed** (listed as excluded), **inferred from unstructured material** (flagged, never stated as fact).

The "search everything" alternative mixes mentions with facts: a proposal reads like a purchase, an expired agreement looks current, a meeting note about "maybe GPU hosting" sits beside real contracts. That is a data-governance problem, not an MCP problem.

### 9.2 Permission trimming at retrieval time

Apply the user's permissions as a query-time filter on every search so only authorised content reaches the model. Keep indexed ACLs in sync with the source; a stale ACL is a leak path. Never retrieve broadly and rely on the model to hide passages.

Per-document metadata required: source URI; site/library/folder; author and owner; created/modified; sensitivity label and retention; ACLs and group membership; version and effective date; business domain and document type; approval status; current vs superseded; section/page location.

### 9.3 The semantic layer is not optional

| Term | Valid but conflicting definitions | What governance fixes |
| --- | --- | --- |
| Active customer | Invoice in 12 months; active contract today; usage in 30 days | One rule, owner, time anchor, authoritative system |
| Revenue | Recognised (ASC 606 / IFRS 15) vs bookings vs billings vs cash | Approved calculation, currency/period rules, meaning per report |
| Churn | Non-renewal; usage to zero; seat reduction | Counting event, grace period, customer vs revenue churn |
| Active service | Contracted; provisioned; billed this month | Status taxonomy, effective/end dates, superseded handling |
| Pipeline | All open; stage 3+; probability-weighted | Stage definitions, dimensions, RLS |

The agent formulates the question; the semantic model constrains what it means. Agents query governed semantic models (Cube, dbt Semantic Layer, LookML, Power BI semantic models), never raw tables.

## 10. Platform mapping

The design is identical everywhere; only products change.

| Capability | Azure | Google Cloud | AWS | Open source / 3rd party |
| --- | --- | --- | --- | --- |
| AI gateway | AI Gateway; APIM AI gateway capabilities | Apigee, Agent Gateway | API Gateway, AgentCore Gateway | Agent Router (ex-Envoy AI Gateway), agentgateway, Kong AI Gateway, LiteLLM, Portkey, APISIX |
| Tool / MCP / agent registry | API Center, Foundry tool catalog, Agent 365 | Agent Registry; Apigee API hub | AWS Agent Registry (AgentCore) | Private registry on the MCP Registry API; Backstage / Port |
| Agent runtime | Foundry Agent Service, Agent Framework | Agent Runtime (Gemini Enterprise Agent Platform), ADK | AgentCore Runtime, Strands | LangGraph, OpenAI Agents SDK, Pydantic AI |
| Durable workflow + approvals | Logic Apps, Durable Functions | Workflows, Application Integration | Step Functions | Temporal; n8n |
| Agent / workload identity | Entra Agent ID, managed identities | Agent Identity, WIF | IAM roles, AgentCore Identity | SPIFFE/SPIRE, Keycloak |
| Delegated access | Entra OBO | Agent Identity auth manager (3LO) | AgentCore Identity (OBO, token vault) | RFC 8693 via Keycloak / Okta |
| Policy decision | Conditional Access for agents + APIM policies + OPA/Cedar | IAM Conditions, Agent Gateway policies | AgentCore Policy, Verified Permissions (Cedar) | OPA, Cedar, OpenFGA |
| Trimmed retrieval | Foundry IQ (AI Search) | Agent Search | Bedrock Knowledge Bases, OpenSearch | OpenSearch, pgvector + ACL filters |
| Semantic layer | Power BI semantic models, Fabric IQ (preview) | Looker | Quick Sight Topics (BI-scoped); Cube / dbt over Athena or Redshift | Cube, dbt Semantic Layer |
| DLP | Purview | Sensitive Data Protection | Bedrock Guardrails (inline), Macie (S3 discovery) | Presidio, gateway DLP |
| Injection / content safety | Content Safety (Prompt Shields) | Model Armor | Bedrock Guardrails | NeMo Guardrails, Llama Guard, Prompt Guard 2 / LlamaFirewall |
| Tracing + evaluation | Foundry tracing + evaluations | Agent Observability / Evaluation, Cloud Trace | AgentCore Observability + Evaluations | OpenTelemetry, Langfuse, Arize Phoenix |
| Cost allocation | Cost Management | Billing budgets | Cost Explorer + tags | OpenCost, gateway token accounting |

Amazon Kendra is excluded deliberately (maintenance mode since 30 June 2026, closed to new customers 30 July 2026).

**Portable seams:** MCP (agents ↔ tools), OpenAPI (business APIs), OAuth 2.0 / OIDC / RFC 8693 (delegated identity; Entra uses its own OBO), OpenTelemetry GenAI conventions (still maturing), OPA / Cedar (policy as code), SCIM + SAML/OIDC (people lifecycle; SCIM for agents is still an IETF draft), SPIFFE (workload identity), A2A (agent-to-agent).

## 11. Adoption roadmap

| Phase | Deliverables |
| --- | --- |
| 1. Discover and govern | Inventory of AI workloads, agents and data sources; capability catalog; identity and access model; risk classification; approved patterns; use-case shortlist; baseline observability and cost model. |
| 2. Platform foundation | Identities for people, agents, workloads; gateway in front of model and tool traffic; tool/MCP registry; trimmed retrieval; classification and DLP; tracing; cost allocation; CI/CD with evaluation gates. *Make the controls real before use cases multiply.* |
| 3. Domain capabilities | Per domain (CRM, support, finance, HR, eng ops): authoritative systems, canonical entities, typed read tools, semantic models, trimming, provenance/freshness, action tiers, named owner. |
| 4. Agents and orchestration | Query classification, retrieval planning, model routing, tool selection, short-term state and approved long-term memory, approval workflows, durable execution with compensation. Subagents only when domain boundaries, isolation or specialist evaluation justify them. |
| 5. Controlled automation | Climb the ladder: **answer → recommendation → draft → user-approved action → policy-approved autonomous action.** Each rung needs its own evidence, approval and rollback. |

## 12. Applying it to this repository (elevenlabs-app)

This repo is small, but it already has the essential shape of the problem: code that calls an external AI API, spends money per call, and in one case uses a cloned human voice. It also already contains two control-plane primitives without naming them. Below is a thin, in-process gateway that makes the existing conventions enforceable. This is a design, not an implementation; nothing here has been built yet.

![ElevenLabs gateway](diagrams/elevenlabs-gateway.svg)

### 12.1 What exists today

| Concern | Current state | Control-plane reading |
| --- | --- | --- |
| Single client | `client.js` exports the one `ElevenLabsClient`; key from `process.env` via `--env-file` | A natural PEP insertion point: everything already funnels through one object. |
| Credit spend | `scripts/build-narration.js` and `scripts/voice-sample.js` call `textToSpeech.convertWithTimestamps` | Cost-bearing actions with **no enforcement**; the "ask before spending credits" rule lives only in CLAUDE.md. |
| Voice likeness | `voice-sample.js` uses an instant voice clone of a real person | Biometric/likeness data: the highest-risk asset in the repo. |
| Caching | `build-narration.js` hashes `{text, voiceId, modelId, voiceSettings, outputFormat}` and reuses audio from `narration/build-manifest.json` | Already a correct **content-addressed cache key** (section 5.3), and the same hash can serve as the **approval binding** (section 8.3). |
| Dry run | `--dry-run` reports what would be generated without a key | Already a **tier-3 simulation** capability. |
| Spend reporting | Logs "Spent ~N characters this run" | The seed of cost observability, but only on stdout. |

### 12.2 Capability registry with tiers

Replace direct use of the SDK in scripts with typed capabilities. Tiers are adapted for an API whose main risk is money and likeness rather than data access:

| Capability | Wraps | Tier | Posture |
| --- | --- | --- | --- |
| `listModels()` | `models.list` | 0 | Automatic |
| `searchVoices({query})` | `voices.search` | 1 | Automatic |
| `estimateNarration({chapters})` | local: char count × model rate | 3 | Automatic; returns chars and estimated credits, marked as estimate |
| `synthesizeNarration({chapterId, text, voiceId, modelId, settings, format})` | `textToSpeech.convertWithTimestamps` | 4 | Allowed within a pre-approved budget and voice/model allowlist; otherwise `pause` for approval bound to the request hash. Irreversible in cost, so treat as tier 4 only *because* the spend is capped. |
| `cloneVoice(...)`, `useVoice(cloned)` beyond allowlisted callers, dubbing, agent outbound calls | various | 5 | Human approval bound to parameters, plus a recorded consent reference for the voice owner; otherwise prohibited |

No generic `elevenlabs.call(method, args)` escape hatch. Scripts that need a new operation add a registry entry with a tier.

### 12.3 Policy check (in-process PDP)

A pure function, no model involved, evaluated on every call:

```js
// gateway/policy.js (sketch)
export function decide({ caller, capability, params, budget, approvals, killSwitch }) {
  if (killSwitch) return deny("kill_switch");
  const cap = REGISTRY[capability];
  if (!cap) return deny("unknown_capability");
  if (!cap.callers.includes(caller)) return deny("agent_authority");          // caller allowlist
  if (cap.voices && !cap.voices.includes(params.voiceId)) return deny("tool_authority");
  if (cap.models && !cap.models.includes(params.modelId)) return deny("tool_authority");
  if (cap.tier <= 3) return allow(cap.tier);
  const cost = estimateChars(params);
  const h = requestHash(capability, params);                                 // same fields as build-manifest hash
  if (cap.tier === 4 && budget.remaining >= cost) return allow(4, { reserve: cost });
  if (approvals.has(h)) return allow(cap.tier, { approvalHash: h });
  return pause("requires_approval", { hash: h, estimatedChars: cost });
}
```

Approvals are a small, git-ignored `approvals.json` (or an environment variable for CI) listing approved hashes with approver and timestamp. A `pause` prints the hash and estimated characters, so a human approves exactly that request. If the text, voice, model or settings change, the hash changes and the approval no longer applies: the same mechanism as the EUR 12,000 → 48,000 case.

### 12.4 Cache, telemetry, kill switch

- **Cache key** = `caller · capability · voiceId · modelId · settings · outputFormat · sha256(text)`. Today the manifest omits the caller; add it once there is more than one consumer, so one caller's approved voice output is never served to a caller not allowed to use that voice.
- **Telemetry:** one OpenTelemetry span per capability call with `capability`, `tier`, `decision`, `failed_authority`, `chars`, `estimated_credits`, `cache_hit`, `request_hash`. Export to the console by default, OTLP when configured. That turns "Spent ~N characters" into a queryable cost-per-chapter metric.
- **Kill switch:** `ELEVENLABS_GATEWAY_DISABLED=1` makes every tier ≥ 4 capability return `deny("kill_switch")` while reads keep working.
- **Key handling stays as is:** the gateway imports `client.js`; it never reads `.env` or sees the key.

### 12.5 If this grows into an agent-facing service

When an LLM agent (or an MCP client) should be able to make narration, the same registry is exposed as an MCP server behind the gateway: one MCP tool per registry entry, tool list filtered per agent identity, descriptions under change control, and `pause` surfaced to the agent as "approval required: hash …" rather than an error the agent might retry around. The agent proposes `synthesizeNarration`; the policy function decides.

### 12.6 Suggested increments

1. `gateway/registry.js` + `gateway/policy.js` + unit tests for `decide()` (pure function, no network, no credits).
2. Route `index.js` and `scripts/voice-sample.js` through the gateway; keep behaviour identical when approved.
3. Migrate `build-narration.js` to `synthesizeNarration`, reusing its manifest hash as the request hash.
4. Add OTel spans and the kill switch.
5. Optional: an MCP facade (12.5).

## 13. Risks and open questions

| Risk / question | Notes |
| --- | --- |
| Gateway becomes the "god gateway" | Keep it to admission, enforcement, mediation, routing, observability. Business rules live in domain capabilities and the semantic layer; policy lives in the PDP bundle. |
| Latency budget | PDP calls per tool call and output validation add hops. Co-locate the PDP (sidecar or embedded Cedar/OPA), cache *decisions* keyed on the full fact set with short TTLs, and re-check on cache hits for tier ≥ 2. |
| Injection via tool descriptions and memory | Pin description hashes; review changes like code; long-term memory writes need provenance, review and expiry. |
| Multi-agent cascades | A2A peers authenticate like any other caller; their output is untrusted input; per-agent budgets and circuit breakers stop one failure propagating. |
| Product churn | Names in section 10 move monthly. Keep the design on the open seams so products are swappable. |
| Accountability | Who owns an answer that drives a business decision? Who approves an agent that can change production data? Can we reconstruct the full chain six months later? These need named owners before phase 5. |

Use the study guide's design-review question bank (identity, data and semantics, tool governance, security, operations, accountability) as the review checklist for this document.

## Appendix A: Video chapter index

| Chapter | Starts at | Duration | Design-doc section |
| --- | --- | --- | --- |
| 1. Welcome | 0:00 | 0:46 | 1 |
| 2. The big idea | 0:46 | 2:04 | 1–3 |
| 3. Reference architecture | 2:50 | 2:34 | 4 |
| 4. The AI gateway | 5:24 | 3:28 | 5 |
| 5. One request, end to end | 8:52 | 2:20 | 6 |
| 6. Policy simulator | 11:12 | 2:05 | 7 |
| 7. Capabilities and action tiers | 13:17 | 2:13 | 8 |
| 8. Data, provenance and semantics | 15:30 | 2:13 | 9 |
| 9. Mapping to platforms | 17:43 | 2:05 | 10 |
| 10. Adoption roadmap | 19:48 | 2:02 | 11 |
| 11. Wrap-up | 21:50 | 0:27 | – |

Full narration: [tour-transcript.md](tour-transcript.md).

## Appendix B: Policy simulator presets, as test cases

These are good first unit tests for any PDP implementation.

| Case | User | Agent | Channel | Tool | Expected | Deciding authority |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline read | Sales rep | Read-only assistant | Managed app | `list_active_contracts` (t1) | allow | – (RLS at source still limits to territory) |
| Finance on personal laptop | Finance analyst | Read-only assistant (≤ t2) | Unmanaged client, ceiling *internal* | `get_invoice_totals` (t2, confidential) | **deny** | Application. Fix: managed device, not broader agent permission. |
| Approval no longer applies | Sales manager | Action agent | Managed app | `apply_approved_contract_amendment` (t5), EUR 12k approved, 48k at apply | **pause** | Tool (hash mismatch) |
| Raw SQL | Any | Any | Any | `execute_sql` | **deny** before other lenses | Tool (generic pass-through is in no allowlist) |
