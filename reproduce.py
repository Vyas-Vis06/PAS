"""Rerun the analyses of the replication package and compare the key numbers with the article.
    python reproduce.py              (about two minutes)
    python reproduce.py --testbed    (adds the fault-injection testbed, about fifteen minutes)
Run from the repository root. Prints PASS or FAIL per check; exit code 1 on any FAIL."""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STEPS = [
    'prisma/synthesize.py', 'prisma/fig_prisma.py', 'round12/tests/stats_r12.py', 'round12/tests/agree_r12.py',
    'round12/search/gold/recall.py', 'round12/search/gold/recall.py --r12', 'round12/search/screen_summary.py',
    'round12/floor_bias/floor_bias.py', 'round12/human_validation/human_agreement.py', 'round12/qsens/qsens.py',
]
TESTBED = ['sim/experiments.py', 'sim/experiments_ext.py', 'sim/experiments_r12_telemetry.py', 'sim/experiments_r12_breaker.py']
J = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))

# (description, file, path into the JSON, value printed in the article)
CHECKS = [
    ('records screened on title and abstract (original search)', 'prisma/counts.json', ['ident', 'to_screening'], 722),
    ('records removed by the citation floor', 'prisma/counts.json', ['ident', 'auto_below_floor'], 5588),
    ('unique records of the original search', 'prisma/counts.json', ['ident', 'unique'], 6322),
    ('included studies', 'prisma/counts.json', ['total'], 309),
    ('recall of the original search before the floor', 'round12/search/gold/recall_original.json', ['overall', 'recall_before_floor'], 0.4241),
    ('recall of the original search after the floor', 'round12/search/gold/recall_original.json', ['overall', 'recall_after_floor'], 0.2786),
    ('recall of both searches before the floor', 'round12/search/gold/recall_r12.json', ['overall', 'recall_before_floor'], 0.613),
    ('recall of both searches after the floor', 'round12/search/gold/recall_r12.json', ['overall', 'recall_after_floor'], 0.3591),
    ('new above-floor records screened (coverage search)', 'round12/search/screen_r12_summary.json', ['screened'], 597),
    ('new above-floor records meeting the criteria on title and abstract', 'round12/search/screen_r12_summary.json', ['eligible'], 110),
    ('floor bias, layer mix chi-square', 'round12/tests/stats_r12.json', ['T2_floor_bias', 'layer', 'chi2'], 76.69),
    ('floor bias, layer mix Cramer V', 'round12/tests/stats_r12.json', ['T2_floor_bias', 'layer', 'cramers_v'], 0.175),
    ('reference-set second judge, kappa', 'round12/tests/agreement_r12.json', ['gold', 'kappa'], 0.88),
    ('below-floor records meeting the criteria', 'round12/floor_bias/floor_bias.json', ['eligible'], 2194),
    ('two authors, blind screening of 200, kappa', 'round12/human_validation/human_result.json', ['all', 'human_vs_human', 'kappa'], 0.774),
    ('authors\' consensus against the first pass, kappa', 'round12/human_validation/human_result.json', ['all', 'consensus_vs_auto', 'kappa'], 0.685),
    ('quality subset without Q3 (>= 3 of 4), studies', 'round12/qsens/qsens.json', ['subsets', 'c3w', 'n_primary'], 191),
]


def get(d, path):
    for k in path:
        d = d[k]
    return d


steps = STEPS + (TESTBED if '--testbed' in sys.argv else [])
env = dict(os.environ, PYTHONIOENCODING='utf-8', MPLBACKEND='Agg')
bad = 0
for s in steps:
    script, *args = s.split()
    r = subprocess.run([sys.executable, os.path.join(ROOT, script)] + args, cwd=ROOT, env=env, capture_output=True, text=True)
    ok = r.returncode == 0
    bad += not ok
    print(('PASS' if ok else 'FAIL') + '  run ' + s)
    if not ok:
        print('      ' + (r.stderr.strip().splitlines() or ['(no error output)'])[-1])
for desc, f, path, want in CHECKS:
    try:
        got = get(J(f), path)
        ok = abs(float(got) - want) <= (0.0005 if isinstance(want, float) else 0)
    except (OSError, KeyError, TypeError, ValueError) as e:
        got, ok = f'{type(e).__name__}', False
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {desc}: {got} (article: {want})")
print('all checks passed' if not bad else f'{bad} check(s) failed')
sys.exit(1 if bad else 0)
