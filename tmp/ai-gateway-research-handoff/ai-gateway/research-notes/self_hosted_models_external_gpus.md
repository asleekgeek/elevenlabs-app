# Self-hosted open-weight models on external (non-Google) GPUs behind an AI gateway on GKE (state: December 2026)

Reading notes for the report writer:
- All dates are given where the source gives them. "Maturity" flags (alpha / beta / GA / sandbox / incubating / graduated) are taken from the cited source, not assumed.
- Source quality varies. Project docs, CNCF pages, Google Cloud docs and vendor docs are primary. Price indices, break-even articles and several comparison blogs are secondary or vendor-authored; they are marked "(secondary)" or "(vendor)". Two Qovery links resolve on a preview domain and one Harbor link on a mirror domain; treat those as lower confidence and re-verify before quoting.
- Research budget was exhausted before every sub-topic could be checked; unverified items are listed under Gaps, not asserted.

## 1. GPU broker / aggregator landscape in 2026 and how delivery form changes gateway integration

### Takeaway
"Neocloud" covers four different products: capacity sellers with managed Kubernetes (CoreWeave, Nebius, Crusoe, Lambda), developer platforms (Together, RunPod), marketplaces/brokers that hand out VMs through one API (Shadeform, SF Compute, Vast.ai, Prime Intellect), and inference aggregators that hand out OpenAI-compatible endpoints (Parasail, Prime Intellect Inference, Together). The delivery form decides the integration work: an OpenAI-compatible endpoint is just another gateway backend, whereas a VM or a managed cluster means the team runs the serving stack, networking and autoscaling itself.

### Cited Findings

Market structure
- Three business models are bundled under "neocloud": bare-metal capacity sellers (CoreWeave, Nebius, Crusoe, Lambda), developer platforms that bundle inference (Together AI, RunPod) and the open marketplace (Vast.ai). Together sells serverless per-token inference, provisioned throughput, dedicated endpoints per GPU-hour and GPU clusters (preemptible / on-demand / reserved). RunPod sells pods and serverless in two tiers, Secure Cloud and Community Cloud, with the advice "Confidential data belongs on Secure Cloud" (article dated 20 Oct 2026, secondary) — [ctaio.dev](https://ctaio.dev/en/ai-infrastructure/neoclouds)
- A second taxonomy (Feb 2026, vendor blog): hyperscalers; GPU clouds (full-service ones such as Lambda, CoreWeave, Nebius, Crusoe with managed Kubernetes / VPC / load balancers, plus bare-metal "concierge" providers); and aggregators (Shadeform, Vast.ai, RunPod, FluidStack, SF Compute, Brev). Service hierarchy: GPU machines are universal; managed Kubernetes or Slurm is common but not guaranteed; storage varies; load balancers and VPCs are often missing, and bare-metal providers "may expose every machine directly to the internet". The article's advice is to keep training in the hyperscaler and consider moving inference to GPU clouds — [Saturn Cloud](https://saturncloud.io/blog/gpu-clouds-aggregators-and-the-new-economics-of-ai-compute/)
- Managed Kubernetes and private connectivity per provider (table verified Oct 2026 by the author; preview-domain copy of a vendor blog, lower confidence): CoreWeave CKS (Direct Connect via Equinix / Megaport); Nebius Managed Service for Kubernetes (Cloud Interconnect); Crusoe Managed Kubernetes (Crusoe Cloud Interconnect); Lambda Managed Kubernetes on 1-Click Clusters (Direct Connect / ExpressRoute / GCP Interconnect / FastConnect on Lambda Private Cloud); Vultr VKE, DigitalOcean DOKS and Scaleway Kapsule (VPN / overlay); RunPod and Vast.ai have no managed Kubernetes and expose public endpoints. The same article says marketplaces and brokers (RunPod, Vast.ai, NVIDIA DGX Cloud Lepton with CoreWeave / Crusoe / Lambda / Nebius / Nscale behind it) are "harder to fit into a production setup that needs private networking, audit logs and compliance controls" — [Qovery blog (preview domain)](https://538-landing-page-v2-landing-page-v2.qovery.com/blog/where-to-find-gpu-capacity-2026-neoclouds)
- Directory descriptions (secondary): Shadeform is a marketplace to launch instances across many providers from one console / API; SF Compute is a marketplace for buying and reselling time on GPU clusters, driven by a CLI; Voltage Park offers on-demand, reserved clusters, bare metal, VMs and managed Kubernetes and merged with Lightning AI; Verda is the former DataCrunch (renamed Nov 2025); Radiant absorbed Ori (Feb 2026); Scaleway charges no egress fees — [The AI Engineering](https://theaiengineering.com/platforms/gpu-clouds)
- Aggregator list (secondary): Shadeform spans about 18 clouds at the clouds' own prices, H100 from $2.50 in the marketplace, SOC 2; Prime Intellect is a marketplace with its own clusters, H100 $3.50, SOC 2 Type I; Vast.ai H100 from $1.43, B200 $4.50; SF Compute is an order-book market with resale, SOC 2 Type II; also Hyperbolic, Mithril (formerly Foundry) and Lium — [bestneoclouds.com](https://bestneoclouds.com/gpu-cloud-providers)
- NVIDIA DGX Cloud Lepton is NVIDIA's marketplace layer across partner clouds — [NVIDIA](https://www.nvidia.com/en-us/data-center/dgx-cloud-lepton/)

Brokers that deliver VMs
- Shadeform is an abstraction over many clouds with two account modes: "Shade Cloud" (default; Shadeform's own account with the provider, the customer pays Shadeform; `shade_cloud: true`) and "Cloud Access" (bring your own cloud account / API key; `shade_cloud: false`). It also offers "Flex VM" (Shadeform-virtualised on partner bare metal) and a spot rental type — [Shadeform docs: concepts](https://docs.shadeform.ai/getting-started/concepts)
- Shadeform's REST API creates an instance with `POST api.shadeform.ai/v1/instances/create` given cloud, region and `shade_instance_type`; on out-of-capacity the documented pattern is to try the next instance type — [Shadeform docs: API](https://docs.shadeform.ai/interfaces/api)
- SF Compute delivers GPU-backed VMs attached to a pool, configured with an image and cloud-init, that wait for compute time from orders; "image download and boot process takes up to 10 minutes before SSH is available" — [SF Compute docs](https://docs.sfcompute.com/current/nodes)
- RunPod (secondary, figures as of June 2026): 31 data centres (14 Secure, 17 Community); Pods, Serverless, Community Cloud and Instant Clusters; H100 SXM $3.29, H200 $4.39, B200 $5.89 per GPU-hour — [Saturn Cloud report](https://saturncloud.io/reports/gpu-cloud-comparison-report)

Providers that deliver managed Kubernetes or clusters
- Nebius lists Managed Service for Kubernetes in all regions, Serverless AI (endpoints, per-second billing) and Managed MLflow — [Nebius docs](https://docs.nebius.com/overview/services)
- Together GPU Clusters offer H100 / H200 / B200 / GB200 with managed orchestration — [Together AI](https://www.together.ai/gpu-clusters)
- Prime Intellect offers dedicated clusters with Slurm and Kubernetes, InfiniBand, and on-demand clusters of 1 to 256 GPUs — [Prime Intellect compute](https://www.primeintellect.ai/compute)

Aggregators that deliver OpenAI-compatible endpoints
- Parasail aggregates AI hardware providers and sells three forms: Serverless (per-token), Elastic Endpoints (private, per-token at Serverless + 25%, sales-led, selected models) and Dedicated Instances (private GPU endpoints, GPU-hour billing, bring your own model). The API is fully OpenAI-compatible at base URL `api.parasail.io/v1` — [Parasail docs](https://docs.parasail.io/); [Parasail capacity products](https://docs.parasail.io/parasail-docs/products/capacity)
- Prime Intellect Inference exposes an OpenAI-compatible API for shared and dedicated endpoints; dedicated deployments run on on-demand capacity or the team's own cluster and are billed per GPU-hour from the RUNNING state, including idle time; serving types are "Hosted" or "Gateway" (routed to an external provider) — [Prime Intellect inference overview](https://docs.primeintellect.ai/inference/overview); [dedicated deployments](https://docs.primeintellect.ai/inference/dedicated-deployments)
- Prime Intellect claims a 99.9% uptime SLA for dedicated deployments (vendor marketing page) — [Prime Intellect inference](https://www.primeintellect.ai/inference)

### Inferences
- Delivery form maps to integration work roughly as follows. (a) OpenAI-compatible dedicated or serverless endpoint (Parasail, Prime Intellect, Together): the gateway on GKE adds one backend with an API key; no cluster, serving stack or autoscaler to operate, but the team gives up control of engine version, routing and weight supply chain. (b) Managed Kubernetes at a capacity seller (CoreWeave, Nebius, Crusoe, Lambda): the team deploys its own serving stack and an in-cluster inference gateway and exposes one endpoint per cluster to the GKE gateway; private interconnect is available. (c) VMs from a broker (Shadeform, SF Compute, Vast.ai): the team must also bring Kubernetes or a VM-level orchestrator (SkyPilot, dstack), network overlay and TLS, and should assume public IPs and missing load balancers.
- A broker in "bring your own cloud account" mode (Shadeform Cloud Access) keeps the contract and data path with the underlying provider, which matters for compliance; the default resold mode puts the broker in the billing and support path.
- Because brokers resell different underlying clouds, the security and network properties of a "Shadeform H100" differ per placement; a platform that needs uniform guarantees should restrict the allowed underlying providers.
- The price spread between marketplace listings (H100 from about $1.43 to $2.50) and full-service neoclouds (about $4 to $6, see section 5) is the price of managed Kubernetes, VPC, private connectivity and SLAs.

### Gaps
- Whether Shadeform or SF Compute currently offer managed Kubernetes clusters (rather than only VMs) was not verified.
- SLAs, compliance attestations and data-processing terms per broker were not verified beyond the SOC 2 mentions in a secondary directory.
- Voltage Park, Hyperbolic, Mithril and Lium were only seen in secondary directories; no primary documentation was read.
- No source was found that compares brokers on capacity reliability (how often an on-demand request is actually fulfilled).

## 2. Connectivity and topology between GKE and GPU clusters outside Google Cloud

### Takeaway
Google's managed multi-cluster inference routing cannot include non-GCP clusters (targets must be GKE clusters in the same VPC), so the workable pattern in late 2026 is loosely coupled: one independent GPU cluster per vendor with its own inference gateway, reached from the GKE gateway as an HTTPS backend over mTLS, an overlay (Tailscale / NetBird / WireGuard) or a provider interconnect. GKE fleet attachment, Karmada / OCM, MultiKueue, SkyPilot and dstack help with governance, placement and provisioning, but none of them gives a mature, vendor-neutral multi-cluster data plane for online inference.

### Cited Findings

Google's own multi-cluster options
- GKE attached clusters: any conformant Kubernetes cluster with x86 nodes can be attached through the GKE Multi-Cloud API; this gives Connect gateway, fleet membership, Config Sync, Policy Controller and Cloud Service Mesh — [Google Cloud docs: attached clusters overview](https://docs.cloud.google.com/kubernetes-engine/multi-cloud/docs/attached/generic/concepts/overview)
- Third-party clusters registered to a fleet incur a per-vCPU charge — [Google Cloud docs: fleet creation](https://docs.cloud.google.com/kubernetes-engine/fleet-management/docs/fleet-creation)
- Attached clusters are "now included in the GKE Standard tier" (the anthos API validation was removed; release notes for Kubernetes 1.32 to 1.34), and they need outbound HTTPS to the gkemulticloud and kubernetesmetadata endpoints — [Google Cloud docs: supported versions](https://docs.cloud.google.com/kubernetes-engine/multi-cloud/docs/attached/generic/reference/supported-versions)
- Multi-cluster GKE Inference Gateway limitations: targets are GKE clusters; "all target clusters and the config cluster must be in the same VPC network. Cross-VPC load balancing isn't supported"; a 50-NEG limit; no Model Armor; it uses GCPInferencePoolImport, GCPBackendPolicy and AutoscalingMetric resources — [Google Cloud docs: about multi-cluster Inference Gateway](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/about-multi-cluster-inference-gateway)
- It requires GKE 1.34.1-gke.1127000 or later — [Google Cloud docs: set up multi-cluster Inference Gateway](https://docs.cloud.google.com/kubernetes-engine/docs/how-to/setup-multicluster-inference-gateway)
- "The GKE Gateway controller always uses GCE_VM_IP_PORT zonal NEG backends" — [Google Cloud docs: external Application Load Balancer](https://docs.cloud.google.com/load-balancing/docs/https)
- Google load balancers can reach external backends through an internet NEG (FQDN:port over the internet; Premium tier only; traffic billed at internet egress rates; regional internet NEGs need Cloud NAT) — [Google Cloud docs: internet NEG](https://docs.cloud.google.com/load-balancing/docs/negs/internet-neg-concepts); or through a hybrid NEG over Interconnect / VPN — [Google Cloud docs: hybrid NEG](https://docs.cloud.google.com/load-balancing/docs/negs/hybrid-neg-concepts)

Open multi-cluster inference routing
- The upstream InferencePoolImport API is "Alpha since v1.1.0" and may have breaking changes — [Gateway API Inference Extension: InferencePoolImport](https://gateway-api-inference-extension.sigs.k8s.io/api-types/inferencepoolimport)
- KubeCon EU 2026 co-located talk "Federated llm-d" (Elotl and IBM Research): building blocks are Cilium Cluster Mesh, InferencePool, InferencePoolImport, body-based routing (BBR), HTTPRoute and Nova; scheduling is tiered (a global BBR splits traffic, each cluster keeps an independent scheduler); advice is "Start with Loosely-coupled Federation" and set up inter-cluster network observability on day 0; tightly coupled federation is described as future work — [Federated llm-d slides](https://hosted-files.sched.co/colocatedeventseu2026/dc/federated-llmd.pdf)
- Cilium Cluster Mesh requires Cilium as the CNI in all clusters and routes pod IPs by tunnel or directly — [Cilium Cluster Mesh](https://cilium.io/use-cases/cluster-mesh/)

Fleet / placement control planes
- MultiKueue has been beta since Kueue v0.9; it uses a manager cluster and worker clusters and dispatches jobs (batch-oriented); docs are at v0.21 — [Kueue: MultiKueue](https://kueue.sigs.k8s.io/docs/concepts/multikueue/)
- Karmada became a CNCF graduated project (announcement 7 Sep 2026; v1.19) — [CNCF announcement](https://www.cncf.io/announcements/2026/09/07/cloud-native-computing-foundation-announces-karmada-graduation/)
- Open Cluster Management moved to CNCF Incubating on 4 Nov 2026 — [CNCF: Open Cluster Management](https://www.cncf.io/projects/open-cluster-management/)

Sky / multi-cloud orchestrators
- SkyPilot targets multiple Kubernetes clusters through kubeconfig contexts, with `kubernetes.allowed_contexts` and ordered failover — [SkyPilot docs: multiple Kubernetes clusters](https://docs.skypilot.co/en/stable/reference/kubernetes/multi-kubernetes.html)
- SkyServe is "currently in beta" and "not recommended for external/production serving" — [SkyPilot docs: SkyServe](https://docs.skypilot.co/en/latest/serving/sky-serve.html)
- SkyPilot Endpoints (announced 23 Jun 2026; early access on the commercial SkyPilot Platform): multi-cluster inference behind one endpoint URL, with placement, scaling and failure recovery across clusters; built on vLLM, llm-d and KServe with KEDA and Gateway API Inference Extension routing, including scale-to-zero. The announcement states that Kubernetes-native stacks (KServe, llm-d, Dynamo) are single-cluster — [SkyPilot blog](https://skypilot.ai/blog/skypilot-endpoints); [SkyPilot Platform docs](https://platform-docs.skypilot.co/features/endpoints)
- dstack (MPL-2.0) is a control plane across GPU clouds, Kubernetes and on-prem; 0.20.21 (May 2026) added multiple Kubernetes clusters; 0.20.20 added a Dynamo integration; 0.21.0 (Aug 2026) added gateway replicas; "services" are inference endpoints — [dstack on GitHub](https://github.com/dstackai/dstack)

Virtual-kubelet / cluster-extension approaches
- interLink has been a CNCF Sandbox project since 4 Mar 2025 — [CNCF: interLink](https://www.cncf.io/projects/interlink/)
- interLink v0.6.3 (16 Nov 2026) added guides for vLLM and LiteLLM on offloaded GPUs — [interLink changelog](https://github.com/interlink-hq/interLink/blob/main/CHANGELOG.md)
- interLink describes itself as in an "early development phase" with breaking changes expected and as best suited to batch-like payloads — [interLink docs](https://interlink-project.dev/docs/intro); its README lists "Long-running Services" and "Kubernetes Federation" as out of scope — [interLink on GitHub](https://github.com/interlink-hq/interLink)
- Liqo (latest v1.3.0) has modular networking (WireGuard gateways), authentication and offloading; virtual nodes can expose GPU resources — [Liqo releases](https://github.com/liqotech/liqo/releases); [Liqo docs: offloading](https://docs.liqo.io/en/latest/features/offloading.html)
- Cast AI OMNI is powered by Liqo and extends EKS / GKE / AKS clusters to AWS / GCP / OCI edge locations, with "Future support planned for alternative cloud providers" — [Cast AI docs](https://docs.cast.ai/docs/omni-overview)

Overlay networks
- The Tailscale Kubernetes operator provides ingress, egress, cross-cluster routing (through an egress Service) and an API-server proxy — [Tailscale Kubernetes operator](https://tailscale.com/docs/kubernetes-operator); [quickstart](https://tailscale.com/docs/kubernetes-operator/quickstart)
- Tailscale multi-cluster ingress with regional routing needs the Premium or Enterprise plan — [Tailscale docs](https://tailscale.com/docs/kubernetes-operator/ingress/multi-cluster)
- The NetBird Kubernetes operator is at v0.9.0 (26 Oct 2026, pre-1.0); patterns are NetworkRouter, sidecar, API-server proxy and Gateway API (beta) — [NetBird operator (pkg.go.dev)](https://pkg.go.dev/github.com/netbirdio/kubernetes-operator); [NetBird Kubernetes use cases](https://docs.netbird.io/use-cases/kubernetes)

Cost of the network path
- Google internet egress, Premium Tier to North America: $0.12/GiB up to 1,024 GiB, $0.11 up to 10,240 GiB, $0.08 above. Standard Tier: 200 GiB free, then $0.085 / $0.065 / $0.045. CoreWeave, Lambda, Crusoe and Nebius post no network egress charge (Nebius Standard object storage egress $0.015/GiB). The EU Data Act bans switching charges from 12 Jan 2027. A 70B checkpoint is about 912 GiB under the MLPerf Storage rules (report dated 8 Nov 2026, secondary) — [Rillor report](https://rillor.com/insights/pdf/gpu-cloud-costs-beyond-the-hourly-rate.pdf); Standard Tier table — [Google Cloud Network Service Tiers pricing](https://cloud.google.com/network-tiers/pricing)
- Interconnect pricing: data transfer out over Interconnect in the US $0.02/GiB; Partner Interconnect 100-Mbps VLAN attachment $0.0625/hr; Cross-Cloud Interconnect 10 Gbps $5.60/hr — [Google Cloud Interconnect pricing](https://cloud.google.com/network-connectivity/docs/interconnect/pricing)
- Cross-Cloud Interconnect targets AWS, Azure, OCI and Alibaba; no neoclouds are listed — [Google Cloud docs: Cross-Cloud Interconnect](https://docs.cloud.google.com/network-connectivity/docs/interconnect/concepts/cci-overview)

Precedent for the reverse direction
- OpenAI at Google Cloud Next 2026 (third-party summary of the talk): Kubernetes control planes stay in the primary provider; GPU nodes in Google Cloud join as remote workers over Cloud Interconnect with BGP; ingress endpoints stay consistent; RoCE is used instead of InfiniBand — [ZenML LLMOps database](https://www.zenml.io/llmops-database/scaling-multi-node-gpu-inference-on-google-cloud-with-kubernetes)

### Inferences
- The multi-cluster GKE Inference Gateway cannot span neocloud clusters: it requires GKE targets in one VPC. Attaching a neocloud cluster to the fleet gives governance (Connect gateway, Config Sync, Policy Controller), not a data path, and adds a per-vCPU fee.
- The GKE Gateway controller only builds zonal VM NEGs, so the managed GKE Gateway cannot point directly at an external FQDN. External GPU endpoints therefore have to be reached either from an in-cluster gateway (for example Envoy AI Gateway with an FQDN backend, see section 4) or from a separately configured load balancer with an internet or hybrid NEG.
- Recommended baseline (inference from the Federated llm-d advice, the Envoy AI Gateway two-tier architecture in section 4 and the limits above): one cluster per vendor, each with its own inference-aware gateway and a single authenticated HTTPS endpoint; the GKE AI gateway treats each as an OpenAI-compatible backend. This is also the only shape that works unchanged for brokers that only deliver endpoints.
- Three network options in rising order of effort: (1) public HTTPS with mTLS and an IP allow-list; (2) an overlay (Tailscale / NetBird / plain WireGuard) so the GPU cluster exposes nothing publicly, which suits brokered VMs with public IPs; (3) Partner Interconnect to capacity sellers that support it (CoreWeave, Nebius, Crusoe, Lambda), which makes sense only at steady high volume.
- Egress cost of inference traffic itself is negligible because request and response bodies are kilobytes; the cost that matters is weight transfer. Pulling a 200 GiB model from Cloud Storage to a neocloud at $0.12/GiB is about $24 per uncached pull (200 x 0.12), which is paid on every cold node unless weights are cached at the vendor (section 6). Neoclouds that charge no egress make the return direction free.
- Virtual-kubelet approaches (interLink, Liqo) make remote GPUs look like nodes of the GKE cluster, but interLink explicitly excludes long-running services, and stretching one cluster over the WAN couples pod networking and control-plane availability to the link. They fit batch and fine-tuning better than online serving.
- MultiKueue, Karmada and OCM solve "which cluster gets this workload" and policy propagation; none routes requests. They become relevant in the later platform phase (batch inference, fine-tuning, GitOps across clusters) rather than for the first self-hosted endpoint.
- Lock-in view: SkyPilot Endpoints is the closest product to "one endpoint across neoclouds" but is early access on a commercial platform; the open pieces (InferencePoolImport alpha, SkyServe beta) are not production-grade yet.

### Gaps
- Admiralty's current status was not found.
- Whether Private Service Connect can front non-Google endpoints for this use was not verified.
- No measured latency data between GKE regions and specific neocloud sites was found; the added round-trip must be measured per provider and region.
- Prices and partner lists for neocloud-side interconnect products were not verified against primary sources.
- Liqo with GKE Autopilot / Dataplane V2 compatibility was not checked.

## 3. Model serving stacks in 2026

### Takeaway
vLLM is the default engine (SGLang is the main alternative for workloads with long shared prefixes; TGI is in maintenance mode), and the Kubernetes layer has consolidated around llm-d 1.0 (CNCF sandbox), which KServe's LLMInferenceService wraps. Every credible stack exposes an OpenAI-compatible API, autoscales on queue and KV-cache signals rather than GPU utilisation, and needs deliberate weight caching because cold starts are measured in minutes.

### Cited Findings

Engines
- vLLM v0.34.0 (16 Nov 2026) has the broadest model and hardware coverage; SGLang v0.5.23 (2 Nov 2026) is preferred for long shared prefixes. NVIDIA NIM in production needs NVIDIA AI Enterprise ($4,500 per GPU per year or about $1 per GPU-hour), is NVIDIA-only, and its model-free containers run vLLM and SGLang engines. TGI is in maintenance mode with the repository archived; last release v3.3.7 (19 Dec 2025); Hugging Face recommends vLLM or SGLang (vendor blog, secondary) — [Qovery blog](https://www.qovery.com/blog/vllm-tgi-nvidia-nim-self-hosted-inference-server-gpu-cost)
- vLLM's OpenAI-compatible server implements Completions, Chat Completions, the Responses API and more; its dynamic LoRA load / unload endpoints "should ONLY be used for local development" — [vLLM docs](https://docs.vllm.ai/en/latest/serving/openai_compatible_server)
- Version baseline from a secondary reference: Dynamo 1.4.2, AIBrix 0.7.0, SGLang 0.5.19, Ray 2.58.0 / KubeRay 1.7.0, NIM 2.0.12 versus a Dynamo-based NIM 3.0 (versions differ slightly from other sources because of publication date) — [atomai Kubernetes docs](https://docs.atomai.click/kubernetes-docs/en/ai-ml/04-inference-frameworks)

Kubernetes serving layers
- Options table (verified Oct 2026 by the author, secondary): vLLM production-stack Helm chart 0.1.13 (29 Sep 2026; router does round-robin / session affinity, prefix-aware routing in progress, LMCache integration); KServe v0.21.0 (25 Sep 2026; CNCF incubating; LLMInferenceService is built on llm-d); llm-d v0.10.0 (29 Sep 2026; pins vLLM 0.30.0; CNCF sandbox); NVIDIA NIM Operator v3.1.2 (12 Aug 2026); LeaderWorkerSet for multi-node models — [vdf.ai](https://vdf.ai/blog/host-llm-on-kubernetes)
- llm-d v1.0 (20 Oct 2026): stable v1 API, multi-tenant QoS, zero-downtime upgrades, more than 500 contributors from 25 organisations, vLLM and SGLang engines, NVIDIA / AMD / Intel / TPU accelerators, ModelExpress peer-to-peer weight transfer. Listed as future work: active-active routers and request fail-over / migration — [llm-d blog](https://llm-d.ai/blog/llm-d-v1.0-state-of-the-art-inference-ready-for-day-2)
- llm-d has been a CNCF Sandbox project since 12 Mar 2026 — [CNCF: llm-d](https://www.cncf.io/projects/llm-d/)
- llm-d model servers are vLLM (default), SGLang and TensorRT-LLM; they expose OpenAI-compatible `/v1/completions` and `/v1/chat/completions`, `/health` and Prometheus metrics, and join an InferencePool through pod labels — [llm-d docs: model servers](http://llm-d.ai/docs/architecture/model-servers)
- llm-d v0.7.0 (12 May 2026) made standalone mode the default (deploy behind a generic proxy) and went kustomize-first; v0.8.0 (24 Jun 2026) renamed the Inference Scheduler to "llm-d Router"; AIBrix is positioned for high-density LoRA; NVIDIA Dynamo has a KV-aware router (Jul 2026, secondary) — [builderai.tools](https://builderai.tools/blog/serving-llms-on-kubernetes-llm-d-aibrix-dynamo)
- Framework comparison of KServe, Dynamo, Ray Serve, Kthena and llm-d (27 Oct 2026, vendor blog) — [Coroot](https://coroot.com/blog/llm-inference-on-kubernetes-and-observability)
- Ray Serve LLM offers OpenAI-compatible serving, prefix-aware routing, prefill / decode disaggregation and multi-LoRA with an LRU cache per replica — [Ray docs: Serve LLM](https://docs.ray.io/en/latest/serve/llm/index.html); [multi-LoRA guide](https://docs.ray.io/en/latest/serve/llm/user-guides/multi-lora.html)
- KubeAI is an operator for vLLM and Ollama with scale from zero and prefix-aware load balancing, without an Istio / Knative / Prometheus-adapter dependency; it serves OpenAI endpoints including `/v1/embeddings` and `/v1/rerank`; LoRA adapters are addressed as `<model>_<adapter>` — [KubeAI](https://www.kubeai.org/); [KubeAI LoRA guide](https://www.kubeai.org/how-to/serve-lora-adapters)
- LeaderWorkerSet and DisaggregatedSet are co-designed with llm-d; gang scheduling is alpha; a group restarts all-or-nothing — [LWS docs](https://lws.sigs.k8s.io/docs/overview)
- NVIDIA Dynamo LoRA: dynamic load / unload; supported on vLLM, experimental on SGLang, not supported on TensorRT-LLM (docs reference v1.6.1) — [NVIDIA Dynamo docs](https://docs.nvidia.com/dynamo/kubernetes/operations/lo-ra-adapters)

Autoscaling and scale-to-zero
- GPU utilisation is an unreliable scaling signal (pegged near 100% during batching); use queue depth, in-flight requests and KV-cache usage — [llm-d docs: workload autoscaling guide](http://llm-d.ai/docs/guides/workload-autoscaling)
- llm-d recommends KEDA with endpoint-picker (EPP) metrics; scale-to-zero is supported through KEDA — [llm-d docs: autoscaling operations](https://llm-d.ai/docs/operations/autoscaling); [llm-d docs: autoscaling architecture](http://llm-d.ai/docs/architecture/autoscaling)
- Source conflict on the Workload Variant Autoscaler (WVA): the architecture page labels WVA "Deprecated" — [llm-d architecture: autoscaling](http://llm-d.ai/docs/architecture/autoscaling); the well-lit-path page still lists WVA and says only that the "VariantAutoscaling CRD is deprecated as of llm-d 0.8.0" — [llm-d well-lit path: workload autoscaling](https://llm-d.ai/docs/well-lit-paths/foundations/workload-autoscaling)
- Secondary report (7 Nov 2026): Kubernetes v1.37 (26 Aug 2026) enables HPA scale-to-zero by default for object / external metrics; a replica takes about 240 s to become Ready in llm-d's 8B-parameter, TP=1 example; EPP flow control buffers requests during scale-from-zero, and a queued request is lost if the picker restarts — [Rillor report](https://rillor.com/insights/pdf/deploying-llms-on-kubernetes.pdf)
- vLLM scaling signals (`vllm:num_requests_waiting`, KV-cache usage and others); the vLLM production-stack router returns 503 while scaled to zero; recommendation to keep a warm floor (vendor) — [Tensormesh](https://tensormesh.ai/learn/vllm-autoscaling/)

Cold start
- AWS measurements (1 Sep 2026): loading 60 to 200 GiB from object storage to GPU takes 80 to 460 s with the default Run:ai Model Streamer on p5.48xlarge; a tuned 64 GiB model went from 82 s to 65 s on first launch and 16 s on later launches on the same node; torch.compile (about 53 s) dominates below roughly 100 GiB; a 203 GiB model's weights take about 423 s. Run:ai Model Streamer is a supported loader in vLLM and SGLang — [AWS Containers blog](https://aws.amazon.com/blogs/containers/fast-model-loading-for-ai-inference-on-amazon-eks)
- llm-d guidance: pin `--revision` to a commit SHA; use a node-local hostPath cache or an RWX PVC cache; point `HF_ENDPOINT` at a private hub such as MatrixHub — [llm-d docs: model loading and startup](http://llm-d.ai/docs/operations/startup/model-loading-and-startup)

### Inferences
- For a team that wants to avoid lock-in, the low-risk stack is vLLM + llm-d (directly, or through KServe LLMInferenceService where KServe is already in use): CNCF-hosted, engine-neutral, multi-accelerator, and the same router is what Google runs as the managed GKE Inference Gateway (section 4), so skills transfer in both directions.
- NIM / NVIDIA AI Enterprise adds a per-GPU licence (about $1 per GPU-hour) on top of rent; on rented H100s at $3 to $5 per hour that is a 20 to 30% uplift, which needs a specific justification (support contract, optimised engines).
- KubeAI or the vLLM production-stack are simpler for one or two models on one cluster, but their routing is less cache-aware than llm-d and production-stack fails requests (503) while scaled to zero; they are reasonable for a first pilot, less so as the long-term platform layer.
- vLLM documents its runtime LoRA endpoints as development-only, so multi-LoRA in production should be managed declaratively by the serving layer (llm-d / KServe, AIBrix, Dynamo, Ray Serve, KubeAI) rather than by calling the engine's admin endpoints.
- Cold start on a brokered GPU is the sum of provisioning (up to about 10 minutes for an SF Compute VM, section 1), weight download (80 to 460 s uncached), engine start and compile; realistic end-to-end figures are several minutes to tens of minutes from nothing, and about 16 to 65 s only when the node and weights are already warm. This drives the standby design in section 5.
- The WVA conflict in llm-d's own docs suggests KEDA with EPP metrics is the safe autoscaling choice at 1.0.

### Gaps
- Triton / Dynamo-Triton status in 2026 was not researched.
- AIBrix primary documentation was not read; claims about it come from secondary sources.
- The vLLM production-stack's current prefix-aware routing status is from a secondary source dated Oct 2026.
- No independent benchmark comparing llm-d, KServe, Dynamo and Ray Serve on identical hardware was found.
- Kthena and KAITO were not examined in depth.

## 4. Inference-aware routing and how it composes with a multi-provider AI gateway

### Takeaway
The Gateway API Inference Extension's InferencePool is GA and is implemented by the llm-d Router endpoint picker; it does replica selection inside one cluster using queue, KV-cache, prefix and LoRA signals. The upstream multi-provider gateway does provider and cluster selection, authentication, token accounting and fallback. The two tiers are designed to stack, and Envoy AI Gateway and agentgateway both document that composition, including "self-hosted primary, cloud fallback".

### Cited Findings

Inference extension status
- InferencePool has been "GA since v1.0.0". The endpoint picker (EPP) tracks KV-cache utilisation, queue length and loaded LoRA adapters; there is one EPP per pool and an HTTPRoute may reference several pools; `endpointPickerRef` is optional since v1.5.0 — [Gateway API Inference Extension: InferencePool](https://gateway-api-inference-extension.sigs.k8s.io/api-types/inferencepool)
- The Go module is at v1.6.2 (15 Sep 2026). The full EPP, the InferenceObjective and InferenceModelRewrite APIs and body-based routing moved to `llm-d/llm-d-router` and `llm-d/llm-d-inference-payload-processor`; the SIG repository keeps the InferencePool API, a lightweight EPP and conformance tests — [pkg.go.dev: gateway-api-inference-extension](https://pkg.go.dev/sigs.k8s.io/gateway-api-inference-extension)
- The extension works with any gateway that supports ext-proc and Gateway API (Envoy Gateway, kgateway, GKE Gateway); it is intended to integrate self-hosted models "alongside model-as-a-service providers in a higher level AI Gateways like LiteLLM, Gloo AI Gateway, or Apigee"; production deployments should use the llm-d-router EPP — [Gateway API Inference Extension site](https://gateway-api-inference-extension.sigs.k8s.io/)
- InferencePoolImport (multi-cluster) is alpha since v1.1.0 — [InferencePoolImport](https://gateway-api-inference-extension.sigs.k8s.io/api-types/inferencepoolimport)

Google's managed variant
- GKE Inference Gateway is the llm-d Router in gateway mode, managed by Google; only regional GatewayClasses are supported — [Google Cloud docs: about GKE Inference Gateway](https://cloud.google.com/kubernetes-engine/docs/concepts/about-gke-inference-gateway); [deploy GKE Inference Gateway](https://docs.cloud.google.com/kubernetes-engine/docs/how-to/deploy-gke-inference-gateway)
- Google's llm-d 1.0 post (20 Oct 2026, vendor): prefix-aware routing plus host-memory offload cut median time-to-first-token by more than 85% and raised throughput 2.4x versus a plain Service on TPUs; the Gemini platform doubled its prefix-cache hit rate from 35% to 70% using GKE Inference Gateway — [Google Cloud blog](https://cloud.google.com/blog/topics/ai-infrastructure/llm-d-1-0-an-open-source-stack-for-distributed-inference?hl=en)
- Multi-cluster GKE Inference Gateway announcement (17 Mar 2026) — [Google Cloud blog](https://cloud.google.com/blog/products/containers-kubernetes/multi-cluster-gke-inference-gateway-helps-scale-ai-workloads); its GKE-only, same-VPC limits are cited in section 2 — [Google Cloud docs](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/about-multi-cluster-inference-gateway)

Composition with multi-provider gateways
- Envoy AI Gateway (docs v1.1) accepts an InferencePool as a backendRef from an HTTPRoute or an AIGatewayRoute (v1beta1); one route can mix InferencePool and AIServiceBackend backends; token rate limiting applies — [Envoy AI Gateway: InferencePool support](https://aigateway.envoyproxy.io/docs/capabilities/inference/inferencepool-support); [AIGatewayRoute + InferencePool](https://aigateway.envoyproxy.io/docs/capabilities/inference/aigatewayroute-inferencepool)
- In the API code, InferencePool is the only supported non-default backend kind, and `modelNameOverride` / header mutation are ignored for InferencePool backends — [envoyproxy/ai-gateway source](https://github.com/envoyproxy/ai-gateway/blob/main/api/v1beta1/ai_gateway_route.go)
- Envoy AI Gateway provider fallback uses prioritised backendRefs (priority 0 / 1) with BackendTrafficPolicy retries, and FQDN Backend resources for external hosts — [Envoy AI Gateway: provider fallback](https://aigateway.envoyproxy.io/docs/capabilities/traffic/provider-fallback)
- Envoy AI Gateway providers: Gemini on AI Studio through the OpenAI-compatible endpoint; Vertex AI through its native schema; self-hosted vLLM through the OpenAI schema — [supported providers](https://aigateway.envoyproxy.io/docs/capabilities/llm-integrations/supported-providers/); [connect providers](https://aigateway.envoyproxy.io/docs/capabilities/llm-integrations/connect-providers)
- Envoy AI Gateway two-tier reference architecture (15 Jul 2025): a Tier 1 gateway cluster routes to external providers or to Tier 2 gateways inside self-hosted model clusters; gateways can be in different clusters or clouds — [Envoy AI Gateway blog](https://aigateway.envoyproxy.io/blog/envoy-ai-gateway-reference-architecture)
- KServe LLMInferenceService wraps llm-d and "can run behind the AI Gateway in the same cluster or a different one" (v0.20 docs) — [KServe docs](https://kserve.github.io/website/docs/model-serving/generative-inference/llmisvc/llmisvc-envoy-ai-gateway)
- agentgateway failover uses priority groups and a health policy (eviction on 5xx / 429), with a documented example "Self-hosted primary, cloud fallback" (vLLM, then OpenAI) and power-of-two-choices load balancing within a group — [agentgateway: failover](https://agentgateway.dev/docs/kubernetes/latest/documentation/llm/failover); [load balancing](https://agentgateway.dev/docs/kubernetes/latest/documentation/llm/load-balancing)
- agentgateway also supports inference routing to an llm-d InferencePool — [agentgateway: inference](https://agentgateway.dev/docs/kubernetes/latest/inference)

### Inferences
- Division of labour: the GKE-hosted AI gateway (tier 1) owns identity, quotas, token cost accounting, model-name mapping and provider / cluster choice with priority-based fallback; the per-cluster inference gateway (tier 2: any ext-proc gateway + InferencePool + llm-d Router) owns replica choice. InferencePool can only be a local backendRef, so a pool in a remote neocloud cluster is reached as an FQDN / OpenAI-schema backend, not as an InferencePool.
- The tier 1 gateway cannot see KV-cache state in remote clusters. If the same model runs in two vendor clusters, splitting a conversation across them destroys prefix-cache hits; keep traffic sticky per session or tenant at tier 1 (or run active-passive between clusters) and let tier 2 do the cache-aware work.
- Queueing at tier 2 can hide saturation from tier 1: EPP flow control buffers requests instead of returning 429 / 503, so tier 1 fallback driven by error codes will not fire. Set explicit request and time-to-first-token timeouts at tier 1 and bound the EPP queue so overload surfaces quickly.
- Model-name mapping must be done at tier 1 for the remote clusters, because Envoy AI Gateway ignores `modelNameOverride` for InferencePool backends and the remote cluster expects its own served model name.
- If the remote GPUs are consumed as a broker's OpenAI-compatible dedicated endpoint, tier 2 is the broker's problem and the cache-aware routing quality is unknown; this is the price of the simpler integration.
- If the team later runs any GPUs on Google Cloud, the same InferencePool manifests work on the managed GKE Inference Gateway, so this API is a low-regret choice.

### Gaps
- No source was found that documents LiteLLM, Kong or Portkey using InferencePool directly; they would treat a self-hosted cluster as an OpenAI-compatible URL.
- No published measurement was found of fallback behaviour (time to switch, error budget) for a tier 1 gateway in front of EPP flow control.
- Maturity of mixing InferencePool and external backends in one AIGatewayRoute beyond the docs example (production reports) was not found.
- How tier 1 gateways propagate streaming cancellation and token usage from vLLM across clusters was not researched.

## 5. Self-hosted models as failover for, or replacement of, SaaS models: standby modes and cost heuristics

### Takeaway
Self-hosting on rented GPUs is cheaper than hosted APIs only at sustained utilisation (published 2026 break-evens range from about 10% to more than 100% of one GPU's capacity depending on model and API price), and an always-warm standby costs roughly $2,300 to $3,200 per H100 per month before staff. For a pure backup role, a pay-per-token open-model endpoint is usually the cheapest warm standby, with owned GPU capacity justified once there is a steady base load ("own the base, rent the peak").

### Cited Findings

GPU rental prices, November 2026 (all secondary price trackers)
- gpucompare index (29 Nov 2026): H100 SXM median $4.39 (low $1.73 on Vast), H200 $5.29, B200 $8.99, A100 80GB $2.00, L40S $2.25 — [gpucompare](https://gpucompare.com/price-index)
- askgpu index medians: B200 $6.99, H200 $4.47, H100 SXM $4.14, A100 $1.79, L40S $1.57 — [askgpu](https://askgpu.com/gpu-price-index)
- amcompute (22 Nov 2026, 119 clouds): B300 $8.38, B200 $6.82, H200 $4.44, H100 SXM $3.49, A100 $1.79, L40S $1.50 — [amcompute](https://www.amcompute.com/gpu-cloud-prices)
- GPUwerk (7 Nov 2026): H100 SXM $2.69 to $6.88, typical neocloud $3.99 to $4.89; H200 $4.59 to $5.99; B200 $7.69 to $8.60. Prices are rising: the Silicon Data H100 index is $3.04 versus $2.00 on 9 Dec 2025, and its B200 index is $6.80, up from $5.62 on 1 Sep 2026 — [GPUwerk](https://gpuwerk.com/blog/h100-h200-b200-rental-prices)
- Ornn settled prices (28 Nov 2026): H100 $3.13, H200 $7.13, B200 $9.53 — [Ornn](https://data.ornn.com/gpu-cloud-price-comparison). Conflict: Ornn's H200 figure is well above the list medians ($4.44 to $5.29) from [amcompute](https://www.amcompute.com/gpu-cloud-prices) and [gpucompare](https://gpucompare.com/price-index)
- Crusoe raises H100 from $3.90 to $4.50 and H200 from $4.29 to $5.40 on 1 Dec 2026; CoreWeave H100 $6.16 — [brandmediaworks](https://brandmediaworks.com/insights/gpu-cloud-providers)
- Hyperscaler H100 list prices: AWS $6.88, Google Cloud $11.06, Azure $12.29 per GPU-hour (26 Nov 2026) — [mofcloud](https://mofcloud.com/blog/2026-11-26-gpu-cloud-pricing)
- Further trackers: [economize](https://www.economize.cloud/resources/gpu/pricing/); typical H100 $4.25, B200 $8.50, H200 $5.40 — [aicomputetracker](https://aicomputetracker.com/gpu-rental-prices?chip=mi355x)

API prices and throughput
- API prices in Oct 2026: Gemini 3.8 Flash $0.75 / $3.75 per million input / output tokens (rising to $1.50 / $7.50 on 1 Jan 2027); GPT-6 Luna and Claude Haiku 5.5 $0.10 / $0.50. Hosted open models on Together: Llama 3.3 70B $1.04 / $1.04, Gemma 4 31B $0.39 / $0.97, gpt-oss-120B $0.15 / $0.60, DeepSeek V4 Flash $0.14 / $0.28, DeepSeek V4 Pro $1.32 / $3.96. Llama 3.3 70B produces about 900 to 1,850 output tokens/s per H100; two H100s cost about $5,560 per month; break-even is about 214k requests per month versus a mid-tier closed API and about 594k versus hosted Llama (requests of 8k input / 1k output tokens) — [kunalvohra.com](https://kunalvohra.com/blog/self-hosting-llm-vs-api-cost). Conflict: Gemini 3.8 Flash is listed at $0.825 / $4.125 by [Lium](https://lium.io/blog/cost-per-million-tokens-self-host-vs-api)
- Lium benchmark (10 Nov 2026, vendor), one H100 at $1.40/hr with vLLM: Qwen3.8-27B gives 48 tokens/s at 1 concurrent request, 632 at 16 and 1,580 at 64 (time-to-first-token 1.6 s), which is $0.25 per million output tokens at 64 concurrent; Nemotron 3.5 Lightning 2,801 tokens/s at 64, $0.14 per million; break-even at 11% and 41% of sustained capacity; single-request traffic is cheaper through an API — [Lium](https://lium.io/blog/cost-per-million-tokens-self-host-vs-api)
- OpenRouter (12 Nov 2026, vendor): break-even load = GPU rent divided by the API cost of the same hour of tokens. DeepSeek V4.1 Flash on 4x H200 never breaks even against the cheapest zero-data-retention endpoint; 2x B200 needs 76% load at $3.70; Qwen3.8 27B on an RTX 3090 breaks even at 6 to 12% — [OpenRouter](https://openrouter.ai/blog/insights/self-hosted-llm-vs-api/)
- Nadir (21 Oct 2026, vendor): an H100 flat out costs $0.139 per million blended tokens; real traffic keeps a peak-sized fleet about 32% busy; break-even is 14% utilisation versus Gemini 3.8 Flash ($1.023 blended) and 29% versus Qwen Plus, and never versus Haiku 5.5 or GPT-OSS 20B on Groq; a hybrid of 5 GPUs plus API overflow costs $14,054 per month versus $20,075 for 11 peak-sized GPUs ("Own the base, rent the peak") — [Nadir](https://getnadir.com/blog/self-hosted-llm-vs-api-break-even-hybrid-routing)
- RBlock (13 Nov 2026): Qwen3.8-27B on an H100 with SGLang at 50 concurrent costs $0.71 per million output tokens at a median rent of $4.41 (break-even 23% versus the median API price, 51% versus the cheapest); gpt-oss-120b costs $0.26 per million on 4x H100 and $0.24 on 1x H200; excludes staff, storage, egress and idle time — [RBlock report](https://rblocklabs.com/reports/rblock-inference-engines-2026.pdf)
- Bowles (30 Nov 2026): Qwen3-30B-A3B breaks even at 34.6% utilisation with $1,500 per month of operations cost (19.6% on rent only); gpt-oss-120b needs 167% of one H200 or 63% of two B200s — [sulayman-bowles.dev](https://sulayman-bowles.dev/research/ai-systems/self-host-or-api-open-model-break-even)
- CelestInfo (11 Aug 2026): one H100 $2,332.70 per month; with 20% of an engineer $5,666; with a second H100 for failover $7,848.73; the engineer cost flips the verdict — [CelestInfo](https://www.celestinfo.com/self-hosting-llm-vs-api-cost.html)
- Llama 3.3 70B FP8 at 1,850 tokens/s on an H100 at $3.49/hr costs $0.52 per million tokens at 100% utilisation, $1.05 at 50% and $5.24 at 10% — [automatedwealthlab](https://automatedwealthlab.com/self-hosted-llm-vs-api-cost-breakeven-2026)
- Formula walkthrough: an H100 at $3.49/hr versus DeepSeek V4 Pro at $3.50 per million output tokens breaks even at about 280 tokens/s sustained — [optinest](https://optinest.de/ai-infrastructure/inference/token-economics/self-hosting-open-weight-llms-vs-a-managed-api-the-break-even); calculator — [velofy](https://velofy.co/benchmarks/self-host/)

Readiness times relevant to standby design
- Model load with tuned streaming: 65 s first launch, 16 s subsequent on the same node for 64 GiB; 80 to 460 s default for 60 to 200 GiB — [AWS Containers blog](https://aws.amazon.com/blogs/containers/fast-model-loading-for-ai-inference-on-amazon-eks)
- About 240 s for a new replica to become Ready in llm-d's 8B example; EPP flow control buffers requests during scale-from-zero — [Rillor report](https://rillor.com/insights/pdf/deploying-llms-on-kubernetes.pdf)
- Up to 10 minutes of image download and boot before SSH on an SF Compute VM — [SF Compute docs](https://docs.sfcompute.com/current/nodes)
- Gateways implement the switch with priority groups and health eviction on 5xx / 429 — [agentgateway failover](https://agentgateway.dev/docs/kubernetes/latest/documentation/llm/failover); [Envoy AI Gateway provider fallback](https://aigateway.envoyproxy.io/docs/capabilities/traffic/provider-fallback)

### Inferences
- Standby tiers and what they cost (derived from the figures above):
  - Hot: replicas loaded and taking a trickle of traffic. Failover in seconds. Cost is full rent: one H100 at the $4.39 median is about $3,205 per month (4.39 x 730 h); at $3.13 to $3.49 about $2,285 to $2,550.
  - Warm: GPU nodes rented and weights on local disk, serving pods scaled to zero or one. Readiness about 16 to 65 s for mid-size models. Cost is nearly the same as hot, because the rent is for the GPU, not the pod.
  - Cold: nothing rented; provision on failure. Readiness is provisioning (up to about 10 minutes) plus download (80 to 460 s) plus start-up, and assumes capacity is available at that moment, which in a market with rising prices is not guaranteed. Suitable for prolonged outages or planned migration, not for per-request failover.
  - Serverless standby: a per-token OpenAI-compatible endpoint for the same open model (Parasail, Together, Prime Intellect shared). No idle cost and immediate availability, but shared capacity and third-party data handling.
- Failover is a step load: when the SaaS model fails, 100% of its traffic arrives at once. A standby sized below peak must shed or queue; the upstream gateway should rate-limit or prioritise tenants during failover, and the standby must be load-tested at failover volume.
- Heuristic for "backup versus primary": compute break-even load = hourly GPU rent / (tokens per hour at realistic concurrency x API price). With late-2026 numbers, mid-size open models (about 27 to 30B parameters) on one H100 break even at roughly 11 to 35% sustained utilisation against mid-priced APIs, while large models (120B class) on multi-GPU nodes often need more than 60% or never break even against the cheapest hosted endpoints. Adding staff cost can more than double the monthly figure.
- The announced Gemini 3.8 Flash price doubling on 1 Jan 2027 and rising GPU rents move the break-even in opposite directions; any business case should be recomputed with January 2027 prices.
- A practical progression: (1) add an open-model per-token endpoint as gateway fallback (no fixed cost); (2) when a steady base load exists, rent a small reserved pool sized for the base and overflow to SaaS or per-token endpoints; (3) only then consider self-hosted as primary with SaaS as the fallback.
- A failover model is a different model: prompts, tool-calling formats and output quality differ, so the fallback route needs its own evaluation set and possibly per-model prompt variants at the gateway.

### Gaps
- No published sizing guidance was found specifically for SaaS-to-self-hosted failover (how much warm capacity for a given SaaS volume).
- The quality gap between Gemini models and the candidate open-weight models was not researched.
- Reserved / committed-use prices and minimum terms at neoclouds were not collected; all prices are on-demand list or index values.
- Most cost sources are vendor or individual blogs with their own assumptions (concurrency, request shape); none is an independent audited benchmark.
- Capacity availability (probability of obtaining an on-demand H100 / H200 within minutes) was not quantified by any source.

## 6. Model repository / registry options and supply-chain controls

### Takeaway
Two patterns dominate: a Hugging Face-compatible private hub or mirror, and OCI packaging (ModelPack / KitOps) in the registry the team already runs (Artifact Registry or Harbor), delivered to pods as Kubernetes image volumes, which have been stable since v1.36 and are the only delivery path that is both node-cached and admission-verifiable. Metadata registries (Kubeflow Hub, MLflow) sit on top and do not store weights.

### Cited Findings

Hugging Face Hub as the repository
- Hugging Face Team is $20 per user per month, Enterprise from $50, Enterprise Plus custom; 1 TB private storage per seat plus pay-as-you-go; features include audit logs, resource groups, storage regions / data residency, gating and token management; network access controls are Enterprise Plus only; the resolver is rate-limited per 5-minute window — [Hugging Face docs: enterprise](https://huggingface.co/docs/hub/en/enterprise)
- Secondary (10 Oct 2026): Xet storage replaced Git LFS; Hugging Face discontinued the on-prem Private Hub in favour of the managed Enterprise Hub; an air gap has to be built with a proxy registry or mirror — [thelocallyhostedai.com](https://thelocallyhostedai.com/posts/hugging-face-model-hub-for-self-hosted-deployments)
- Hub scanning: ClamAV on files under 2 GB per commit, pickle import scanning and Protect AI Guardian, described as "not 100% foolproof"; ModelScan v0.8.8 and picklescan v1.0.5 (1 Jul 2026) are the open scanners — [aisecweekly](https://aisecweekly.com/posts/ai-security-scanning-tools-for-llms)

OCI packaging and registries
- ModelPack has been a CNCF Sandbox project since 13 May 2025 — [CNCF: ModelPack](https://www.cncf.io/projects/modelpack/)
- KitOps supports ModelPack natively (`kit pack . --use-model-pack`) — [KitOps: ModelPack](https://kitops.org/docs/integrations/modelpack); ModelKits are OCI artifacts that work with Google Artifact Registry, Harbor, ECR, ACR, Artifactory, Quay and Jozu Hub — [KitOps integrations](https://kitops.org/docs/integrations/integrations); [KitOps overview](https://kitops.org/docs/overview)
- Docker and ModelPack media-type interoperability (12 Aug 2026) — [CNCF blog](https://www.cncf.io/blog/2026/08/12/advancing-ai-model-interoperability-with-docker-and-modelpack)
- Harbor with Dragonfly (11 Mar 2026): RBAC, tag retention, Cosign / Notation signature enforcement, replication and audit in Harbor; peer-to-peer distribution and preheating in Dragonfly; the model is mounted as a volume (mirror-domain copy of the Harbor blog, lower confidence) — [Harbor blog (mirror)](https://harbor.website.cncfstack.com/harbor/blog/cloud-native-ai-model-management)
- Two distribution stacks compared: MatrixHub (Hugging Face-compatible private hub and proxy cache) versus ModelPack + Harbor + Dragonfly (OCI-first, no Hugging Face-compatible endpoint) (community document) — [AI-Infra repo](https://github.com/pacoxu/AI-Infra/blob/main/docs/inference/model-distribution-stack.md)

Delivery into pods
- Kubernetes image volumes (KEP-4639): alpha in v1.31, beta in v1.33, on by default in v1.35, stable in v1.36; needs containerd 2.1 or later (2.2 for subPath) or CRI-O 1.31 or later. In the paper's delivery-path table, KServe modelcar `oci://` and image volume `oci+native://` are node-cached and admission-verifiable, while `s3://`, `gs://` and `hf://` through a storage initializer are neither; KServe PR #5558 is merged (arXiv 2607.16596, 18 Jul 2026) — [arXiv](https://arxiv.org/html/2607.16596)
- KServe modelcars (OCI model storage) — [KServe docs](https://kserve.github.io/website/docs/next/model-serving/storage/providers/oci)
- llm-d: pin revisions to a commit SHA, node-local or RWX PVC caches, `HF_ENDPOINT` to a private hub — [llm-d docs](http://llm-d.ai/docs/operations/startup/model-loading-and-startup); llm-d 1.0 adds ModelExpress peer-to-peer weight transfer — [llm-d blog](https://llm-d.ai/blog/llm-d-v1.0-state-of-the-art-inference-ready-for-day-2)

Metadata registries
- Kubeflow Hub (formerly Model Registry) combines a Model Registry and a Model Catalog (YAML and Hugging Face Hub sources); it stores metadata, not weights; v0.3.18 — [Kubeflow Hub overview](https://www.kubeflow.org/docs/components/hub/overview/); [installation](https://www.kubeflow.org/docs/components/hub/installation/)
- MLflow Model Registry is open source; `mlflow.create_external_model()` exists since MLflow 3; RBAC needs a managed backend — [MLflow docs](https://mlflow.org/docs/latest/ml/model-registry)
- Nebius offers Managed MLflow — [Nebius docs](https://docs.nebius.com/overview/services)

Supply-chain security
- Pickle versus safetensors; signed commits prove origin, not safety; sigstore model-transparency for signing — [coldai.org](https://coldai.org/capabilities/cyber-defense/secure-ai-supply-chain/)
- Intake policy recommended by a secondary source: safetensors only, `trust_remote_code` off, pin the 40-character commit hash, keep a SHA-256 manifest, verify the signature, record the licence. OpenSSF Model Signing v1.0 dates from April 2025 with adoption at NGC and Kaggle; ReversingLabs reported malicious pickles on the Hub in Feb 2025; Trail of Bits audited safetensors in May 2023 — [swfte.com](https://www.swfte.com/es/blog/model-supply-chain-security-safetensors-hashes-licences-2026)
- OpenSSF Model Signing specification: a detached Sigstore bundle (DSSE, in-toto, manifest), PKI-agnostic (bare key, certificates or Sigstore) — [ossf/model-signing-spec](https://github.com/ossf/model-signing-spec); library — [sigstore model-transparency](https://sigstore.github.io/model-transparency/)

### Inferences
- For GPUs outside Google Cloud, the registry's location matters twice: for egress cost (weights pulled from Artifact Registry or Cloud Storage leave Google at internet egress rates, about $24 per uncached 200 GiB pull, section 2) and for cold-start time. A practical layout is a system of record on GKE / Google (Artifact Registry or Harbor) with a replica or pull-through cache at each GPU vendor (Harbor replication, Dragonfly, or a node-local / PVC cache), so that steady-state pulls stay inside the vendor.
- OCI packaging is the lower-lock-in choice: the same artifact works in Artifact Registry, Harbor and vendor registries, is signed and verified with the tooling already used for container images (Cosign / Notation, admission policy), and mounts natively as an image volume on Kubernetes 1.36 or later. The neocloud's Kubernetes and containerd versions must be checked, since image volumes need containerd 2.1 or later.
- A Hugging Face-compatible hub or proxy is still needed for developer ergonomics and for engines started with a repo id; the two patterns coexist (intake from the Hub through a scanning mirror, then repackage as a signed OCI artifact for production).
- Minimum intake gate before a model reaches production GPUs: safetensors only, remote code disabled, revision pinned by commit SHA, scan (ModelScan / picklescan), licence recorded, sign on promotion, verify at admission.
- Kubeflow Hub or MLflow add lineage, stages and approvals but point at weights stored elsewhere; they are optional for the first self-hosted model and useful once fine-tuned variants and LoRA adapters multiply.

### Gaps
- Fluid, JuiceFS and other caching file-system layers were not researched.
- ORAS specifics and Artifact Registry limits for very large layers (tens to hundreds of GiB) were not verified.
- Dragonfly's native `hf://` support was not verified.
- Cloud Storage FUSE / Anywhere Cache relevance for non-Google GPU clusters was not researched.
- MatrixHub maturity and governance were seen only in a community document and in llm-d's docs.
- Hugging Face claims about the discontinued Private Hub come from a secondary source and should be confirmed with Hugging Face.

## 7. Vector / retrieval layer and how gateways expose embeddings and vector-store APIs

### Takeaway
On GKE the default is PostgreSQL with pgvector (or AlloyDB with ScaNN when scale or filtered search demands it), with Qdrant or Milvus as the open dedicated engines and Vertex AI Vector Search 2.0 as the managed, Google-specific option. Among gateways, only LiteLLM was found to expose a unified OpenAI-compatible vector-store API; others use a vector database internally for semantic caching and routing and simply proxy embeddings.

### Cited Findings

Engines
- Benchmark (13 Nov 2026, 1.18M vectors, matched recall of about 0.90): Milvus and Weaviate about 3 ms p95, Qdrant 5.3 ms, pgvector 6.3 ms; pgvector's HNSW build was slowest (617 s); disk use differed by 4x and memory by more than 4x across engines (secondary) — [computingforgeeks](https://computingforgeeks.com/qdrant-weaviate-milvus-pgvector)
- Guidance (6 Oct 2026, secondary): pgvector for teams already on PostgreSQL; Qdrant or Weaviate for a dedicated service; Milvus or Vespa for billions of vectors; Qdrant is Apache 2.0; Weaviate v1.40 (release candidate since Sept 2026) introduces an Enterprise Edition that requires a commercial licence for some new features — [vdf.ai](https://vdf.ai/blog/best-vector-database-for-rag/); further comparison (14 Nov 2026) — [varcore.dev](https://www.varcore.dev/blog/vector-search-pgvector-qdrant-milvus-and-weaviate-compared)
- AlloyDB AI is pgvector-compatible with HNSW and ScaNN indexes; Google claims up to 4x faster queries, 10x faster filtered search and 3x less memory than HNSW (vendor claim) — [Google Cloud docs: AlloyDB vector search](https://docs.cloud.google.com/alloydb/docs/ai/vector-search-landing)
- AlloyDB ScaNN reaches 10 billion vectors with a four-level tree (preview), at 51 ms p95 or less at 95% recall (20 Aug 2026, vendor) — [Google Cloud blog](https://cloud.google.com/blog/products/databases/alloydb-scann-index-four-level-tree-improves-vector-search)
- Vertex AI Vector Search 2.0 went GA on 5 Mar 2026 (Collections, auto-embeddings, hybrid search, Private Service Connect / VPC Service Controls) — [Vertex AI release notes](https://docs.cloud.google.com/vertex-ai/docs/release-notes); it is now documented as "Agent Retrieval (formerly Vector Search 2.0)" with usage-based and resource-based pricing — [Google Cloud docs](https://docs.cloud.google.com/gemini-enterprise-agent-platform/build/vector-search-2/overview)

Gateways
- LiteLLM exposes a unified OpenAI-compatible `POST /v1/vector_stores/{id}/search`, managed vector-store registrations, the `file_search` tool on `/chat/completions` and `/v1/responses`, and `/rag/ingest` and `/rag/query`; providers include openai, bedrock, vertex_ai (RAG Engine), vertex_ai/search_api, Gemini File Search, azure_ai, milvus, mongodb (beta), opensearch, pg_vector and valkey — [LiteLLM docs: vector stores](https://docs.litellm.ai/docs/vector_stores); [managed vector stores](http://docs.litellm.ai/docs/vector_stores/managed_vector_stores)
- Kong AI Gateway's semantic features (semantic cache, RAG injector, semantic routing and guards) use Redis or pgvector; the semantic-cache plugin is Enterprise-only — [Kong: semantic similarity](https://developer.konghq.com/ai-gateway/semantic-similarity); [AI semantic cache plugin](https://developer.konghq.com/plugins/ai-semantic-cache)
- Portkey's self-hosted semantic cache needs an embedding provider and a vector database — [Portkey docs](https://docs.portkey.ai/docs/product/ai-gateway/cache-simple-and-semantic)
- Envoy AI Gateway added embeddings support with metrics in v0.3 (Aug 2025) — [Envoy AI Gateway blog](https://aigateway.envoyproxy.io/blog/v0.3-release-announcement)
- KubeAI serves `/v1/embeddings` and `/v1/rerank` for self-hosted embedding and reranker models — [KubeAI](https://www.kubeai.org/)

### Inferences
- Embedding and reranker models are small and are good first candidates for self-hosting: they can run on cheaper GPUs (L40S at about $1.50 to $2.25 per hour, section 5) and route through the same gateway as `/v1/embeddings`.
- Keep the vector store in or next to GKE (pgvector / AlloyDB / Qdrant), close to the applications and data, rather than in the GPU vendor's cluster: retrieval is CPU and memory work, and the data-governance boundary stays inside the home platform.
- Changing the embedding model (for example from a Gemini embedding to a self-hosted one) requires re-embedding the corpus; a fallback embedding model is therefore not interchangeable the way a chat model can be. Pin one embedding model per index and plan migrations explicitly.
- Lock-in ranking, from most portable to least: pgvector, Qdrant (Apache 2.0) and Milvus; AlloyDB (pgvector-compatible API, proprietary ScaNN index); Vertex AI Vector Search / Agent Retrieval (proprietary API). Weaviate's 2026 licensing change is a new consideration.
- If a single gateway-level vector-store API is wanted, that currently points at LiteLLM or at application-level libraries; with Envoy AI Gateway or Kong the vector store is addressed by the application or an MCP / RAG service behind the gateway.

### Gaps
- No vector-store API was found for Envoy AI Gateway or agentgateway.
- Qdrant was not seen in LiteLLM's unified vector-store provider list.
- No benchmark at production scale (hundreds of millions of vectors, filtered search) across these engines on GKE was found; the cited benchmark is 1.18M vectors.
- Vertex AI RAG Engine and Gemini File Search pricing and limits were not researched.

## 8. Published reference architectures and case studies for "cloud Kubernetes + external GPUs"

### Takeaway
No published case study was found for exactly "platform on GKE, inference GPUs brokered across several neoclouds". The closest material is the Envoy AI Gateway two-tier reference architecture, the "Federated llm-d" KubeCon EU 2026 talk, SkyPilot Endpoints, and several single-vendor hybrid write-ups; all converge on loosely coupled clusters behind one routing tier.

### Cited Findings
- Envoy AI Gateway two-tier reference architecture (15 Jul 2025): a Tier 1 gateway handles authentication, rate limits and routing to external providers or to Tier 2 gateways that sit in the self-hosted model clusters, which can be in different clusters or clouds — [Envoy AI Gateway blog](https://aigateway.envoyproxy.io/blog/envoy-ai-gateway-reference-architecture)
- "Federated llm-d" (KubeCon EU 2026 co-located event; Elotl and IBM Research): loosely coupled federation first, with a global tier splitting traffic and independent per-cluster schedulers, built on Cilium Cluster Mesh, InferencePool and InferencePoolImport; tightly coupled federation is future work — [slides](https://hosted-files.sched.co/colocatedeventseu2026/dc/federated-llmd.pdf)
- SkyPilot Endpoints (23 Jun 2026, early access, commercial): one endpoint across clusters and clouds with placement, autoscaling and failure recovery, built on vLLM, llm-d, KServe, KEDA and the inference extension — [SkyPilot blog](https://skypilot.ai/blog/skypilot-endpoints); [docs](https://platform-docs.skypilot.co/features/endpoints)
- OpenAI at Google Cloud Next 2026 (third-party summary): control planes remain with the primary provider and GPU nodes in a second cloud join as remote workers over Interconnect with BGP, keeping ingress endpoints consistent — [ZenML LLMOps database](https://www.zenml.io/llmops-database/scaling-multi-node-gpu-inference-on-google-cloud-with-kubernetes)
- AWS China blog (24 Apr 2026): an on-prem GPU cluster plus EKS with NIM, KEDA and Karpenter, local-first with cloud overflow; the authors note the added network and operations complexity — [AWS China blog](https://aws.amazon.com/cn/blogs/china/idc-gpu-based-on-amazon-eks-large-model-inference-hybrid-cloud-elastic-deploy-practice)
- Alibaba ACK Edge (13 Jan 2026): a single control plane, on-prem GPUs first and then cloud burst, with KServe and ResourcePolicy — [Alibaba Cloud docs](https://help.aliyun.com/en/ack/ack-edge/use-cases/deploy-llm-inference-service-in-hybrid-cloud-scenarios)
- Community repository (Oct 2026; personal repo, low authority): the same vLLM Helm charts deployed on Nebius Managed Kubernetes and on GKE, with a KEDA and cluster-autoscaler test — [gpu-inference-platform](https://github.com/asterix004/gpu-inference-platform)
- Google's multi-region GKE inference reference architecture (GKE-only) — [GoogleCloudPlatform/accelerated-platforms](https://github.com/GoogleCloudPlatform/accelerated-platforms/blob/main/docs/platforms/gke/base/use-cases/inference-ref-arch/multi-region-gke-inference-foundation.md); networking for AI inference on GKE — [Google Cloud architecture centre](https://docs.cloud.google.com/architecture/networking-for-ai-inference-gke); multi-cluster gateway and TPU experiment (2 Jun 2026) — [Google Cloud blog](https://cloud.google.com/blog/topics/developers-practitioners/experimenting-with-tpus-gke-managed-dranet-and-multi-cluster-inference-gateway)
- llm-d on a heterogeneous single cluster with three GPU vendors (9 Jun 2026) — [llm-d blog](http://llm-d.ai/blog/heterogeneous-inference-3-vendor-sovereign-cluster)
- Multi-cloud GPU orchestration platforms compared (9 Oct 2026; preview-domain copy of a vendor blog, lower confidence) — [Qovery blog (preview domain)](https://538-landing-page-v2-landing-page-v2.qovery.com/blog/multi-cloud-gpu-orchestration-platforms-compared)
- KServe documents LLMInferenceService running behind Envoy AI Gateway in the same or a different cluster — [KServe docs](https://kserve.github.io/website/docs/model-serving/generative-inference/llmisvc/llmisvc-envoy-ai-gateway)

### Inferences
- The independent sources agree on the shape: do not stretch one cluster or one managed load balancer across providers; run self-contained GPU clusters with their own inference routing, and federate at the gateway tier. This matches the limits found in sections 2 and 4.
- The single-control-plane precedents (OpenAI, ACK Edge, the AWS China hybrid) all rely on dedicated private links and one provider's managed extension features; they are evidence that remote-node designs work at high investment, not that they suit a small platform team renting brokered capacity.
- A phased plan consistent with the evidence: phase A, add an OpenAI-compatible open-model endpoint (broker dedicated or per-token) as a fallback route in the GKE gateway; phase B, stand up one neocloud managed Kubernetes cluster with vLLM + llm-d + InferencePool, signed OCI weights and a vendor-side cache, reached as a tier 2 backend; phase C, add a second vendor for capacity resilience with sticky routing at tier 1, then fleet governance (attached clusters or Karmada / OCM), a model registry and MultiKueue for batch.
- Because no reference exists for the exact target architecture, the team should plan a measured pilot (latency GKE to vendor, cold-start times, failover behaviour under load) rather than rely on published numbers.

### Gaps
- No published case study was found of a GKE-hosted platform with brokered multi-vendor neocloud GPUs for inference.
- The OpenAI material is a third-party summary of a conference talk; the original recording or slides were not reviewed.
- No post-mortems or failure reports for cross-provider inference routing were found.
- The preview-domain and personal-repo sources in this section are low authority and should not carry conclusions on their own.
