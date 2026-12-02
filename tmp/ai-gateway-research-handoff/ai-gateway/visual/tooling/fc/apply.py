"""Applies the fact-check corrections to the visual: splices data blocks from blocks.js, then exact text replacements."""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf8").read()
blocks = {}
cur = None
for line in open("fc/blocks.js", encoding="utf8").read().split("\n"):
    if line.startswith("//@@ "):
        cur = line[5:].strip()
        blocks[cur] = []
    elif cur:
        blocks[cur].append(line)
blocks = {k: "\n".join(v).rstrip() + "\n" for k, v in blocks.items()}


def splice(start, end, new):
    global s
    assert s.count(start) == 1, start
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + s[j:]


splice("const SCORE=[", "function vOverview(){", blocks["SCORE"])
splice("const GOOGLE={", "function meter(n){", blocks["GOOGLE"])
splice("const SURV=[", "function vCapacity(){", blocks["SURV"])
splice("const LAND={", "/* FIELD-START */", blocks["LAND"])
splice("const PICK={", "const TESTS9=[", blocks["PICK"])
splice("const RP={", "function vRoadmap(){", blocks["RP"])
splice("const QS=[", "function vQuestions(){", blocks["QS"])

R = []


def rep(old, new):
    R.append((old, new))


# ---------- overview ----------
rep("""<div class="quote">The backup model has to sit on a different provider's control plane. On 27 February 2026 every Gemini model failed together for 1h58m, Provisioned Throughput customers included.</div>""",
    """<div class="quote">Keep one backup outside Google. On 27 February 2026 Gemini returned elevated errors for 1h58m on the global endpoint and in US, Montréal and São Paulo regions, and Provisioned Throughput customers were hit too.</div>""")
rep("""<p class="small muted">Apigee passes three tests and is the deepest lock-in on the list. Only software you run yourself passes all four.</p>""",
    """<p class="small muted">Apigee passes three tests and is the deepest lock-in on the list. Software you run yourself passes all four on paper, and no single product does it without caveats. Confirming it on your cluster is what the proof of concept is for.</p>""")
rep("""<div class="card fact"><b class="num">1 pool</b><span>Vertex pay-as-you-go quota is organisation-wide. Spreading traffic across projects adds no capacity.</span></div>""",
    """<div class="card fact"><b class="num">0 extra</b><span>capacity from extra projects. Vertex pay-as-you-go baselines are set per organisation and model, so projects add isolation only. A reading of the documentation: confirm it with Google.</span></div>""")
rep("""['google','What Google offers','Six products, what each solves, and how much each ties you in.']""",
    """['google','What Google offers','Five products plus the Vertex capacity features, and how much each ties you in.']""")
rep("""['landscape','The gateway field','Eleven options compared, plus what changed in 2026.']""",
    """['landscape','The gateway field','Eleven options compared, a map of every product, and what changed in 2026.']""")
rep("""['choose','Which gateway fits you','Answer two questions and get the candidate and what to prove.']""",
    """['choose','Which gateway fits you','Answer two questions, get the candidate, and read the three preconditions.']""")
rep("""['roadmap','Six weeks, then three phases','What ships when, with triggers and exit criteria.']""",
    """['roadmap','Eight to ten weeks, then three phases','What ships when, with triggers and exit criteria.']""")
rep("""<div class="callout warn"><b>The question that picks the winner:</b>""",
    """<div class="callout" id="checked"><b>Fact-checked on 2 December 2026.</b> Five independent, deliberately sceptical reviewers checked the report behind this guide against primary sources: about 160 claims confirmed, 13 wrong or outdated, about 50 imprecise or unsupported, and 46 gaps flagged. Every correction is applied here. The shortlist survived; the timeline, several numbers and three preconditions for the lead candidate changed.</div>
<div class="callout warn"><b>The question that picks the winner:</b>""")

# ---------- google ----------
rep("""${head('What Google offers','Six products come up when you ask Google for an AI gateway. Each solves a real problem. None solves all of yours.')}""",
    """${head('What Google offers','Five products and the Vertex capacity features come up when you ask Google for an AI gateway. Each solves a real problem. None solves all of yours.')}""")

# ---------- capacity ----------
rep("""<h4>The ladder a request walks</h4>""",
    """<h4>The ladder a request walks</h4>
    <p class="small muted">The order is this guide's synthesis of Google's documentation, not a sequence Google publishes.</p>""")
rep("""The only option isolated from the shared pool. Bound to one project, region, model and version. Size it to steady traffic, not peak.""",
    """Dedicated capacity, though not immune to platform faults. Bound to one project, location, model and version, so a model retirement means a new order. Size it to steady traffic, not peak.""")
rep("""About 1.8x the Standard price according to a secondary source.""",
    """1.8x the Standard price on Google's price page. No ramp limit since 10 September 2026.""")
rep("""<td><span class="pill good">Stays in geography</span></td><td>About 10% more</td>""",
    """<td><span class="pill good">Stays in geography</span></td><td>Plus 10%</td>""")
rep("""<td><span class="pill good">Stays in region</span></td><td>About 10% more</td>""",
    """<td><span class="pill">Regional</span></td><td>Plus 10%</td>""")
rep("""<h4>Baseline tokens per minute, per organisation</h4>""",
    """<h4>Baseline tokens per minute, per organisation and model</h4>""")
rep("""The tier belongs to the whole organisation. A 429 signals contention on the shared pool, not a project quota, so extra projects add isolation and cost attribution but no capacity. That is a reading of the documentation; confirm it with your Google account team.""",
    """The tier belongs to the whole organisation, per model, on the global endpoint. The figures are baselines, not hard caps, and exclude preview models. A 429 signals contention on the shared pool, not a project quota, so extra projects add isolation and cost attribution but no capacity. That is a reading of the documentation; confirm it with your Google account team. A new project also starts under its own ramp-up limits, so move traffic into the gateway project gradually.""")
rep("""<th>Gemini-wide incident<small>27 Feb 2026, 1h58m</small></th>""",
    """<th>Gemini platform incident<small>27 Feb 2026, 1h58m, no EU location listed</small></th>""")
rep("""<th>Google Cloud API incident<small>12 Jun 2025, about 3 hours</small></th>""",
    """<th>Google Cloud API incident<small>12 Jun 2025, about 7.5 hours for Model Garden models</small></th>""")
rep("""${mk(c,c==='y'?'Answers':'Down too')}""", """${mk(c,{y:'Answers',n:'Down too',p:'Partly'}[c])}""")
rep("""<p class="small muted">In February 2026 a change to a safety-filtering service shared by all Gemini models caused errors on the global endpoint and US regions. Pay-as-you-go customers saw 429s and Provisioned Throughput customers saw 503s. Claude on Vertex is a fair interim rung, never the only backup.</p>""",
    """<p class="small muted">On 27 February 2026 Google reported elevated error rates on the global endpoint and in Montréal, São Paulo and US regions: mainly 429s on pay-as-you-go and 503s on Provisioned Throughput. No EU location was listed, so an EU pool may be the cheapest first backup where residency allows. Claude on Vertex is a fair interim rung with fixed quotas, never the only backup.</p>
  <p class="small muted"><b>Why "Partly" in the last two rows:</b> your gateway and its callers run on GKE, so a Google Cloud incident or an account problem can stop them before any backup is reached. And a new account at a second provider starts with low spend and rate limits, so raise them before the day you need them.</p>""")
rep("""The flagship pairing is price-neutral. OpenAI prices came only from third-party trackers and are left out.""",
    """The flagship pairing is price-neutral. Non-global endpoints add 10%. OpenAI prices came only from third-party trackers and are left out.""")
rep("""<li>Since 1 December 2026 Google serves requests for retired model IDs from their replacements, so a pinned model string no longer guarantees stable behaviour.</li>""",
    """<li>Since October 2026 Google reroutes requests for deprecated model IDs to newer models; from 1 December <code>gemini-2.5-pro</code> is answered by <code>gemini-3.8-flash</code>. A pinned model string no longer guarantees stable behaviour.</li>
      <li>On Vertex retired IDs fail instead: the 2.5 family retired on 20 October 2026 and <code>gemini-3.7-flash</code> retires on 28 January 2027.</li>""")

# ---------- landscape ----------
rep("""<p class="small muted">Policy as CRDs on a proxy. No database.</p>""",
    """<p class="small muted">Policy as CRDs on a proxy. No SQL database; Redis for shared limits.</p>""")
rep("""<ul class="clean bad">${li(['Thin on budgets, spend tracking and self-service keys','No admin UI'])}</ul></div>""",
    """<ul class="clean bad">${li(['Thin on budgets, spend tracking and self-service keys','No admin UI','Tied to Gateway API and proxy versions that GKE may not ship yet'])}</ul></div>""")
rep("""<tr><td><b>Bifrost</b></td><td>${mk('y')}</td><td>${mk('y')}</td></tr>""",
    """<tr><td><b>Bifrost</b></td><td>${mk('y')}</td><td>${mk('p','By model prefix')}</td></tr>""")
rep("""<tr><td><b>LiteLLM</b></td><td>${mk('y')}</td><td>${mk('y')}</td></tr>""",
    """<tr><td><b>LiteLLM</b></td><td>${mk('y')}</td><td>${mk('y','Yes, by alias')}</td></tr>""")
rep("""<p class="small muted">Every official Google GenAI SDK accepts a base-URL override, so migration can be a configuration change, but only into a gateway that speaks the format the client sends.</p>""",
    """<p class="small muted">Every official Google GenAI SDK accepts a base-URL override, so migration can be a configuration change, but only into a gateway that speaks the format the client sends. LiteLLM documents the cross-provider case as an alias remap and Bifrost as a model-name prefix. Whether either moves an unmodified native request automatically when Gemini fails is an acceptance test.</p>""")

# ---------- choose ----------
rep("""<span class="small muted">Run this in production</span>""", """<span class="small muted">Lead candidate to prove</span>""")
rep("""Whatever the answer, run all three candidates side by side for two to three weeks. This is a judgement, not a measurement: no independent comparison of them on one workload exists.""",
    """Whatever the answer, run the shortlisted candidates side by side for two to three weeks. This is a judgement, not a measurement: no independent comparison of Agent Router and agentgateway on one workload exists.""")
rep("""['Quota accuracy','Per-team token limits and budgets under concurrent streaming across at least three replicas, including client disconnects.']""",
    """['Quota accuracy','Per-team token limits and budgets under concurrent streaming across at least three replicas, including client disconnects. Apply it to every candidate.']""")
rep("""['Load','Projected peak with 500 concurrent streams, with latency measured at the load balancer.']""",
    """['Load','Projected peak with 500 concurrent streams through the real load balancer, including a stream that runs longer than 30 seconds.']""")
rep("""<section class="card stack">
  <div class="row" style="justify-content:space-between"><h3>Nine acceptance tests for every candidate</h3>""",
    """<section class="card stack" id="pre">
  <div class="row" style="justify-content:space-between"><h3>Three preconditions the fact check added</h3><span class="pill warn">Check before week 1</span></div>
  <div class="grid g3">
    <div class="stack"><h4>1. Gateway API on GKE</h4><p class="small">GKE manages Gateway API v1.5.0 at best (from 1.35.2; v1.4.0 on 1.34), on the Standard channel only, and puts its own copy back if you apply a newer one. The supported Agent Router releases, v1.2 and v1.3, are tested against v1.6.1.</p>
      <ul class="clean">${li(['Test v1.3 on the v1.5 CRDs and accept "not officially supported"','Or run the gateway on a separate Standard cluster where you own the CRDs','Or lead with a candidate that does not need newer CRDs'])}</ul></div>
    <div class="stack"><h4>2. Security record</h4><p class="small">Neither Kubernetes-native candidate is advisory-free. Agent Router published 24 advisories in 2026 (5 High), agentgateway 12 (1 High). Neither had a supply-chain compromise.</p>
      <ul class="clean">${li(['Agent Router: v1.2.1, v1.3.0 or later','agentgateway: v1.8.1 or later','Read each advisory before pinning a version'])}</ul></div>
    <div class="stack"><h4>3. Quotas that hold</h4><p class="small">Agent Router's newest quota resource, <code>QuotaPolicy</code>, is <code>v1alpha1</code>, needs an extra rate limit service and fails open by default.</p>
      <ul class="clean">${li(['Use per-team token limits through <code>BackendTrafficPolicy</code> with Redis, the mature path','Decide fail-open or fail-closed on purpose','Limit windows are not calendar months'])}</ul></div>
  </div>
  <p class="small muted">Not costed anywhere in this guide: the engineering time to run an open-source gateway. Only Apigee has a price here. Budget an on-call owner, an upgrade about every four months and the operation of Redis before you compare.</p>
</section>
<section class="card stack" id="tests">
  <div class="row" style="justify-content:space-between"><h3>Nine acceptance tests for every candidate</h3>""")

# ---------- architecture ----------
rep("""It validates the workload token and maps it to a team.'}""",
    """It validates the workload token and maps it to a team. Bind the cluster as well as the namespace and service account, or a second cluster can impersonate a team. Behind GKE\\'s internal Application Load Balancer, raise the 30-second backend timeout or long streams are cut.'}""")
rep("""Fail closed for spend caps and fail open for rate limits. Production ranks above experimentation.'}""",
    """Fail closed for spend caps and fail open for rate limits, and set that on purpose: Agent Router\\'s quota check fails open by default. Redis is now on the request path, so name its owner and test what a slow Redis does. Production ranks above experimentation.'}""")
rep("""The serving model is returned in every response.'}""", """The serving model must be returned in every response.'}""")
rep("""so the gateway project has to own it for teams to share it fairly.'}""",
    """so the gateway project has to own it for teams to share it fairly. An order names a model version, so every model retirement is a new order.'}""")
rep("""so it is never the only backup.'}""",
    """so it is never the only backup. It has fixed quotas, and it has an EU endpoint, which Anthropic\\'s own API does not.'}""")
rep("""A direct contract with a non-Google provider. Its API key is the one static secret in the system, held in Secret Manager.'}""",
    """A direct contract with a non-Google provider, with its own data-processing terms and with rate limits raised before you need them. Its API key is the one static secret in the system, held in Secret Manager; an OpenAI backup can be keyless on Agent Router v1.3.'}""")
rep("""Grant <code>roles/aiplatform.user</code> only to the gateway\\'s identity and remove it from product-team service accounts. Keep one audited break-glass account.'}""",
    """Close it at the organisation level first: a <code>restrictServiceUsage</code> policy that allows the Vertex and Gemini APIs only in the gateway project, plus an egress deny for the Developer API host. Then audit every principal that can still call the models, including Owner and Editor. Removing one role from team service accounts is not enough. Keep one audited break-glass account.'}""")
rep("""reconcile monthly against the BigQuery billing export.'}""",
    """reconcile monthly against the BigQuery billing export, which needs a closed billing month.'}""")

# ---------- failover ----------
rep("""The client receives an error (a 504 on Agent Router) and retries.""", """The client receives an error (a 504 on Agent Router).""")
rep("""This list is an exact inventory of your remaining dependence on Google.""", """This list is an inventory of your dependence on Gemini-only features.""")
rep("""'A starting point to tune: 60-second window, trip above 25% errors with at least 20 samples, open for 30 seconds'""",
    """'One vendor\\'s illustrative settings, to tune: 60-second window, trip above 25% errors with at least 20 samples, open for 30 seconds'""")
rep("""'Override sampling parameters per target: Google recommends temperature 1.0 for Gemini 3 and later'""",
    """'Rewrite sampling parameters per target: from Gemini 3.6 on, temperature, top_p and top_k are deprecated and ignored, and Google has announced they will return a 400. Strip them toward Gemini and set them explicitly toward the backup'""")
rep("""'Split fallback rules by failure reason'""",
    """'Split fallback rules by failure reason. After its incident Exowatt keeps capacity fallbacks inside one vendor, so a cross-family hop is exactly what the evaluation gate has to justify'""")
rep("""'Rehearse: inject 429 and 503 in staging, then briefly in production for one alias'""",
    """'Rehearse: inject 429 and 503 in staging, then briefly in production for one alias, and repeat every quarter'""")

# ---------- self-hosted ----------
rep("""<span>Tuned 64 GiB model, warm node</span>""", """<span>Tuned 64 GiB model, later pod to first launch</span>""")
rep("""<span>60 to 200 GiB, uncached</span>""", """<span>60 to 200 GiB, default loader settings</span>""")
rep("""Scale: 0 to 600 seconds. Cold capacity is a remedy for prolonged outages and never a per-request failover target.""",
    """Scale: 0 to 600 seconds. Load times measured by AWS on its own hardware with storage in the same region; expect worse when weights cross clouds, and measure it per vendor. Cold capacity is a remedy for prolonged outages and never a per-request failover target.""")
rep("""<div class="fact"><b class="num">$3,205</b><span>per month for one always-on H100 at the November 2026 median of $4.39 an hour, before staff</span></div>""",
    """<div class="fact"><b class="num">$2,200 to $3,200</b><span>per month for one always-on H100, at $3.04 to $4.39 an hour on two November 2026 price indices, before staff. Use your broker's quote.</span></div>""")
rep("""<div class="fact"><b class="num">11 to 41%</b><span>sustained utilisation needed to break even for a 27B-class model on one H100 (vendor benchmark)</span></div>""",
    """<div class="fact"><b class="num">11% or never</b><span>break-even utilisation depends on the GPU price. A vendor benchmark gets 11% for a 27B model on a $1.40 spot H100; at $4.39 that is about 35%, and a sparse 30B model never breaks even.</span></div>""")
rep("""Monthly cost in one published analysis. The rule: own the base, rent the peak.""",
    """Monthly cost in one modelled analysis at $2.50 an hour with synthetic traffic, a different price base from the standby figure above. The rule: own the base, rent the peak.""")
rep("""<p class="small muted">Only at steady high volume, and only to sellers that support it.</p>""",
    """<p class="small muted">Only at steady high volume, and only to sellers that support it. Google's Partner Cross-Cloud Interconnect is reaching GPU clouds (CoreWeave and a Lumen variant, both in preview).</p>""")
rep("""about $24 for an uncached 200 GiB pull out of Google.""",
    """about $24 for an uncached 200 GiB pull out of Google, on one secondary source's prices.""")
rep("""'The remote router queues requests instead of returning 429 or 503, so error-driven fallback will not fire. Set explicit timeouts.'""",
    """'The remote router queues requests under saturation, so error-driven fallback may never fire. Set explicit timeouts.'""")
rep("""'Open-weight models that fit one or two GPUs top out near 256K tokens of context, so they cannot back up 1M-context, audio or video use.'""",
    """'Open-weight models that fit one GPU list 256K to 262K tokens of native context. Open models with 1M context need a multi-GPU server, and none covers the audio and video inputs Gemini takes.'""")
rep("""are the delivery path that is both node-cached and verifiable at admission.""",
    """are the delivery path that one 2026 paper finds both node-cached and verifiable at admission, given custom verifier configuration. An image pull writes the weights to disk twice, so size node disks at more than twice the artifact.""")
rep("""<span class="pill warn">When scale demands it</span>""", """<span class="pill warn">At scale, on Google's own claims</span>""")
rep("""<tr><td><b>Vertex AI Vector Search 2.0</b></td>""", """<tr><td><b>Agent Retrieval (formerly Vector Search 2.0)</b></td>""")
rep("""'Machines may be exposed directly to the internet'""", """'Machines may be exposed directly to the internet (reported, not verified)'""")
rep("""['Add one backend to the gateway','Agree data-handling terms']""",
    """['Add one backend to the gateway','Agree data-handling terms','DoorDash serves its own open-weights models this way, on a managed GPU cloud behind its gateway']""")

# ---------- roadmap ----------
rep("""${head('Six weeks, then three more phases','Each phase starts on its trigger, not on its date. The timings are planning estimates.')}""",
    """${head('Eight to ten weeks, then three more phases','Each phase starts on its trigger, not on its date. The timings are our estimates: no published account gives a week count.')}""")
rep("""style="grid-column:1/3;margin-right:50%;overflow:visible" data-set="rphase" data-v="p1\"""",
    """style="grid-column:1/4;margin-right:22%;overflow:visible" data-set="rphase" data-v="p1\"""")
rep("""style="grid-column:2/6" data-set="rphase" data-v="p2\"""", """style="grid-column:3/7" data-set="rphase" data-v="p2\"""")
rep("""style="grid-column:6/11" data-set="rphase" data-v="p3\"""", """style="grid-column:6/12" data-set="rphase" data-v="p3\"""")
rep("""<h4>The first six weeks in detail</h4>""",
    """<h4>The first eight to ten weeks in detail</h4>
  <p class="small muted">About six weeks of build work, stretched to eight to ten on the calendar by four things outside the platform team: a GKE version the gateway supports, organisation-admin time for a project and policies, a signed contract with the second provider, and an evaluation set from each product team. A December start also crosses a year-end change freeze and the 1 January price change for Gemini 3.8 Flash.</p>""")
rep("""'<b>Wealthsimple</b> estimated about 20% of traffic still bypassed its gateway; making the right way the easiest way worked better than nudges'""",
    """'<b>Wealthsimple</b> ran a voluntary gateway with no hard block and still saw about 20% of traffic go direct; nudges did not work'""")
rep("""'<b>Zalando</b>, at 250 teams, found generic User-Agent strings made attribution hard'""",
    """'<b>Zalando</b>, running a proxy for about 2,000 engineers, found generic User-Agent strings made attribution hard and that blocking direct access is the only effective measure'""")
rep("""'<b>Uber</b> mirrored the OpenAI API because a proprietary interface would quickly become outdated'""",
    """'<b>Exowatt</b> ran one fallback map, and for a week ordinary bad requests came back as successful answers from another vendor'""")

# ---------- questions ----------
rep("""<b>What the research could not establish:</b> token throughput per unit of Provisioned Throughput, the Gateway API version on your GKE channel, and any measured quality difference between Gemini and a specific fallback model on your workloads. Those can only come from your own tests.""",
    """<b>What neither the research nor the fact check could establish:</b> a total cost of ownership for any open-source option (only Apigee is priced); whether a newer GKE release officially manages Gateway API v1.6; whether either Kubernetes-native gateway sends a retried request to the backup; how Vertex, as opposed to the Developer API, treats the deprecated sampling parameters; and any measured quality difference between Gemini and a specific fallback model on your workloads. Say these aloud as open when you present. The last one can only come from your own tests.""")

# ---------- footer ----------
rep("""Figures are list prices and documentation values as of that date. About half of the Google documentation figures were read through a page-extraction tool, so spot-check prices and quotas before budgeting. Phase timings are planning estimates, not sourced figures.""",
    """Fact-checked on that date by five independent reviewers; corrections are applied throughout. Figures are list prices and documentation values where a primary source exists, and are marked as vendor, competitor or secondary claims where it does not. Spot-check prices and quotas before budgeting. Phase timings are our estimates, not sourced figures.""")

bad = 0
for old, new in R:
    n = s.count(old)
    if n != 1:
        bad += 1
        print("MISS(%d): %s" % (n, old[:90]))
    else:
        s = s.replace(old, new)
print("%d replacements, %d missed" % (len(R), bad))
if bad:
    sys.exit(1)
open(dst, "w", encoding="utf8").write(s)
