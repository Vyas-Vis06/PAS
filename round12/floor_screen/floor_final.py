"""Below-floor screening with the human decisions of round 13 applied: rows of out/batch_*.csv, replaced by
floor_overrides.tsv where the two authors' final decision differs from the automated pass. Analyses of the floor
(floor_bias.py, tests/stats_r12.py) read this; agreement analyses read out/ directly (the automated pass)."""
import csv, glob, os
H = os.path.dirname(os.path.abspath(__file__))


def rows():
    out = {}
    for f in sorted(glob.glob(os.path.join(H, 'out', 'batch_*.csv'))):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            out[r['record']] = r
    for o in csv.DictReader(open(os.path.join(H, 'floor_overrides.tsv'), encoding='utf-8'), delimiter='\t'):
        assert o['record'] in out
        out[o['record']] = {k: o[k] for k in ('record', 'decision', 'reason', 'layer', 'type', 'property')}
    return list(out.values())


if __name__ == '__main__':
    r = rows()
    assert len(r) == 5588
    print(len(r), 'records,', sum(x['decision'] == 'include' for x in r), 'eligible')
