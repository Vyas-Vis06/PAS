"""Agreement of the first-pass screening decisions with blind automated re-screenings of the 145-record sample.

Each pass in automated_screening/pass_<name>.csv (record,decision,reason) was made by a different LLM that saw only the
title, year and abstract of each record (automated_screening/records.txt) and the written criteria
(automated_screening/protocol.txt), never the first-pass decisions. This measures agreement between models of one
family (the first pass was also Claude), not human inter-rater reliability. Writes llm_agreement.json.

    python llm_agreement.py
"""
import csv, json, os
import numpy as np
from kappa import kappa

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "automated_screening")
PASSES = {"haiku": "Claude Haiku 5.5 (claude-haiku-5-5)", "sonnet": "Claude Sonnet 5.5 (claude-sonnet-5-5)",
          "opus": "Claude Opus 5.5 (claude-opus-5-5)"}


def fleiss(table):
    """Fleiss' kappa; table[i][j] = raters who put subject i in category j (same rater count for every subject)."""
    t = np.asarray(table, float)
    n = t.sum(1)[0]
    assert (t.sum(1) == n).all()
    p_j = t.sum(0) / t.sum()
    p_i = ((t * t).sum(1) - n) / (n * (n - 1))
    pe = (p_j ** 2).sum()
    return float((p_i.mean() - pe) / (1 - pe))


def boot_ci(a, b, reps=2000, seed=0):
    rng = np.random.default_rng(seed)
    a, b, n = np.array(a), np.array(b), len(a)
    ks = [kappa(list(a[i]), list(b[i])) for i in (rng.integers(0, n, n) for _ in range(reps))]
    return [float(np.percentile(ks, 2.5)), float(np.percentile(ks, 97.5))]


def main():
    key = {r["record"]: r["first_pass"] for r in csv.DictReader(open(os.path.join(HERE, "kappa_key.csv"), encoding="utf-8"))}
    recs = list(key)
    dec = {}
    for name in PASSES:
        rows = list(csv.DictReader(open(os.path.join(DIR, f"pass_{name}.csv"), encoding="utf-8")))
        d = {r["record"].strip(): r["decision"].strip().lower() for r in rows}
        assert len(rows) == len(key) and set(d) == set(key), (name, len(rows))
        assert set(d.values()) <= {"include", "exclude"}, (name, set(d.values()))
        dec[name] = [d[r] for r in recs]
    first = [key[r] for r in recs]
    out = dict(n=len(recs), first_pass_includes=first.count("include"), passes={})
    for name, label in PASSES.items():
        b = dec[name]
        out["passes"][name] = dict(model=label, includes=b.count("include"),
                                   agreement=sum(x == y for x, y in zip(first, b)) / len(b), kappa=kappa(first, b),
                                   kappa_ci95=boot_ci(first, b),
                                   first_inc_model_exc=sum(x == "include" and y == "exclude" for x, y in zip(first, b)),
                                   first_exc_model_inc=sum(x == "exclude" and y == "include" for x, y in zip(first, b)))
    votes = [[sum(dec[m][i] == c for m in PASSES) for c in ("include", "exclude")] for i in range(len(recs))]
    maj = ["include" if v[0] > v[1] else "exclude" for v in votes]
    out["majority"] = dict(agreement=sum(x == y for x, y in zip(first, maj)) / len(maj), kappa=kappa(first, maj),
                           kappa_ci95=boot_ci(first, maj))
    out["fleiss_automated"] = fleiss(votes)
    out["fleiss_all"] = fleiss([[v[0] + (f == "include"), v[1] + (f == "exclude")] for v, f in zip(votes, first)])
    out["unanimous_with_first"] = sum(all(dec[m][i] == first[i] for m in PASSES) for i in range(len(recs)))
    json.dump(out, open(os.path.join(HERE, "llm_agreement.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    # Fleiss (1971) worked example as given in the standard textbook table: 10 subjects, 5 categories, 14 raters
    ex = [[0, 0, 0, 0, 14], [0, 2, 6, 4, 2], [0, 0, 3, 5, 6], [0, 3, 9, 2, 0], [2, 2, 8, 1, 1],
          [7, 7, 0, 0, 0], [3, 2, 6, 3, 0], [2, 5, 3, 2, 2], [6, 5, 2, 1, 0], [0, 2, 2, 3, 7]]
    assert abs(fleiss(ex) - 0.210) < 0.001, fleiss(ex)
    assert abs(fleiss([[3, 0], [0, 3], [3, 0]]) - 1.0) < 1e-12
    main()
