# Human screening check (round 12)

Two authors (VV and AN) screened the same 200 records on title and abstract, each alone, blind to the other and to the
automated first pass: 145 drawn at random from the main screening pool (prisma/kappa_sample.csv) and 55 from below the
citation floor. Section 2.5 of the article reports the results.

| File | Contents |
|---|---|
| screening_VV.xlsx, screening_AN.xlsx | One row per record: record id, title, year, link, decision (include/exclude), reason (IC, EC1-EC6), note. The abstract column is empty in this public copy; the link leads to the record. The Criteria sheet is the protocol the coders used. |
| disagreements.xlsx | The 21 records on which the two authors disagreed, with both decisions and the final decision by majority of three raters (VV, AN and the automated first pass). |
| human_agreement.py | Writes human_result.json: agreement between the authors and of each author with the first pass (Cohen's kappa with a bootstrap interval, Gwet's AC1, PABAK). Reads prisma/kappa_key.csv and round12/floor_screen/out for the automated decisions. |
| final_decisions.py | Writes final_decisions.json: applies the majority rule, lists the records both authors decided against the first pass, and projects how many eligible records the first pass excluded outside the sample (Wilson interval). Reads ../gap2/gap2_decisions.tsv. |

round12/gap2 holds the full-text assessment of the 7 records that both authors included against the first pass. It
used the procedure of the main review (LLM-assisted, same production-property rule): gap2_fulltext.py downloads the
full texts again and counts the evidence, and gap2_decisions.tsv gives the decision, property and layer per record.

People did not check the full-text decisions, the extraction, the quality appraisal or the validation coding; those
were repeated only by a blind second LLM coder (round12/agreement).

    python round12/human_validation/human_agreement.py
    python round12/human_validation/final_decisions.py
