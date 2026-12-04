# Gold-set survey selection rule (written 2026-12-01, before any candidate list was retrieved)

Purpose: an independent recall test of the database search. The gold set is the set of eligible primary studies cited by
recent surveys that were not used to build our search.

Concerns (five, fixed in advance): (1) evaluation and benchmarking of LLM agents, (2) security, safety and privacy of
LLM agents, (3) memory of LLM agents, (4) LLM-based multi-agent systems, (5) agent operations and deployment
(AgentOps, observability, reliability, serving, infrastructure).

Candidate pool per concern: Semantic Scholar bulk search (fieldsOfStudy = Computer Science, year 2025-2026, sorted by
citationCount descending, all pages), query = (survey | review | "systematization of knowledge" | taxonomy | roadmap)
+ (agent | agents | agentic) + a fixed concern phrase list (select_surveys.py). A hit is a candidate only if its TITLE
contains one of: survey, review, systematization, SoK, taxonomy, roadmap, landscape, overview.

Exclusions: any candidate that appears in table tab:surveys of the manuscript; any candidate that appears in the
manuscript reference list (matched on arXiv id, DOI or normalized title; this is a stricter reading of "used to design
our queries"); candidates whose concern phrase is only incidental is NOT judged by hand, the title must contain a
concern word (evaluation|benchmark|assess for 1; security|safety|privacy|attack|threat|trust for 2; memory for 3;
multi-agent|multiagent|collaboration|coordination for 4; operation|AgentOps|observability|deployment|production|
reliab|serving|infrastructure|runtime|protocol for 5).

Quality filter (applied in this order): (a) arXiv first version or publication date on or after 2025-01-01;
(b) peer-reviewed venue (Semantic Scholar publicationTypes contains JournalArticle or Conference AND venue is not
arXiv/CoRR) OR citationCount >= 100 on the retrieval date; (c) Semantic Scholar lists between 60 and 500 references
(below 60 gives too few gold candidates, above 500 is too large to judge by hand); (d) identity verified on arXiv or by
DOI.

Pick: for each concern the highest-cited candidate that passes all filters. A survey already picked for another concern
is skipped for the next one. If a concern has no passing candidate it is dropped (4 surveys are acceptable). The
choice is made by the script, not by hand; the ranked candidate list with the reason for every rejection is saved in
select_candidates.json.
