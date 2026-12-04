# The Production Agent Stack: replication package

Data and code for "The Production Agent Stack: a systematic review and layered reference architecture for production
agentic AI systems" (Viswanath, Nantish and Vairavasundaram, submitted to Artificial Intelligence Review).
Repository: https://github.com/Vyas-Vis06/PAS
Every count, table and figure of the article and of Online Resource 1 can be recomputed from these files.

## Folders

| Folder | Contents |
|---|---|
| original_review | Search of 6 October 2026 (queries, log with UTC times and hits), de-duplication, title and title-abstract decisions with a reason code per record, full-text retrieval log and decisions with one-line justifications, the extraction and quality-appraisal table, the audits of the citation floor and of the IC4 rule, the three blind automated re-screenings, and the scripts that produce the counts, tables and PRISMA diagram |
| revised_search | Update protocol (protocol_update.md, dated 3 December 2026), the revised strings and their run log (search_log_r12.json, search_runs_r12.json), records_r12_ids.tsv (identifiers, year, citations and floor status of all 25,391 new works), the screening prompt and decisions for the 597 new above-floor records, the blind re-screen of 150, and the recall reference set (gold/: survey selection rule, candidates, prompt, every judgement, recall script and results) |
| floor_screen | Screening prompt, batches and decisions for all 5,588 records below the citation floor, and the blind re-screen of 240 |
| floor_bias | Layer and property counts of the core and of the eligible below-floor records |
| open_classification | Layer-blind topic models (with and without the query vocabulary) and the blind open coding, with prompts and outputs |
| second_coders | Prompts, blinded inputs and outputs of every automated second coder (extraction and appraisal, framework units, failure modes, recall reference set, open-coding replication, URL-based third coder) |
| external_validation | Coding protocol, the 154 framework units, interface coding, reference-model matrix, failure-mode coverage, the per-layer cases with sources and access dates |
| quality_sensitivity | The sixteen principal findings re-computed on the four quality subsets |
| statistics | stats_r12.py (floor-bias tests, citation bands, recall intervals, topic-model stability, utility sweep), agree_r12.py (kappa, AC1, PABAK for every second coder), agreement_table.py |
| testbed | Fault-injection simulator, experiment protocols, telemetry ablation, circuit-breaker and window runs, reported results and archived superseded runs, OpenTelemetry exporter and schema, memory checker |

## Reproducing the main results

    python original_review/synthesize.py          # extraction table, counts and generated tables
    python original_review/fig_prisma.py          # PRISMA 2020 flow diagram
    python statistics/stats_r12.py                # floor bias, citation bands, recall intervals, topic-model stability
    python statistics/agree_r12.py                # agreement of every automated second coder
    python revised_search/gold/recall.py          # recall of both searches on the reference set
    python revised_search/screen_summary.py       # screen of the new above-floor records
    python testbed/experiments.py                 # main fault-injection study (about five minutes)
    python testbed/experiments_ext.py             # extended scenarios S4-S10
    python testbed/experiments_r12_telemetry.py   # telemetry ablation
    python testbed/experiments_r12_breaker.py     # circuit-breaker isolation and loop window

The scripts were written for the authors' working layout (prisma/, sim/ and round12/ side by side under one folder);
the table above maps each package folder to that layout, and path constants at the top of each script can be edited.

## What is not here

- Abstracts of third-party records, the raw API response pages of the original search and the text batches sent to the
  language model (they contain abstracts). The decision files keep every identifier, title, decision and reason;
  original_review/search.py and revised_search/search_r12.py fetch the records again.
- Full texts of the included studies (copyright). original_review/fulltext.py downloads them again from the URLs in fulltext_log.json.
- The raw API pages and full record dumps of the revised search (about 800 MB). revised_search/search_r12.py repeats the search; records_r12_ids.tsv lists every record it returned.

## Use of language models

Every automated step used Claude models (Anthropic). The prompts are saved next to their outputs. Agreement between two
models measures how reproducibly the written criteria are applied, not agreement between people. The two human authors
verified samples of the automated work and approved the final records (Section 2.5 of the article).

## Licence

Code: MIT licence (LICENSE). Data and documentation: CC BY 4.0. Titles and abstracts of third-party records remain the
property of their authors and publishers and are included for review purposes only.
