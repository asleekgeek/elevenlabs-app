# AI Control Plane study guide: fact-check report

Checked on 27 November 2026 against primary sources: vendor documentation, project repositories, the MCP specification, IETF RFCs, OWASP and NIST.

## How the check ran

1. Six checkers covered Azure, Google Cloud, AWS, open source and standards, technical concepts, and consistency between the guide and the interactive reference. They checked 177 claims and flagged 76.
2. Every flagged claim then went to three independent skeptics, who were told to refute it against primary sources. A claim counts as confirmed when at least 2 of the 3 upheld it.
3. Only confirmed findings were applied. Refuted findings were left as they were.

The first pass paused before reaching 36 of the claims. Those were first checked by a single adversarial verifier each, then the full three-skeptic panel completed. Where the two disagreed, the panel's verdict was applied: four more claims (security trimming, n8n, HashiCorp Vault, Open WebUI) were confirmed as imprecise and fixed.

Result: **64 findings confirmed and applied, 12 refuted and left unchanged.**

## Substantive corrections

These change what a reader would tell a customer.

| Area | Was | Now | Why |
|---|---|---|---|
| MCP tool auth | "workload identity, OAuth passthrough or delegated token" | Workload identity, or a delegated token issued for the downstream API. Never pass the caller's token through. | The MCP authorization spec forbids token passthrough. |
| Cache key | Dropping the normalized query means "identical questions cannot be matched" | Different questions collide and get each other's answers | The original logic was inverted. |
| Cache key | Purpose omission was only "degraded" | Purpose joins tenant, entitlement set, agent and channel as an authorization bypass. Authorization is re-checked on every hit. | Purpose is part of the Allow rule. |
| Model routing | "Let an expensive autonomous model make access-control decisions" | Let any model make access-control decisions | No model of any size should decide access. |
| Azure AI gateway | API Management AI Gateway | AI Gateway (dedicated product), or the AI gateway capabilities in API Management | Microsoft now ships a dedicated AI Gateway resource. |
| AWS semantic layer | "No first-party equivalent" | Quick Sight Topics (BI-scoped). Cube or dbt Semantic Layer for a cross-tool layer. | AWS documents Quick Sight Topics as a semantic layer. |
| Open-source AI gateway | Envoy AI Gateway | Agent Router (formerly Envoy AI Gateway), plus agentgateway | Renamed and moved to the Agentic AI Foundation in September 2026. |
| Prompt-injection tools | LLM Guard | NeMo Guardrails, Llama Guard, Llama Prompt Guard 2 / LlamaFirewall | LLM Guard was archived in July 2026. |
| MCP registry | Official MCP Registry as the approved registry | A private, curated registry that implements the official registry API | The public registry is in preview, lists public servers only and is barely moderated. |
| Revenue definitions | Booked, recognized, invoiced or collected, all presented as valid definitions | Recognized revenue (ASC 606 / IFRS 15), often confused with bookings, billings and cash | Only recognized revenue is revenue in the accounting sense. |
| SCIM and SAML | Lifecycle and federation "for people and agents" | For people. SCIM for agents is still an IETF draft. | SAML is human browser SSO. |
| Security trimming | "Enforce permissions before retrieval" | "Enforce permissions at retrieval time": a query-time filter on every search, with indexed permissions kept in sync | Trimming happens inside retrieval, as the guide's own glossary says. A stale indexed permission is a leak path. |
| Open-source labels | n8n, HashiCorp Vault and Open WebUI listed as open source | n8n (fair-code, source-available); OpenBao (MPL 2.0) or HashiCorp Vault (BSL 1.1); Open WebUI (source-available, branding clause); LibreChat (MIT) | None of the three uses an OSI-approved licence. The hybrid callout promises an open-source option in every row. |
| Injection detection | `"injection": false` | `"injection_risk": "low"`, and a note that detection is probabilistic | No classifier gives a definitive verdict. |

## Platform map updates

- **Azure:** Microsoft Agent 365 added as the agent registry, Conditional Access for agents, Work IQ for Microsoft 365 retrieval, Power BI semantic models with the Fabric IQ ontology (preview).
- **Google Cloud:** Workflows (official name), Agent Gateway policies in the policy row, Cloud Run functions (replaces Cloud Functions).
- **AWS:** AgentCore Identity on-behalf-of token exchange and 3-legged OAuth, IAM Identity Center trusted identity propagation, Bedrock Guardrails sensitive information filters (with Macie as S3 discovery only).
- **Standards:** RFC 8693 is supported where the identity provider supports it (Entra uses its own on-behalf-of flow). A2A is now under the Agentic AI Foundation.

## Interactive reference: logic fixes

- **Policy simulator:**
  - The Tool lens no longer shows a false green when another lens denies the call.
  - The raw-SQL preset is blamed on the allowlist, not on a tier cap.
  - A pause has its own amber "awaiting approval" state.
  - A changed approval is reported before the autonomous-scope rule.
- **Architecture:** Systems of record is now marked as the foundation, not one of the nine layers.
- **Lifecycle:** The Approve step reflects that a pre-approved scope can cover tier 4.
- **Running example:** The dates are aligned to 25 November 2026, and the example answer now lists the contracted, proposed and inferred items correctly.

## Guide-only additions

- Glossary entries for direct prompt injection and the policy enforcement point (PEP).
- Fuller definitions for tool metadata and the policy decision point (PDP).
- Agent-owned calls: the user term is replaced by the owner's pre-approved scope.
- Three new security review questions, from the OWASP Top 10 for Agentic Applications: memory poisoning, inter-agent trust and cascading failures.
- The "Central message" workshop line and the "Active service" semantic term, which the reference already had.
- Answer-key fixes for Q6 and Q7.
- The two broken embedded-diagram placeholders are now readable text.

## Refuted: checked and left unchanged

- **MCP framing:** "MCP is a protocol, not the architecture" holds.
- **Delegated identity:** On-behalf-of and token exchange as the delegated-identity default are accurate.
- **Approval binding:** "Approval bound to a hash of the parameters" is accurate enough for an architect.
- **Open-source list:** OpenFGA is correctly listed with OPA and Cedar as a policy decision engine.
- **AWS:** Amazon Kendra's maintenance-mode dates are correct. CloudWatch and X-Ray are current services. "AgentCore Identity, STS" for delegated access is accurate.
- **Glossary:** The indirect prompt injection definition is accurate.

> Three of these rows were still lightly reworded during the earlier pass, before the panel finished: "Cloud Workflows" became "Workflows" (Google's own product name), the AWS delegated-access cell was expanded to match the reference page, and the indirect prompt injection entry gained examples. None of these changes alters what the text claims, so they were kept.
- **Simulator and examples:** The autonomous agent's tier 4 cap, the envelope's internal classification ceiling and the lifecycle step counts are all consistent.
