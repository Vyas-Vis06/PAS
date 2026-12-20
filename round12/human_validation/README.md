# Human screening check (round 12)

Two authors (VV and AN) screened the same 200 records on title and abstract, each alone, blind to the other and to the
automated first pass: 145 drawn at random from the main screening pool (prisma/kappa_sample.csv) and 55 from below the
citation floor. Section 2.5 of the article reports the results.

| File | Contents |
|---|---|
| screening_VV.xlsx, screening_AN.xlsx | One row per record: record id, title, year, link, decision (include/exclude), reason (IC, EC1-EC6), note. The abstract column is empty in this public copy; the link leads to the record. The Criteria sheet is the protocol the coders used. |
| disagreements.xlsx | The 21 records on which the two authors disagreed, with both decisions and the final decision, reached by consensus between the two authors without using the first pass as a vote (round 13; until round 12 the first pass was a third vote). |
| human_agreement.py | Writes human_result.json: agreement between the authors, of each author with the first pass and of the human final decisions (consensus) with the first pass (Cohen's kappa with a bootstrap interval, Gwet's AC1, PABAK). Reads prisma/kappa_key.csv and round12/floor_screen/out for the automated decisions. |
| final_decisions.py | Writes final_decisions.json: applies the human consensus (adjudication.xlsx), lists every record whose human decision differs from the first pass and what happened to it, and projects how many eligible records the first pass excluded outside the sample (Wilson interval). Reads ../gap2/gap2_decisions.tsv and ../../round13/adjudication/gap3_decisions.tsv. |
| adjudication.xlsx | The adjudication sheet of the 21 disagreements (round 13): both authors' decisions, reasons and notes, no first-pass decision; consensus decision, reason, who settled it and when. Built by round13/adjudication/make_adjudication_sheet.py. |

round12/gap2 holds the full-text assessment of the 7 records that both authors included against the first pass, and round13/adjudication/gap3 that of the 3 records the consensus included (plus AgentPRM re-read: gap2 had fetched a different paper of that name). The consensus was reached on a call on 19 Dec 2026: VV accepted AN's decision on 12 records and AN accepted VV's on 9 (adjudication.xlsx, Rationale column). It
used the procedure of the main review (LLM-assisted, same production-property rule): gap2_fulltext.py downloads the
full texts again and counts the evidence, and gap2_decisions.tsv gives the decision, property and layer per record.

Both authors later reviewed every decision and coding end to end (full-text decisions, extraction, quality appraisal,
validation coding, and the decisions and coding added in round 13). That review was not blind and has no agreement
statistic; the blind repeat of those steps is by a second LLM coder (round12/agreement).

    python round12/human_validation/human_agreement.py
    python round12/human_validation/final_decisions.py
