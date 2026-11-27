# AI Control Plane Study Guide

Nov 25, 2026 (fact-checked Nov 27, 2026) · @Bojan Skrchevski

## How to use this guide

This guide prepares you to design, explain and challenge an enterprise AI control plane on any cloud or on-prem. Read it in about 90 minutes, then test yourself with the scenarios and review questions at the end.

It is written for architects, platform engineers and consultants who will sit in design reviews or customer workshops. No single vendor is assumed. Product names appear only in the platform mapping section.

**After studying, you should be able to:**

1. Explain why MCP is an integration protocol and not a governance architecture.
2. Draw the nine layers of the reference architecture and say what each one owns.
3. Describe the six functions of an AI gateway.
4. Work out an authorization decision as the intersection of user, agent, application and tool authority.
5. Place any agent capability on the six action tiers and name its guardrails.
6. Explain why authoritative sources and a semantic layer matter more than search coverage.
7. Map each capability to Azure, Google Cloud, AWS or open-source products.
8. Run a design review using the question bank.

**Suggested study plan**

| Block | Minutes | Sections |
| --- | --- | --- |
| 1. Core ideas | 15 | The big idea; Reference architecture |
| 2. The gateway | 25 | The AI gateway; Identity and authorization |
| 3. Acting safely | 20 | Capabilities, action tiers and MCP; Data, provenance and semantics |
| 4. Making it real | 10 | Mapping to platforms; Adoption roadmap |
| 5. Practice | 20 | Worked scenarios; Review questions; Design-review question bank |

Keep the interactive [AI Control Plane Reference](https://claude.ai/artifact/7ypfCYC1JgWXMTYivoXkq6) open while you read. It has a 22-minute narrated guided tour, and its policy simulator and lifecycle walkthrough let you try each idea in this guide. Look up unfamiliar terms in the Glossary at the end.

## The big idea

Do not expose APIs directly to models and call that an AI platform. Build a governed capability layer between users, agents and enterprise systems.

The target state is a **federated AI control plane**: governance is central, capabilities are owned by domain teams. It combines an AI gateway, an agent runtime, a governed context layer, a capability layer, a semantic layer, an identity plane, governance and security controls, and an observability system.

**Three principles to remember**

1. **MCP is a protocol, not the architecture.** It is the standard interface between agents and tools. It is not the source of truth, the identity system, the semantic layer, the policy engine or the transaction manager.
2. **The model proposes, policy decides.** A model can suggest a tool call. A deterministic policy layer decides whether the call is allowed.
3. **The gateway governs access; domains own truth.** Domain systems stay authoritative for business data and transactions. The AI platform must never become a second, unofficial system of record.

**Two anti-patterns to avoid**

- A single "god gateway" that owns every business rule.
- Every team building its own chatbot with direct access to its own APIs.

**What an MCP wrapper does not solve**

An MCP server can faithfully expose a badly designed API. Wrapping it does not tell you:

- whether the answer is semantically correct
- whether the source data is current
- whether the user may see each record
- whether the agent should perform the action
- whether retrieved documents contain prompt injection
- whether you can prove why an answer was produced
- whether an action is reversible
- whether different systems agree on what their data means

If those concerns are left to the model, the model becomes an accidental policy engine and transaction coordinator.

**Lines to use in a workshop**

- On "just wrap the REST API": "Wrapping an API in MCP solves protocol interoperability. It does not solve authorization semantics, data quality, business meaning, prompt injection, source authority, action safety, observability or accountability."
- On gateway versus API: "The API tells us how to call the system. The AI gateway must decide whether the call is allowed, whether it fits the user's purpose, whether the result is authoritative, how to interpret it and whether the action needs approval."
- Central message: "We agree MCP is an important part of the target architecture, but as the standard capability protocol, not the governance model. The enterprise needs an AI control plane that combines identity, policy, semantic grounding, context management, tool mediation, model routing, approvals, observability and cost controls."
- Closing line: "The goal is not to make every enterprise system available to AI. It is to make the right capabilities available to the right identity, for the right purpose, with the right context, under policies that can be audited and enforced."

## Reference architecture

The architecture has nine vendor-neutral layers sitting above the systems of record. Requests flow down through the gateway; identity, governance and observability apply to every layer.

_Diagram: six layers in the request path above the systems of record, and three cross-cutting layers. See the Architecture tab of the AI Control Plane Reference._

The accented gateway is the single point where every request is admitted and every tool call is authorized.

| Layer | Its job | If you skip it |
| --- | --- | --- |
| Experience | Where people and apps ask for things | Shadow clients bypass every control below |
| AI access gateway | Admission, policy, routing, quotas, inspection, audit | Every team runs its own bot with its own keys; no shared policy or spend control |
| Agent runtime | Plans, proposes tool calls, delegates, holds state | Orchestration leaks into prompts and the model becomes an accidental policy engine |
| Context and retrieval | Permission-trimmed retrieval with provenance and freshness | Superseded or unauthorized content reaches the model |
| Capability plane | Typed, owned business operations exposed through MCP or OpenAPI | Raw APIs are exposed and the model can misuse anything they allow |
| Semantic layer | Governed definitions, metrics and relationships | Agents improvise definitions and give inconsistent numbers |
| Identity and authorization | User, agent, application and tool authority | One broad service account; no attribution, too much access |
| Governance and security | Classification, DLP, injection defense, threat detection | Data leaks on the way out and attacks go unseen |
| Observability and economics | One trace per request, quality metrics, cost allocation | No evidence for incidents and no cost attribution |
| Systems of record (the foundation, not a layer) | Authoritative data and transactions | The AI platform quietly becomes a second system of record |

## The AI gateway

The AI gateway is the single front door for model traffic and tool traffic, and it performs six functions. Calling it an "API gateway" understates the job.

| # | Function | What it does | What it must never do |
| --- | --- | --- | --- |
| 1 | Identity-aware admission | Authenticates user and client, attaches the agent identity, mints a correlation ID | Let an unknown client or a shared key through |
| 2 | Policy enforcement | Evaluates user, agent, app, capability, classification, purpose, environment, risk and time | Ask the model whether a call is allowed |
| 3 | Tool mediation | Exposes curated, typed business capabilities per agent | Expose a whole MCP server or a generic pass-through tool |
| 4 | Context orchestration | Classifies the request and builds a minimal context envelope | Forward the whole conversation and every tool description |
| 5 | Model and cost routing | Sends each task to the cheapest safe route | Let any model make access-control decisions |
| 6 | Full observability | Traces the chain from request to action and measures quality and cost | Leave gaps that stop you replaying an answer later |

### Context orchestration

Classify the request before the main reasoning model sees it, using rules or a small classifier that can only choose from a fixed taxonomy. Typical classes are conversational knowledge, document retrieval, structured analytics, operational lookup, recommendation, transaction, multi-step process and high-impact action.

Then build a **context envelope**: the controlled set of facts the request may use. It replaces an uncontrolled pile of documents, tool descriptions, memories and history.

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

### Model and cost routing

| Request needs | Route to |
| --- | --- |
| Classification | Rules or a small model |
| Extraction or summarization | Cheap model |
| Ambiguous cross-domain reasoning | Strong reasoning model |
| Structured analytics | Model writes a query against the semantic layer; the semantic layer computes the result |
| Calculations | Deterministic code |
| Access-control decisions | Policy engine, never a model |
| High-impact action | Human approval |

### Caching without bypassing authorization

A cached answer must never reach someone who could not have produced it. Caching must treat these differently: broadly reusable answers, user-specific answers, permission-sensitive retrieval results, time-sensitive operational data, and action or transaction results. Build the cache key from:

- tenant
- user or entitlement set
- agent
- application or channel (its classification ceiling)
- purpose
- normalized query
- source version
- freshness boundary

Dropping tenant, entitlement set, agent, channel or purpose from the key can serve an answer to someone not authorized for it. Dropping the normalized query makes different questions share one answer. Dropping version or freshness serves stale answers. The key is defense in depth, not the control: re-check authorization on every cache hit.

### Observability

One trace links request, classification, retrieved context, semantic interpretation, model calls, tool selection, authorization decisions, tool inputs and outputs, final answer, and approval or action.

Track these metrics:

- **Quality:** grounded-answer rate, citation completeness, retrieval precision and recall, unsupported-claim rate.
- **Safety:** authorization denials, prompt-injection detections, human-approval frequency, time to recover from failed actions.
- **Operations and cost:** tool-call success rate, time to answer, tokens by agent, department, model and use case, cache hit rate, cost per successful task.

## Identity and authorization

Effective permission is the intersection of four authorities, never their union. If any one of them says no, the call does not happen.

| Authority | Question it answers | Example limit |
| --- | --- | --- |
| User | What may this human access? | A sales rep sees only accounts in their territory |
| Agent | What is this agent technically allowed to do? | A read-only assistant cannot use action tools |
| Application (channel) | What may this client request, and what data may it display? | An unmanaged laptop may show internal data, not confidential |
| Tool | What does this capability permit, for which purpose? | `apply_approved_contract_amendment` runs only with a bound approval |

### The identity chain

Every request carries this chain, so each step can be attributed and revoked:

1. Human user
2. Client application
3. Gateway
4. Orchestrator
5. Agent identity
6. Tool
7. Source system

The system must be able to say who started the request, which app and agent handled it, which model was used, which tools were called, and under whose authority. It must also record whether each call was user-delegated or agent-owned, what data came back and what action resulted.

### Delegated or agent-owned

- **Delegated identity** (OAuth on-behalf-of or token exchange) is the default for reads on user-specific systems. The source system then applies the user's own row-level security.
- **Agent-owned identity** is for background agents that act without a user. Every agent, background or not, gets its own distinct identity with a named owner, narrow scopes and a lifecycle.
- **Agent-owned calls have no user in the chain.** The user term in the intersection is replaced by the pre-approved scope and time window that the agent's named owner granted.
- **A single broad service account** is convenient but destroys attribution and usually over-grants access. Avoid it.

### The policy rule

A useful authorization decision combines all of these facts:

```latex
\text{Allow} = \text{user} \land \text{agent} \land \text{application} \land \text{capability} \land \text{classification} \land \text{purpose} \land \text{environment} \land \text{risk} \land \text{time}
```

Example rules:

- A sales rep may query accounts in their territory. A sales manager may query the whole region.
- Finance may see invoice totals but not necessarily HR data.
- An agent may read CRM records but not update them.
- An agent may draft a contract change but not execute it.
- A low-risk update may run only after user confirmation.
- An autonomous background agent may operate only within a pre-approved scope and time window.

## Capabilities, action tiers and MCP

Separate reading from acting: every capability sits on one of six tiers, and each step up needs more evidence, approval and rollback.

| Tier | Capability | Default posture | Example | Guardrails |
| --- | --- | --- | --- | --- |
| 0 | Public or static information | Automatic | Published product documentation | Rate limits and basic audit |
| 1 | Internal read-only | Automatic, user-authorized | Active contracts for a customer the user may see | Delegated identity, row-level security at the source |
| 2 | Sensitive read-only | Automatic with stronger policy and logging | Invoice totals, employee records | Classification ceiling per channel, DLP on output, extra audit |
| 3 | Drafting or simulation | Automatic, clearly marked as draft | Draft a contract amendment | Output clearly labeled; nothing executes |
| 4 | Reversible low-impact action | Confirmation or tightly scoped automation | Create a support case | User confirmation, or a pre-approved scope and time window; an undo path exists |
| 5 | Irreversible or high-impact action | Human approval, dual control, or prohibited | Change contracts, delete records, initiate payments, change access rights, share confidential files externally, send external commitments, modify production infrastructure, change employee or customer status | Approval bound to exact parameters, dual control, kill switch, full replay |

### Design tools as business operations

Give the model typed operations with clear intent. Avoid generic tools that accept anything.

| Weak | Stronger |
| --- | --- |
| `execute_sql(query)` | `find_customer_by_external_id(id)`, `list_active_contracts(customer_id)`, `get_current_subscription(customer_id)` |
| `perform_any_crm_action(payload)` | `create_support_case(customer_id, category, description)` |

Typed tools let you validate parameters, authorize per capability, enforce input limits, audit meaningfully and return results with provenance.

### Bind approval to exact parameters

Split a high-impact action into explicit steps:

1. `draft_contract_amendment(...)`
2. `submit_contract_amendment_for_approval(...)`
3. `apply_approved_contract_amendment(...)`

The final step checks that the approval matches the exact parameters being executed, for example with a hash of them. If the agent changes anything after approval, it must ask again.

### MCP operating model checklist

Use this list before onboarding any MCP server:

- [ ] Listed in the approved MCP server registry (your own curated subregistry: the public MCP Registry is barely moderated)
- [ ] Named owner
- [ ] Publisher and provenance metadata
- [ ] Versioned tool schemas
- [ ] Tool-level allowlists per agent
- [ ] Authentication requirements defined
- [ ] Data classification per tool
- [ ] Required scopes per tool
- [ ] Read, write and delete classification
- [ ] Rate and volume limits
- [ ] Audit requirements
- [ ] Security review
- [ ] Change control for tool descriptions
- [ ] Kill switch and incident procedure

**Tool metadata is a security input.** Models read tool descriptions, and descriptions can steer behavior. Review a change to a tool description the way you review a change to a prompt or to application code.

Wrapping a REST API in MCP does not improve the contract underneath. If the API is too broad, ambiguous or weakly secured, MCP only makes it easier for agents to misuse. Use MCP where it adds real interoperability: internal domain capabilities, search and retrieval services, developer tools, business-system operations and tool discovery through a controlled catalog.

## Data, provenance and semantics

An indexed document is not automatically evidence. Answers must come from authoritative sources, filtered by permissions before the model sees them, and interpreted through governed definitions.

### Start from the authoritative source

For "Which services is customer X currently buying from us?", do not search arbitrary documents first. Go down this order:

1. CRM customer record
2. Active subscription or contract system
3. Billing or entitlement system
4. Approved account documents, for explanatory context only

The answer then separates five kinds of item:

| Kind | Shown as |
| --- | --- |
| Confirmed active services | The answer |
| Contracted, not yet active | Listed separately |
| Historical services | Listed as excluded |
| Proposed or discussed services | Listed as excluded |
| Inferred from unstructured material | Flagged, never stated as fact |

A good answer reads like this:

> Active services for Customer A as of 2026-11-25: Managed Kubernetes (contract ends 2027-02-28), Cloud migration advisory (monthly retainer), Premium support (renews 2026-12-31). Contracted, not yet active: Observability add-on (starts next quarter). Source: CRM account record and active contract registry. Excluded: one historical proposal, one expired support agreement and one discussed AI pilot. One inferred mention (GPU hosting) is flagged, not stated as fact.

### Enforce permissions at retrieval time

Retrieve only what the user may see: apply the user's permissions as a query-time filter on every search, so only authorized content is retrieved and reaches the model. Keep indexed permissions in sync with the source system, because a stale permission is a leak path. Never retrieve broadly and rely on the model to hide unauthorized passages. Treat retrieved content and tool output as untrusted: injection detection is probabilistic, so the primary control is that injected text cannot widen the envelope or bypass the policy decision. A broad "search everything" connector is an anti-pattern unless security trimming and classification are robust.

Keep this metadata for every document:

- Source URI
- Site, library and folder
- Author and owner
- Created and modified dates
- Sensitivity label and retention status
- ACLs and group membership
- Version and effective date
- Business domain and document type
- Approval status
- Current or superseded status
- Section and page location

### The semantic layer is not optional

Terms like "customer" or "revenue" have several valid definitions. Without governed ones, agents give confident but inconsistent answers.

| Term | Definitions people actually use | What the governed definition must fix |
| --- | --- | --- |
| Active customer | Any invoice in 12 months; an active contract today; usage in the last 30 days | One rule, an owner, the time anchor, the authoritative system |
| Revenue | Recognized per period (ASC 606 / IFRS 15); often confused with bookings (signed), billings (invoiced) or cash (collected) | Approved calculation, currency and period rules, and which of these the word means in each report |
| Churn | Non-renewal; usage drops to zero; seat reduction | The event that counts, grace period, customer or revenue churn |
| Active service | Contracted; provisioned; billed this month | Status taxonomy, effective and end dates, superseded handling |
| Pipeline | All open opportunities; stage 3 and up; probability-weighted | Stage definitions, valid dimensions, row-level security |

A semantic layer provides canonical entities, metric definitions, relationships, valid dimensions, time semantics, approved calculations, source authority, data quality status, freshness and row-level security behavior.

Agents should query governed semantic models, not improvise from raw tables. The agent formulates the question; the semantic model constrains what it means.

## Mapping to platforms

The design is the same everywhere; only the products change. Most capabilities have a managed product on each major cloud, and gaps are marked. Product names were checked on 25 November 2026 and fact-checked against primary sources on 27 November 2026. They change often, so confirm them before quoting them to a customer.

| Capability | Azure | Google Cloud | AWS | Open source / third party |
| --- | --- | --- | --- | --- |
| AI gateway | AI Gateway (dedicated), or AI gateway capabilities in API Management | Apigee, Agent Gateway | API Gateway, AgentCore Gateway | Agent Router (formerly Envoy AI Gateway), agentgateway, Kong AI Gateway, LiteLLM, Portkey, Apache APISIX |
| Tool, MCP and agent registry | Azure API Center (MCP and agent registry), Foundry tool catalog, Microsoft Agent 365 (Agent and Tools Registry) | Agent Registry; Apigee API hub | AWS Agent Registry (AgentCore) | Private, curated registry implementing the official MCP Registry API; Backstage or Port as catalog |
| Agent runtime | Foundry Agent Service, Microsoft Agent Framework | Agent Runtime (Gemini Enterprise Agent Platform), ADK | Bedrock AgentCore Runtime, Strands Agents | LangGraph, OpenAI Agents SDK, Pydantic AI |
| Durable workflow and approvals | Logic Apps, Durable Functions | Workflows, Application Integration | Step Functions | Temporal; n8n (fair-code, source-available) for low-code approval flows |
| Model catalog and hosting | Foundry model catalog | Model Garden (Gemini Enterprise Agent Platform) | Bedrock | vLLM, KServe, Ollama |
| Human identity | Entra ID | Cloud Identity (or Google Workspace) | IAM Identity Center | Keycloak, Okta, Auth0 |
| Agent and workload identity | Microsoft Entra Agent ID, managed identities | Agent Identity, service accounts, Workload Identity Federation | IAM roles, AgentCore Identity | SPIFFE / SPIRE, Keycloak service accounts |
| Delegated user access | Entra Agent ID with on-behalf-of flow | Agent Identity auth manager (3-legged OAuth) | AgentCore Identity (on-behalf-of token exchange, 3-legged OAuth, token vault); IAM Identity Center trusted identity propagation | OAuth 2.0 Token Exchange via Keycloak or Okta |
| Policy decision engine | Conditional Access for agents and AI Gateway / APIM policies, plus your own policy engine (OPA or Cedar) for fine-grained decisions | IAM allow and deny policies with IAM Conditions; Agent Gateway policies (IAM Unified Access Policies, semantic governance, custom authorization via Service Extensions); Apigee policies | AgentCore Policy, Verified Permissions (Cedar) | OPA, Cedar, OpenFGA |
| Retrieval with security trimming | Foundry IQ (Azure AI Search) | Agent Search (formerly Vertex AI Search) | Bedrock Knowledge Bases (incl. Managed Knowledge Base), OpenSearch | OpenSearch, pgvector with ACL filters |
| Semantic layer | Power BI semantic models in Fabric; Fabric IQ ontology (preview) | Looker semantic layer | Quick Sight Topics (BI-scoped); for a cross-tool layer, Cube or dbt Semantic Layer over Athena or Redshift | Cube, dbt Semantic Layer |
| Catalog, lineage, classification | Purview | Knowledge Catalog (formerly Dataplex Universal Catalog) | SageMaker Catalog, Glue Data Catalog, Macie | DataHub, OpenMetadata |
| DLP | Purview DLP and sensitivity labels | Sensitive Data Protection | Bedrock Guardrails sensitive information filters (inline); Macie (S3 discovery only) | Presidio, custom DLP in the gateway |
| Prompt-injection and content safety | Azure AI Content Safety (Prompt Shields) | Model Armor | Bedrock Guardrails | NeMo Guardrails, Llama Guard, Llama Prompt Guard 2 / LlamaFirewall |
| Threat detection and SOC | Defender for Cloud, Sentinel | Security Command Center, Google SecOps | GuardDuty, Security Hub | Falco, Wazuh, Elastic Security |
| Tracing and evaluation | Foundry tracing and evaluations | Agent Observability, Agent Evaluation, Cloud Trace | AgentCore Observability and Evaluations | OpenTelemetry, Langfuse, Arize Phoenix |
| Cost allocation | Cost Management | Cloud Billing budgets | Cost Explorer with tags | OpenCost, gateway-level token accounting |

Amazon Kendra is left out on purpose: it entered maintenance mode on 30 June 2026 and closed to new customers on 30 July 2026.

### Portable standards

Build on these open standards so the proprietary parts stay replaceable:

| Standard | What it keeps portable |
| --- | --- |
| MCP (Linux Foundation, Agentic AI Foundation) | The interface between agents and tools |
| OpenAPI | Descriptions of the underlying business APIs |
| OAuth 2.0, OIDC, Token Exchange (RFC 8693) | Standard delegated identity: RFC 8693 where the identity provider supports it (e.g. Keycloak, Okta); Entra uses its own on-behalf-of flow |
| OpenTelemetry (GenAI conventions, still maturing) | Traces and metrics that survive a vendor switch |
| OPA / Cedar | Policy as code, independent of a cloud |
| SCIM, SAML / OIDC | Lifecycle and federation for people. SCIM for agents is still an IETF draft; agents authenticate with OAuth and workload identity (SPIFFE) |
| SPIFFE | Workload identity across clouds and on-prem |
| A2A (Linux Foundation, Agentic AI Foundation) | Agent-to-agent delegation across vendors |

Sources: [Gemini Enterprise Agent Platform](https://cloud.google.com/blog/products/ai-machine-learning/introducing-gemini-enterprise-agent-platform), [Agent Registry](https://docs.cloud.google.com/agent-registry/manage-mcp-tools), [Agent Identity](https://docs.cloud.google.com/iam/docs/agent-identity-overview), [Agent Search](https://cloud.google.com/enterprise-search?hl=en), [Knowledge Catalog](https://docs.cloud.google.com/knowledge-catalog/docs/transition-dataplex-universal-catalog), [AgentCore release notes](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/release-notes.html), [AWS Agent Registry](https://aws.amazon.com/about-aws/whats-new/2026/08/aws-agent-registry-generally-available), [Kendra availability change](https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html), [AWS Quick](https://docs.aws.amazon.com/quick/latest/userguide/what-is.html), [Microsoft Entra Agent ID](https://learn.microsoft.com/en-us/entra/agent-id/whats-new-agent-id), [Foundry private tool catalog](https://learn.microsoft.com/azure/foundry/agents/how-to/private-tool-catalog), [Azure AI Search and Foundry IQ](https://learn.microsoft.com/azure/search/whats-new), [Azure AI Gateway](https://learn.microsoft.com/azure/ai-gateway/overview), [Microsoft Agent 365](https://learn.microsoft.com/microsoft-agent-365/overview), [Fabric IQ](https://learn.microsoft.com/fabric/iq/overview), [Quick Sight Topics](https://docs.aws.amazon.com/quick/latest/userguide/topics.html), [Agent Gateway policies](https://docs.cloud.google.com/gemini-enterprise-agent-platform/govern/gateways/agent-gateway-overview), [Agent Router](https://aaif.io/blog/agent-router-joins-aaif), [LLM Guard (archived)](https://github.com/protectai/llm-guard), [A2A joins AAIF](https://aaif.io/blog/a2a-joins-aaif), [MCP Registry](https://modelcontextprotocol.io/registry/about), [MCP authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [OWASP LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/).

## Adoption roadmap

Adoption runs in five phases, starting with read-only use cases where value is clear and the blast radius is small.

_Diagram: five adoption phases, ending in a five-step automation ladder. See the Adoption tab of the AI Control Plane Reference._

Phase 5 never jumps straight to autonomy: each step up the ladder needs its own evidence, approval and rollback requirements.

| Phase | Key deliverables |
| --- | --- |
| 1. Discover and govern | AI workload and agent inventory, data-source inventory, capability catalog, identity and access model, risk classification, approved patterns, use-case shortlist, baseline observability and cost model |
| 2. Platform foundation | Landing zone alignment, identities for people, agents and workloads, gateway in front of model and tool traffic, agent environments, tool and MCP registry, trimmed retrieval patterns, classification and DLP, tracing, cost allocation, CI/CD with evaluation gates |
| 3. Domain capabilities | Per domain: authoritative systems, canonical entities, typed read tools, semantic models, security trimming, provenance and freshness, action tiers, named domain owner. Example domains: CRM, customer support, finance, HR, engineering operations |
| 4. Agents and orchestration | Query classification, retrieval planning, model routing, tool selection, short-term state and approved long-term memory, multi-agent delegation where justified, human approval workflows, durable execution with compensation |
| 5. Controlled automation | Move from answer to recommendation, draft, user-approved action and finally policy-approved autonomous action |

Add subagents only when domain boundaries, isolation or specialist evaluation justify them, not because multi-agent systems are fashionable.

## Worked scenarios

Work through each scenario on your own first, then compare with the model answer. You can try the first two in the reference's policy simulator.

### Scenario 1: The finance analyst on a personal laptop

A finance analyst opens an unmanaged personal client and asks a read-only assistant for invoice totals for a customer. The tool `get_invoice_totals` is tier 2 and returns confidential data. The analyst is entitled to finance data, and the assistant may use read tools up to tier 2.

**Your task:** Decide allow, pause or deny, and name the authority that decides it.

**Model answer:** Deny. The user is entitled to the finance domain and the agent may use tier 2. The channel authority fails: an unmanaged client has an internal ceiling and the result is confidential. The fix is a managed, compliant device, not a broader agent permission.

### Scenario 2: The approval that no longer applies

A sales manager asks an action agent to amend a contract. The amendment for EUR 12,000 is approved. Before applying it, the agent recalculates and changes the amount to EUR 48,000.

**Your task:** What happens at `apply_approved_contract_amendment`, and why?

**Model answer:** The call pauses. Tier 5 approval binds to the exact parameters. The parameter hash at apply time no longer matches the approved hash, so the system must request approval again. The agent may not change an approved action without a new approval.

### Scenario 3: "Just wrap the REST API in MCP"

A consultant proposes wrapping the CRM REST API in one MCP server with a single `crm_request(method, path, body)` tool and giving it to every agent.

**Your task:** List at least four problems and propose a better design.

**Model answer:**

- The tool is generic, so intent is hidden and authorization cannot be capability-specific.
- Every agent gets every operation, including deletes. There is no allowlist and no tier separation.
- It probably runs under one service account, so attribution is lost and access is over-granted.
- Nothing addresses source authority, semantics, injection in returned data, or approvals.

Better design:

- Typed read tools such as `list_active_contracts(customer_id)`, called with delegated identity.
- Tier 3 and 4 operations as separate tools, each with its own guardrails.
- Tier 5 split into draft, submit and apply, with approval bound to exact parameters.
- A registry entry for the server with owner, scopes and classification.
- The gateway enforcing policy before any call reaches the CRM.

## Review questions

Answer these 12 questions without looking back, then check the key below. Ten or more correct means you are ready for a design review.

1. Name three things MCP is *not* in this architecture.
2. What does "the model proposes, policy decides" mean in practice?
3. Which three layers are cross-cutting rather than in the request path?
4. Why is a single broad service account a problem for agents?
5. Effective permission is the intersection or the union of which four authorities?
6. What goes into a context envelope, and why use one?
7. Which cache-key parts, if dropped, can serve an answer to someone not authorized for it?
8. Which tier is "draft a contract amendment", and what is its default posture?
9. What must the final step of a tier 5 action verify?
10. Why are tool descriptions treated as security-sensitive?
11. A customer asks "what is our churn?" Why can't an agent answer from raw tables?
12. Name three open standards that keep the design portable across clouds.

### Answer key

1. Not the source of truth, identity system, semantic layer, policy engine or transaction manager. Any three.
2. The model may suggest a tool call; a deterministic policy layer evaluates and allows, pauses or denies it.
3. Identity and authorization; governance and security; observability and economics.
4. It destroys attribution and usually over-grants access.
5. The intersection of user, agent, application and tool authority.
6. Request ID, identity, purpose, authorized domains, classification ceiling, time scope, allowed operations, authoritative sources, and whether provenance and human approval are required. It keeps the model's context minimal and controlled.
7. Tenant, entitlement set, agent, application or channel, and purpose.
8. Tier 3; automatic, clearly marked as draft.
9. That the approval matches the exact parameters being executed.
10. Models read them and they can steer behavior, so changes need review like prompt or code changes.
11. Churn has several valid definitions. Without a governed semantic model the agent improvises one.
12. Any three of MCP, OpenAPI, OAuth 2.0 and OIDC with token exchange, OpenTelemetry, OPA or Cedar, SCIM, SPIFFE, A2A.

## Design-review question bank

Bring these questions to any design review or vendor pitch. If the other side cannot answer them, they are discussing integration, not enterprise architecture.

**Identity and authorization**

- What is the authoritative identity of a user, an agent and an application?
- Does the agent act as itself, as the user, or a hybrid?
- How is delegated authorization enforced at the source system?
- How are row, document and field level permissions preserved?
- How do we revoke an agent's access immediately?

**Data and semantics**

- What is the authoritative source for each business entity and metric?
- Which data is current, historical, proposed or superseded?
- Where are business definitions maintained?
- How are conflicting values across CRM, ERP, files and data platforms resolved?
- How are freshness, lineage and provenance returned with the answer?

**Tool governance**

- Who owns each MCP server?
- What is the review process for a new tool?
- Are tool descriptions versioned and reviewed?
- Can agents discover all tools, or only an allowlisted subset?
- How are destructive operations separated from read operations?
- What is the emergency kill switch?

**Security**

- How are prompt injection and indirect prompt injection handled?
- Are retrieved documents treated as untrusted input?
- How are tool outputs validated before reaching the model?
- What DLP policies inspect tool parameters and outputs?
- How are agent anomalies sent to the SOC?
- How is long-term memory written, reviewed and expired, and can retrieved content poison it?
- How are other agents (A2A) authenticated, and is their output treated as untrusted input?
- What stops one agent's failure from cascading through others?

**Operations**

- How are agent versions promoted across environments?
- How are prompts, tool schemas, policies and semantic definitions tested?
- What evaluations are required before production?
- What is the rollback strategy?
- How are costs allocated to departments and use cases?
- What happens when a downstream system is unavailable?

**Accountability**

- Who owns an answer that causes a business decision?
- Who approves an agent that can change production data?
- Can we reconstruct the complete chain of events six months later?
- What evidence must be shown to the user?
- What is the incident process when an agent acts incorrectly?

## Glossary

| Term | Meaning |
| --- | --- |
| A2A | Agent-to-agent protocol for delegating work between agents from different vendors |
| Action tier | One of six levels (0 to 5) that set the default posture for a capability by blast radius |
| Agent identity | A dedicated non-human identity for an agent, with an owner, scopes and a lifecycle |
| AI control plane | The gateway, runtime, context, capability, semantic, identity, governance and observability layers that govern AI use across an organization |
| AI gateway | The front door for model and tool traffic that admits, authorizes, routes, limits and records every request |
| Authoritative source | The system of record that wins for a given entity or metric |
| Blast radius | How much damage an action can cause if it goes wrong, and how far that damage spreads |
| Capability | A typed, owned business operation exposed to agents, such as `list_active_contracts` |
| Channel (classification ceiling) | The client or app a request arrives through, and the most sensitive data class it may display |
| Compensation | A follow-up action that undoes or offsets an earlier step when a multi-step process fails |
| Context envelope | The controlled set of identity, purpose, scope and source facts a request is allowed to use |
| Correlation ID | An identifier stamped on a request at admission that ties every later trace span together |
| Delegated identity | Calling a system on behalf of the user, for example with OAuth on-behalf-of or token exchange |
| Direct prompt injection | Instructions in the user's own input that try to override the system's rules |
| DLP | Data loss prevention: inspecting and blocking sensitive data as it moves |
| Dual control | An action that needs two separate people to approve it |
| Federated | Governance is central while domain teams own and operate their own capabilities |
| Indirect prompt injection | Instructions embedded, visibly or not, in content the agent processes (retrieved documents, web pages, emails, tool output or tool descriptions) that try to steer it |
| Kill switch | A way to disable an agent, tool or MCP server immediately during an incident |
| Landing zone | The pre-configured cloud foundation (accounts, network, identity, policy) that workloads are deployed into |
| MCP | Model Context Protocol: the standard interface between agents and tools or data services |
| Policy decision point (PDP) | The deterministic component that evaluates policy and returns allow or deny, optionally with an obligation such as "requires approval", which the gateway enforces as a pause |
| Policy enforcement point (PEP) | The component, here the gateway, that intercepts each call, asks the PDP and enforces its decision |
| Provenance | Where a piece of evidence came from: source, version, owner and date |
| Row-level security | Filtering which records a user can see inside a table or system, based on who they are |
| Security trimming | Filtering retrieval results by the user's permissions before content reaches the model |
| Semantic layer | Governed definitions of business entities, metrics and relationships |
| SOC | Security operations center: the team and tools that monitor and respond to threats |
| System of record | The authoritative business system for a type of data or transaction |
| Tenant | One isolated customer or organization in a shared platform |
| Tool metadata | A tool's name, title, description, input and output schemas, and annotations (such as read-only or destructive hints). Models read it, so it is a security-sensitive input; treat server-supplied annotations as untrusted claims and set the risk tier in your own registry |
