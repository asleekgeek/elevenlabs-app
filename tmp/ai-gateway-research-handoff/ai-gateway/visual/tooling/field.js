/* The whole field: every product that came up in the research, earlier in the project or in the fact check, with its verdict. */
const FV={prove:['acc','Prove in the PoC'],reserve:['','In reserve'],use:['good','Use as a building block'],out:['bad','Ruled out'],scope:['warn','Wrong layer'],never:['warn','Never a candidate']};
const FIELD=[
 ['Kubernetes-native, open source',[
  ['Agent Router','prove','Lead candidate. The renamed Envoy AI Gateway: foundation-governed, no open-core split, no SQL database on the request path. Needs a newer Gateway API than GKE manages today.'],
  ['agentgateway','prove','Challenger. Replaced Gloo AI Gateway and the AI gateway inside kgateway. Accepts native Gemini requests. No budgets in the open build on Kubernetes.'],
  ['Higress','reserve','CNCF sandbox project with open token limits and balancing, but it wants a service-account key for Vertex and pulls from Alibaba registries.'],
  ['Apache APISIX','reserve','Open AI plugins, configured per route, with etcd by default.'],
  ['WSO2 AI Gateway and AISIX','reserve','Apache-2.0 and Kubernetes-ready on paper. Vendor claims only: nobody this research cites has tested them.'],
  ['Kong AI Gateway','out','Balancing with failover, token limits and semantic cache are all enterprise plugins.'],
  ['Traefik Hub','out','The AI gateway needs a licence.'],
  ['Tyk AI Studio','out','Budgets, SSO and RBAC are enterprise features; the community edition is AGPL-3.0.'],
  ['Gravitee','out','The LLM, MCP and A2A proxies are enterprise-only.'],
  ['F5 AI Gateway','out','Commercial product. Licence and packaging were not verified.'],
  ['Envoy Gateway and kgateway','scope','Not separate candidates: Envoy Gateway hands AI traffic to Agent Router, and kgateway retired its own AI gateway in favour of agentgateway.'],
  ['Kuadrant','scope','A token rate-limit policy for Gateway API gateways. A policy layer only, with no provider translation or failover.'],
  ['Istio and NGINX Gateway Fabric','scope','They route to self-hosted model Pods. This research found no provider translation or token accounting.'],
  ['Red Hat OpenShift AI Models-as-a-Service','scope','A subscription product built on Kuadrant and llm-d. Relevant to the later self-hosted tier, not to week one.']]],
 ['LLM-native proxies',[
  ['LiteLLM','prove','Only if native Gemini calls must fail over across providers, or a keys-and-budgets UI is needed on day one. Run it hardened, behind an Envoy edge.'],
  ['Bifrost','reserve','Fast and translates native Gemini, but no shared state across replicas, a seed-stage sponsor and a Critical advisory in 2026. It needs the same security review as LiteLLM.'],
  ['MLflow AI Gateway','scope','Apache-2.0 with a Gemini pass-through and fallback chains, but HTTP Basic auth, no team hierarchy and tied to the MLflow server. Look again if you adopt MLflow.'],
  ['Portkey gateway','out','Acquired by Palo Alto Networks. No tagged release of the open gateway since January 2026.'],
  ['Helicone gateway','out','Maintenance mode since March 2026, relicensed to GPL-3.0, and under its second new owner this year.'],
  ['TensorZero','out','Archived by its owner on 12 June 2026.'],
  ['Pydantic AI Gateway','out','Archived in March 2026 and folded into a hosted product.'],
  ['Langfuse AI Gateway','out','Public beta since November 2026 with OpenAI and Anthropic only: no Vertex and no fallback yet. Re-check in 2027.'],
  ['TrueFoundry','out','Self-hosting only on the Enterprise tier.'],
  ['one-api and New API','out','Key-resale tools. One has no native Gemini ingress, the other is AGPL with extra terms.'],
  ['Plano, vLLM Semantic Router, Olla, Not Diamond','scope','Routing or model-selection helpers with no keys, budgets or roles.']]],
 ['Google Cloud, managed',[
  ['Vertex capacity features','use','Global endpoint, Provisioned Throughput, spillover and the priority tier. Google as capacity supplier.'],
  ['GKE Inference Gateway','use','The right router for self-hosted model Pods later. The API is an open standard.'],
  ['Model Armor','use','Optional content checks over REST, callable from any gateway.'],
  ['Apigee','out','Does three of the four jobs, and turns the layer you want portable into proprietary policy bundles.'],
  ['API Gateway model routing','out',`Preview. Cannot reach a model outside Google's platform or fail over on errors.`],
  ['Agent Gateway','scope','Governs agent traffic and tools. Revisit in phase 4.']]],
 ['Hosted routers',[
  ['OpenRouter','out','Hosted service, owned by Stripe since 10 November 2026. Hugging Face Inference Providers routes through it too.'],
  ['Cloudflare AI Gateway','out',`Hosted service on Cloudflare's network.`],
  ['Vercel AI Gateway','out','Hosted service. Team budgets exist, but spend on your own provider keys falls outside them.'],
  ['Requesty','out','Hosted service; self-hosting is not offered.'],
  ['Neon AI Gateway','out','Hosted in AWS regions and resells models through Databricks, so it cannot front your own Vertex contract.'],
  ['Martian and Unify','out','Hosted credit-based routing; one no longer offers a router at all.'],
  ['Tailscale Aperture, Zuplo','out','Proprietary gateways with a vendor control plane.']]],
 ['Other clouds and platforms, managed',[
  ['Azure API Management AI gateway','out','Capable, like Apigee: token limits, priority backends and a self-hosted gateway container. The control plane, policy language and billing are Azure.'],
  ['Amazon Bedrock AgentCore Gateway','out','Fully managed at AWS, with model fallback since October 2026. A Gemini or Vertex target was not confirmed.'],
  ['Databricks Unity AI Gateway','out','Proprietary and managed, available on Databricks on Google Cloud.'],
  ['IBM API Connect AI Gateway','out','Proprietary, a feature of DataPower.'],
  ['Amazon API Gateway','never','A generic API gateway. No LLM features found.'],
  ['GitLab AI Gateway and NVIDIA NIM','never','Not general gateways: one is an internal part of GitLab Duo, the other a model-serving container.']]]
];
function vField(){
  const all=FIELD.flatMap(g=>g[1]);const n=k=>all.filter(x=>x[1]===k).length;
  const count=all.reduce((s,x)=>s+x[0].split(/, | and /).length,0);
  return `<section class="stack" id="field">
  <div class="row" style="justify-content:space-between"><h4>The whole field: ${count} products, one verdict each</h4>
    <div class="row">${Object.entries(FV).map(([k,[c,l]])=>`<span class="pill ${c}">${l} · ${n(k)}</span>`).join('')}</div></div>
  <div class="field">${FIELD.map(([g,items])=>`<div class="card stack" style="gap:6px"><h3>${g}</h3><ul>${items.map(([nm,k,why])=>
    `<li><b>${nm}</b><span class="pill ${FV[k][0]}">${FV[k][1]}</span><span class="why">${why}</span></li>`).join('')}</ul></div>`).join('')}</div>
  <p class="small muted">The hosted routers and the other clouds' gateways fail the lock-in test by construction: each puts a third party, or another cloud's control plane, in the prompt path. No product on this map displaces one of the three candidates; the fact check looked for one. The table above goes deeper on the eleven options that needed a real comparison.</p>
</section>`}
