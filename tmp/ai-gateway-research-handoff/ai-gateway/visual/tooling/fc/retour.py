"""Revises the tour script against the fact check. Reads tour.before-factcheck.json, writes tour.json."""
import json

t = json.load(open("tour.before-factcheck.json", encoding="utf8"))
ch = {c["id"]: c for c in t["chapters"]}


def say(cid, i, text, **do):
    seg = ch[cid]["segments"][i]
    seg["say"] = " ".join(text.split())
    seg["do"].update(do)


def add(cid, i, do, text):
    ch[cid]["segments"].insert(i, {"do": do, "say": " ".join(text.split())})


say("welcome", 0, """Welcome. This is a guided tour of the AI Gateway Field Guide: the visual version of the research into how your
MLOps team can put an AI gateway in front of the models your product teams already use. The brief was specific. The product
teams call Gemini today. They want their load spread behind a gateway, and a completely different model as a backup. You run on
Google Cloud and GKE. Your GPUs come from a third-party provider, not from Google. And this layer must not tie you to a
proprietary managed service. One thing before we start. Five independent and deliberately sceptical reviewers fact-checked this
research, and their corrections are built into everything you'll see. Where the evidence is thin, I'll say so. I'll walk through
the guide tab by tab, and the page will move along with me. Pause whenever you like, jump between chapters, or close the tour
and explore on your own.""")

say("verdict", 0, """Start with the scorecard on the right. Your request contains four tests. Spread Gemini load. Fail over to a
model that is not Google's. Give each team its own access and token limits. And avoid proprietary lock-in. Each row is one way
to get there. Apigee passes the first three, and fails the fourth harder than anything else on the list. API Gateway's model
routing is still a preview, and it only reaches models on Google's own platform. GKE Inference Gateway routes to self-hosted
model pods, not to Gemini. Vertex's own capacity features spread load, and do nothing else. Only the last row passes all four:
an open-source gateway that you run yourself. On paper, that is. Confirming it on your own cluster is what the proof of concept
is for.""")
say("verdict", 1, """The second point is on the left, and it's the one to remember when someone proposes a cheaper backup. On the
twenty-seventh of February this year, Gemini returned elevated errors for almost two hours, on the global endpoint and in the
American regions, and customers who had bought reserved capacity were hit along with everyone else. Europe was not on the
list, so another Gemini region can be a cheap first backup. But for a fault in the platform itself, you want one backup that
is not Google's.""")
say("verdict", 2, """Three points summarise the design. First, capacity: on Vertex, pay-as-you-go baselines belong to the whole
organisation, so spreading traffic across projects adds isolation, but no extra capacity. That is our reading of the
documentation, so confirm it with Google. Second, three candidates: Agent Router, agentgateway and a hardened LiteLLM, run side
by side for two to three weeks. And third, two tiers: one gateway on GKE that owns identity and quota, and later, one inference
gateway in each external GPU cluster.""")
say("verdict", 3, """Below that is the fact-check note, and then the one question that decides more than any product comparison.
Do your first teams call Vertex, or the Gemini Developer API? And do they send native Gemini requests, or the OpenAI format?
Nobody has that answer yet. Keep it in mind, because it comes back in almost every tab.""")

say("google", 0, """You asked for Google's options first, so here they are. Five products, plus Vertex's own capacity features,
come up when you ask Google for an AI gateway, and they solve different problems. Apigee is the complete one. It has a token
quota policy, it can route to models outside Google, and it offers semantic caching.""")
say("google", 2, """API Gateway model routing is the light option. There is nothing to operate. But it's a preview, it only
reaches models hosted on Google's platform, and it cannot fail over when a model returns errors.""")
say("google", 3, """GKE Inference Gateway is built on an open Kubernetes standard, and it costs nothing extra. It is also the
wrong layer for today's problem. It picks the best pod for a self-hosted model, by cache state and queue depth. Keep it for
the day you serve your own models.""")
say("google", 4,"""The Vertex capacity features are the part of Google you should use to the full: the global endpoint,
Provisioned Throughput, spillover and the priority tier. They are capacity, not governance. They know nothing about your teams.
And one correction from the fact check: reserved capacity is dedicated, but it is not immune to faults in the platform.""")
say("google", 5, """The last two are neighbours. Model Armor screens prompts and responses, and any gateway can call it. Agent
Gateway governs agent traffic and tools, which makes it a topic for a later phase. The posture that follows is at the bottom.
Use Google for commodity infrastructure and for capacity. Keep the decision logic, who may call what, how much, and where it
fails over to, in software you can move.""")

say("capacity", 1, """This is the ladder a request walks. The order is our synthesis, not a sequence that Google publishes.
First, Provisioned Throughput: capacity you buy, tied to one project, location, model and version. It's dedicated, so size it
for steady traffic, not for peaks. When it's full, requests spill over to standard pay-as-you-go. Third, the priority tier,
selected with a request header, for user-facing overflow at one point eight times the price. Fourth, another capacity pool. The
global endpoint has the most headroom, and the US and EU multi-region endpoints are separate pools. Only the fifth rung leaves
Gemini for a different model family.""")
say("capacity", 4, """Now your second driver, the backup. Read this matrix by column. Against ordinary contention, almost every
backup helps. Against a platform incident like the one in February, the priority tier and purchased throughput go down with the
pool, and another Gemini region helps only partly. Claude on Vertex survives that one, but not an outage of Google Cloud's own
APIs, and not a billing or quota problem on your organisation. The last two rows, a direct contract with a second provider and
an open model on your own GPUs, are the only backups that do not depend on Google. They still say partly in the last two
columns, for an honest reason: your gateway itself runs on GKE.""")

say("landscape", 1, """What is left splits into two families with opposite strengths. Kubernetes-native gateways express policy
as custom resources on a proxy. There is no SQL database, only Redis for shared limits. They fit GitOps naturally, and they
reach Vertex by identity, without stored keys. They are thin on budgets, spend tracking and self-service keys, and they have no
admin interface. LLM-native proxies are applications with a database. Keys, teams, budgets and a user interface are built in,
and they can translate a native Gemini request for another provider. The price is state on the request path, and more
supply-chain and upgrade risk.""")
say("landscape", 2, """The table compares the eleven options that needed a real comparison. Agent Router is the renamed Envoy
AI Gateway. It is governed by a foundation, has no open-core split, has had a stable core API since version one, and reaches
Vertex with workload identity. Clients must speak the OpenAI or Anthropic format, because Gemini is a backend, not a request
format. The fact check added two more limits. It published twenty-four security advisories this year, so you run only patched
releases. And it needs a newer Gateway API than GKE manages today. I'll come back to that.""")
say("landscape", 3, """agentgateway is the challenger. It's written in Rust, it has a broader open feature set, and it accepts
native Gemini requests, though only towards Gemini backends. Its Kubernetes resources are still alpha, with breaking changes in
every monthly release. And on Kubernetes, its open build has no budgets.""")
say("landscape", 4, """LiteLLM has the deepest routing. It's the only maintained open option where an unmodified Google SDK
client gets load balancing and fallback to another provider, with budgets shared across replicas. It also had two compromised
releases this year, and three of its vulnerabilities are on the American government's list of exploited flaws. Since October,
its most severe fixes reach paying customers first. And it needs Postgres and Redis. If you run it, you run it contained and
hardened.""")
say("landscape", 5, """Below the table is the whole field: every product that came up in this research, earlier in the project,
or in the fact check, each with one verdict. Three to prove. A few in reserve; Bifrost is one, and it needs the same security
review as LiteLLM. The commercial gateways, Kong, Traefik Hub, Tyk and Gravitee, are ruled out because the capabilities you need
on day one sit behind an enterprise licence. Portkey, Helicone and TensorZero are ruled out on project health. And the hosted
routers, like the gateways of Azure and AWS, fail your lock-in test by construction, because each puts someone else's control
plane in the path of every prompt. The reviewers looked for a product that would displace one of the three candidates. They
did not find one.""")

say("choose", 0, """So which one? Two facts about your first teams select the candidate, and this tab lets you try them. If the
teams use the OpenAI-compatible format, or can switch the calls that need failover to it, the answer is Agent Router alone.
Read it as the lead candidate to prove, not as a decision
already made.""")
add("choose", 3, {"set": {"wire": "a", "ui": "n"}, "spot": "#pre", "block": "start"},
    """The fact check added three preconditions, and they are in this box. First, Gateway API versions. GKE manages version
one point five at best, and puts its own copy back if you install a newer one. The supported Agent Router releases are tested
against one point six. So before week one, read the version on your cluster, and choose: test outside the support matrix, run
the gateway on a separate cluster where you own those definitions, or lead with another candidate. Second, security. Neither
Kubernetes-native candidate is free of advisories, so run only the patched releases named here. Third, quotas. Agent Router's
newest quota resource is still alpha and fails open by default, so use the older, mature rate-limit path. None of this changes
the shortlist. It changes what you check first. And one gap to state plainly: nobody has priced the engineering time to run
any of these.""")
say("choose", 4, """Whatever the answer, don't decide on paper. Run the candidates side by side against these nine acceptance
tests, using your teams' real request shapes. Tick them off as you go; the page remembers. The tests that separate the
candidates are fault injection, whether a failing request really is retried on the backup; quota accuracy across several
replicas; and keyless access to Vertex.""", spot="#tests")

say("architecture", 3, """Two things around the request path make this a gateway and not a suggestion. The direct path is
closed, and not by removing a single role. You close it with an organisation policy that allows the model APIs only in the
gateway's project, plus a network rule for the Developer API, and then you audit who can still call. And every request leaves
a usage record: the team, the model that actually served it, the tokens and the latency.""")

say("failover", 5, """These two lists are the rule behind all of that. Plain chat, single-turn tool calls, and structured output
with a tested schema can move to another model family. Anything that holds state at Google stays: tool loops in flight, cached
content, file inputs, search grounding, live sessions, embeddings, and calls bound to a region. That second list is also an
inventory of your dependence on Gemini-only features.""")
say("failover", 6, """Four practical rules to finish. Trigger only on capacity and availability signals. Track health per
provider and model, and ramp a recovered target back gradually. Return the name of the serving model on every response, because
a misconfigured fallback fails in the direction of apparent success: the wrong model answers, and everything looks fine. And
one from the fact check. Current Gemini models ignore temperature and similar settings, and will soon reject them. So the
gateway strips them towards Gemini, and sets them explicitly towards the backup.""")

say("selfhosted", 4, """Cold starts decide the design. In measurements published by AWS, loading the weights of a large model
takes between eighty seconds and almost eight minutes with default settings, and about a minute once tuned. That is on one
cloud's own hardware. When weights cross clouds, expect worse. So cold capacity is a remedy for a long outage, never a target
for per-request failover.""")
say("selfhosted", 5, """That makes standby a question of cost. One GPU kept warm around the clock is a fixed bill of roughly two
to three thousand dollars a month, depending on the price your broker gets, whether or not a single request arrives. And
whether owning ever pays off depends mostly on that price. The rule is: own the base, rent the peak. The cheapest backup is an
open-model endpoint paid per token. Owning capacity pays once there is a steady base load.""")

ch["roadmap"]["title"] = "Eight to ten weeks, then three phases"
say("roadmap", 0, """You asked for next steps, so here is the plan: eight to ten weeks, then three more phases. Each phase
starts on its trigger, not on its date. The timings are our own estimates; no published account gives a week count.""")
say("roadmap", 1, """The first phase in detail. It is about six weeks of building, stretched to eight to ten on the calendar by
things outside your team: organisation policies, a contract with the second provider, and an evaluation set from each product
team. In the first two weeks, pass gate zero: read which Gateway API version your cluster manages. Then find out what the teams
actually call: Vertex or the Developer API, which wire format, which model versions, which Gemini-only features, and the peak
tokens per minute. Create a dedicated project for the gateway, start the second-provider contract, and set the supply-chain
baseline before you install anything. In weeks two to five, build the route: an internal-only gateway, model aliases, retries
and ordered fallback, keyless identity on both hops, and token limits per team, while the candidates run against the nine
tests. In weeks five to ten, migrate. For a product team, that is a new base URL and a change of identity. Then close the
direct path, reconcile usage against the first full bill, and rehearse a failover, first in staging and then briefly in
production.""")
say("roadmap", 2, """Phase one is done when two named services have sent all their traffic through the gateway for two weeks,
a failover drill has passed in production, nobody outside the gateway's project can call the models directly, and the
gateway's token counts match the bill within an agreed tolerance.""")
say("roadmap", 3, """Phase two, roughly months three to six, starts when the third to fifth team asks to onboard. It turns this
into a proper AI gateway: onboarding becomes a pull request, fallbacks become evaluated lists, and purchased throughput arrives
when the traffic justifies it.""")
say("roadmap", 4, """Phase three, months six to eleven, starts with a steady base load or a data-control requirement. It adds
self-hosted models on your external GPUs, the model repository and the vector layer.""")
say("roadmap", 6, """The two lists at the bottom are worth a minute. On the left, what to defer on purpose: semantic caching,
prompt management, heavy inline guardrails, retrieval services, and anything agentic. On the right, lessons that other teams
paid for. DoorDash started with one shared key, and was forced into per-team workspaces when finance asked who was spending
what. Wealthsimple ran a voluntary gateway, and about a fifth of its traffic still went around it. So attribute usage per team
from the first day, and close the bypass with a hard block.""")

say("questions", 1, """The first is the question from the start: Vertex or the Developer API, which wire format, and which
Gemini-only features. The third now opens with a simple one: in which country do your teams operate? That decides which backups
are allowed at all. The seventh decides almost all of phase three: in what form your GPU provider delivers capacity. Type your
answers into the boxes. They are saved in your browser, and the button at the top copies all of them, so you can paste them
back into the project and have the plan adjusted.""")
say("questions", 2, """This box lists what neither the research nor the fact check could establish. Read it before you present,
and say those points aloud as open. It makes everything else more credible.""")
say("questions", 3, """That's the tour. Own the gateway, rent the capacity. Keep one backup outside Google. Prove the candidates
against your real traffic, starting with gate zero. And answer the first question first. The written report and the fact-check
report have every source behind what you've just seen. Thanks for listening.""")

# the old choose[3] (nine tests) was overwritten above at index 4 after the insert; restore the reversible segment text
json.dump(t, open("tour.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
tot = 0
for c in t["chapters"]:
    n = sum(len(s["say"]) for s in c["segments"])
    tot += n
    print("%-12s %2d segments %5d chars" % (c["id"], len(c["segments"]), n))
print("total", tot, "chars,", sum(len(c["segments"]) for c in t["chapters"]), "segments")
