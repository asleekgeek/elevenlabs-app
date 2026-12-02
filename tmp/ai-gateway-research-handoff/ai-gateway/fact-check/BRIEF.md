# Brief for the sceptical fact-check (shared by all checkers)

Today is 2 December 2026. You are one of five independent, deliberately pessimistic reviewers of a research report that an MLOps lead is about to present to their team. Your job is to find what is wrong, outdated, overstated, unsupported or missing. Assume the report contains errors until you have checked. A clean bill of health is only acceptable when you have actually looked at primary sources.

## The situation the report serves
An MLOps team on Google Cloud (GKE, partly set up already) must let a couple of product teams call the models they use today (believed to be Gemini) through an AI gateway. Drivers: spread load behind the gateway, and fail over to a completely different model as a backup. They do not use Google GPUs: a third-party provider sources and provisions GPUs across several vendors. Day-one needs: security, role/team-based access, control over usage. Later: model repositories, vector stores, a full AI platform for many teams. Hard preference: this layer must not be tied to a proprietary managed service (no long-term lock-in); open-source / third-party options preferred, Google's options still to be evaluated fairly.

## Files (read-only for you, except your own output file)
- Report: `/mnt/project-files/ai-gateway/AI gateway options on GKE.md` (about 11,700 words, inline source links)
- Raw research notes behind it: `/mnt/project-files/ai-gateway/research-notes/` (six .md files, 55 to 106 KB each; grep them, do not read them end to end unless your scope needs it)
- Visual companion built from the report: `/mnt/project-files/ai-gateway/visual/index.html` (single-file page; the facts are in JS data objects)
`/mnt/project-files/` is a network mount: always keep the trailing slash on directory paths, never run a search over the whole of `/mnt/project-files/`, and re-read your output file about ten seconds after writing it to confirm it landed.

## Method
1. Read your scope in the report. List the load-bearing claims: anything that drives the recommendation, and any number, date, price, licence, version, product name, quota, header name, API name or "X cannot do Y" statement that a reader would repeat to their team.
2. Check each against PRIMARY sources fetched now: vendor documentation, official pricing pages, project repositories and release pages, official incident reports, foundation announcements. Open the cited link first, then look for an independent primary source. Secondary blogs only count as corroboration, and vendor blogs about competitors count as biased.
3. Much of this happened in 2026 and may be newer than what you remember. Do not "correct" a claim because it conflicts with your memory, and do not confirm one because it sounds familiar. A verdict needs a fetched source. If a page cannot be fetched, try another route (search, a mirror, the project's GitHub, release notes) before giving up, and then say UNVERIFIABLE rather than guessing.
4. Actively look for what the report does NOT say: a newer release, a licence change, an acquisition, a deprecation, a security advisory, a pricing change, a GA/Preview status change, a capability the report says is missing but has since shipped (or the reverse).
5. Privacy: never put the reader's name, employer or project names in any search query or request. Search for the technical fact only.
6. Use web search and page-fetch tools (load them with ToolSearch if they are deferred, e.g. search for "firecrawl search", "web_search", "web_fetch"). Do not spawn further agents. Do not edit the report, the notes or the visual.

## Verdicts
CONFIRMED · WRONG · OUTDATED (was true, no longer) · IMPRECISE (direction right, detail off) · UNSUPPORTED (the cited source does not say this) · UNVERIFIABLE (could not reach a primary source) · MISSING (something relevant the report omits).

## Output
Write one Markdown file at the path given in your scope. Structure:
1. `## Summary`: counts per verdict, and the three findings that matter most.
2. `## Findings that change the recommendation or a headline number`: table with columns: # | Claim as written (short quote) | Where (report section heading) | Verdict | What the primary source says (short quote + URL, with the date you saw on the page) | Proposed replacement text.
3. `## Other corrections`: same columns.
4. `## Missing`: things the team would be embarrassed not to have known, each with a source URL and one line on why it matters for this team.
5. `## Confirmed`: a compact list of the load-bearing claims you checked and confirmed, each with the URL that confirms it. This matters: the author needs to know what was actually verified.
6. `## Could not verify`: claim + what you tried.
Be concrete and terse. No praise, no restating the report. Then return, as your final message, a summary of at most 350 words: the counts and the findings that matter most, with their proposed corrections.
