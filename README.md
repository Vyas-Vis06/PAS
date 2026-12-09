# The Production Agent Stack: replication package

Data and code for "The Production Agent Stack: a systematic review and layered reference architecture for production
agentic AI systems" (Viswanath, Nantish and Vairavasundaram, submitted to Artificial Intelligence Review).
Repository: https://github.com/Vyas-Vis06/PAS
Every count, table and figure of the article and of Online Resource 1 can be recomputed from these files.

## Quick check

    pip install -r requirements.txt
    python reproduce.py              # reruns the analyses below and compares the key numbers with the article
    python reproduce.py --testbed    # also reruns the fault-injection testbed (about fifteen minutes)

Run from the repository root (Python 3.10 or later; no internet connection needed, the Crossref and OpenReview
lookups are cached in prisma/). reproduce.py prints PASS or FAIL per check and exits 1 on any FAIL. On a clean
copy every result file it rewrites comes out identical to the committed one, so git diff stays empty (the
testbed also writes ms_per_window, wall-clock time per decision window, which differs between machines and is not a result).
The topic-model stability test (T5 in round12/tests/stats_r12.json) needs the abstracts of the included studies, which
are not redistributed; without them stats_r12.py keeps the published T5 values and says so.

## Folders

The folders keep the authors' working layout, so every path in the scripts resolves from a clean checkout.

| Folder | Contents |
|---|---|
| prisma | Original search of 6 October 2026: queries, log with UTC times and hits, de-duplication, title and title-abstract decisions with a reason code per record, full-text retrieval log and decisions with one-line justifications, the extraction and quality-appraisal table, the audits of the citation floor and of the IC4 rule, the three blind automated re-screenings, and the scripts that produce the counts, tables and PRISMA diagram |
| round12/search | Revised search: update protocol (protocol_update.md, dated 3 December 2026), the strings and their run log (search_log_r12.json, search_runs_r12.json), records_r12_ids.tsv (identifiers, titles, year, citations and floor status of all 25,391 new works), the screening prompt and decisions for the 597 new above-floor records, the blind re-screen of 150, and the recall reference set (gold/: survey selection rule, candidates, prompt, every judgement, recall script and results) |
| round12/floor_screen | Screening prompt and decisions for all 5,588 records below the citation floor, and the blind re-screen of 240 |
| round12/floor_bias | Layer and property counts of the core and of the eligible below-floor records |
| round12/open_coding | Layer-blind topic models (with and without the query vocabulary) and the blind open coding, with prompts and outputs |
| round12/agreement | Prompts, blinded inputs and outputs of every automated second coder (extraction and appraisal, framework units, failure modes, recall reference set, open-coding replication, URL-based third coder) |
| round12/external | Coding protocol, the 154 framework units, interface coding, reference-model matrix, failure-mode coverage, the per-layer cases with sources and access dates |
| round12/qsens | The sixteen principal findings re-computed on the four quality subsets |
| round12/tests | stats_r12.py (floor-bias tests, citation bands, recall intervals, topic-model stability, utility sweep), agree_r12.py (kappa, AC1, PABAK for every second coder), agreement_table.py |
| round12/human_validation | The two authors' blind title-and-abstract screening of 200 records (screening_VV.xlsx, screening_AN.xlsx; abstracts removed), their 21 disagreements with the majority decision (disagreements.xlsx), human_agreement.py (kappa, AC1 and Wilson intervals; human_result.json) and final_decisions.py (majority rule and the projection of eligible records the first pass missed; final_decisions.json) |
| round12/gap2 | Full-text assessment of the 7 records that both authors included against the first pass: gap2_fulltext.py (re-downloads the full texts) and gap2_decisions.tsv (decision, property and layer per record) |
| sim | Fault-injection simulator, experiment protocols, telemetry ablation, circuit-breaker and window runs, reported results and archived superseded runs, OpenTelemetry exporter and schema, memory checker |
| refs.py | Reference registry that prisma/synthesize.py imports (with refs_review.json, refs_fixed.json and round12/add_refs_r12.py) |

## Reproducing the main results

    python prisma/synthesize.py                   # extraction table, counts (prisma/counts.json) and generated tables (content/)
    python prisma/fig_prisma.py                   # PRISMA 2020 flow diagram (figs/)
    python round12/tests/stats_r12.py             # floor bias, citation bands, recall intervals, topic-model stability
    python round12/tests/agree_r12.py             # agreement of every automated second coder
    python round12/human_validation/human_agreement.py   # agreement of the two authors' blind screening
    python round12/search/gold/recall.py          # recall of the original search on the reference set
    python round12/search/gold/recall.py --r12    # recall of both searches together
    python round12/search/screen_summary.py       # screen of the new above-floor records
    python sim/experiments.py                     # main fault-injection study (about five minutes)
    python sim/experiments_ext.py                 # extended scenarios S4-S10
    python sim/experiments_r12_telemetry.py       # telemetry ablation
    python sim/experiments_r12_breaker.py         # circuit-breaker isolation and loop window

The scripts overwrite the result files they read back in, so git diff shows any number that changes.

## What is not here

- Abstracts of third-party records, the raw API response pages of the original search and the text batches sent to the
  language model (they contain abstracts). The decision files keep every identifier, title, decision and reason;
  prisma/search.py and round12/search/search_r12.py fetch the records again.
- Full texts of the included studies (copyright). prisma/fulltext.py downloads them again from the URLs in fulltext_log.json.
- The raw API pages and full record dumps of the revised search (about 800 MB). round12/search/search_r12.py repeats the search; round12/search/records_r12_ids.tsv lists every record it returned, and recall.py --r12 reads it when the full dump is absent.

## Use of language models

Every automated step used Claude models (Anthropic). The prompts are saved next to their outputs. Agreement between two
models measures how reproducibly the written criteria are applied, not agreement between people. The two human authors
verified samples of the automated work and approved the final records (Section 2.5 of the article).

## Licence

Code: MIT licence (LICENSE). Data and documentation: CC BY 4.0. Titles and abstracts of third-party records remain the
property of their authors and publishers and are included for review purposes only.
