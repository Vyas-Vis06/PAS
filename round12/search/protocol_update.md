# Update to the review protocol: Production Agent Stack systematic review

Date of this update: 3 December 2026

## 1. Status of the original review and of this update

The original review was not registered. Its protocol (research questions, search strings and eligibility criteria) was written in 2026, the eligibility criteria were finalized after the database searches of 6 October 2026 had run, and no registration entry exists for it. This update protocol was therefore written after the original search and before the revised search described below. It does not turn the original review into a prospective one. It fixes, before any further data are collected, how the review will be extended and checked in response to the peer review of the manuscript. It is dated 3 December 2026 and is not entered in a registry; it is published with the replication package.

Count-only test queries (result limit of one, totals only) were run on 1 December 2026 to size the new search blocks. No records from the revised search were retrieved or read before this protocol was written.

## 2. Revised search

The same two sources are searched again: the Semantic Scholar bulk search API and the arXiv API. The window is 1 January 2022 to 30 November 2026, restricted to computer science. Each query combines a block for large language models, a block for agents and one layer block. There are twelve layer blocks: the nine used in the original search (planning, memory, knowledge, tools, orchestration, evaluation, observability, production engineering, governance), reused with unchanged strings, and three new blocks with dedicated queries for the interaction layer (streaming, sessions, human-agent interface, interruption, human-in-the-loop), the execution layer (runtime, sandbox, checkpointing, retry, durable execution) and the infrastructure layer (serving, inference engine, KV cache, scheduling, GPU). The exact strings are in the file gen_tab_searchstrings_r12.md and in the script search_r12.py.

On arXiv the agent block and the layer block now match the title or the abstract; in the original search they matched the title only. On Semantic Scholar the query no longer contains a citation floor, so that records below the floor can be listed and screened. Raw responses are stored, the number of records retrieved must equal the number the source reports, and every run is logged with its time.

Records are deduplicated against the 6,322 unique records of the original search and within the new set, on arXiv identifier first, then DOI, then normalized title. The age-adjusted citation floor of the original review (at least 100 citations for work from 2022 to 2024, at least 40 for work from 2025 and 2026, counted on the retrieval date) defines the new records above the floor. New records above the floor are screened with the original eligibility criteria and procedure. New records below the floor are handled as described in section 4.

## 3. Independent recall test with a gold set

The original review found only 21% of the hand-collected primary studies through the database search. To measure search recall independently of the studies that shaped the queries, we use a gold set built from the reference lists of recent surveys.

Selection rule. The rule is saved in gold/selection_rule.md and was written before any candidate survey was retrieved. For each of five concerns (evaluation, security and safety, memory, multi-agent systems, agent operations and deployment), the Semantic Scholar bulk search lists surveys of LLM agents from 2025 and 2026, sorted by citation count. A survey is eligible when its title names the concern and a survey-type word, it is not in the survey comparison table of the manuscript and not in the manuscript reference list, it was first published on or after 1 January 2025, it was peer reviewed or has at least 100 citations, it lists between 60 and 500 references, and its identity can be verified on arXiv or by DOI. For each concern the highest-cited eligible survey is chosen by script, not by hand. The ranked candidates and the reason for every rejection are stored in gold/select_candidates.json.

Gold candidates are the works from 2022 to 2026 in the reference lists of the chosen surveys, retrieved through the Semantic Scholar Graph API. Gold membership is judged on title and abstract with inclusion criteria IC1 to IC3 and exclusion criteria EC1 to EC4 only. The production criterion IC4 and the capability-only exclusion EC5 are not applied, because the test measures retrieval and not eligibility for this review. The judging prompt is saved in gold/gold_prompt.txt and every decision in gold/gold_decisions.csv.

Recall is the share of gold members found by a search, reported overall, by survey, by publication year, before the citation floor and after it. It is computed for the original search now and for the revised search after it has run, with the same script (gold/recall.py).

## 4. Screening of all records below the floor

All 5,588 records of the original search that fell below the floor, and all new records below the floor from the revised search, are screened on title and abstract with a fixed prompt, saved verbatim (floor_screen/screen_prompt.txt) and unchanged during the run. The principal findings (counts by layer, study type and production property) are recomputed with and without the below-floor studies that pass screening, as a sensitivity analysis on selection bias.

## 5. Human validation

Two co-authors act as human reviewers. Each codes the same blind random sample of 200 records at title and abstract level, without seeing the automated decision or each other's decision, and agreement between them and with the automated screening is reported with Cohen's kappa. For the full-text, data extraction and quality appraisal stages, the humans verify the automated coding on stated random samples and correct it; the proportion of corrections is reported. Disagreements are settled by discussion. Results are reported only from the completed human sheets.

## 6. Open-ended classification

The included studies are first classified without the names of the PAS layers: a term-weighting and topic-model clustering of titles and abstracts, and an open coding of a sample by the human reviewers who are not shown the layer labels. The resulting groups are mapped to the PAS layers afterwards, and studies and groups that do not fit any layer are reported as misfits.

## 7. Application to independent systems

The PAS is applied to independently developed agent systems described in public documentation, and compared with published reference architectures. Coverage of a published failure taxonomy by the PAS layers is also reported. The systems and the coding rules are fixed before the application.

## 8. Sensitivity analyses

The principal findings are recomputed (a) for peer-reviewed studies only, (b) for studies with a quality score of at least 4 out of 5, and (c) with and without the studies from below the citation floor. Differences from the main results are reported.

## 9. Deviations

Any departure from this protocol will be listed with its reason in the revised manuscript.

## 10. Amendments

8 December 2026. Wording only, no change to the procedure: the status paragraph of section 1 said the protocol was "registered" and that a registry entry was pending. No registry entry was made, so the paragraph now says the protocol was written on 3 December 2026, is not entered in a registry and is published with the replication package. This is the only change made to the protocol since it was written on 3 December 2026.
