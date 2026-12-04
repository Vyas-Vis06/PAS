"""Round-12 robustness tables for Online Resource S10: circuit-breaker isolation, loop window (T22, T24) from
results_r12/breaker.json, and the cost-weight sweep (T23) from round12/tests/stats_r12.json. Writes content/gen_simbreaker.md."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, '..', 'content')
b = json.load(open(os.path.join(H, 'results_r12', 'breaker.json')))['paired']
sw = json.load(open(os.path.join(H, '..', 'round12', 'tests', 'stats_r12.json')))['T1_utility_sweep']
NAMES = {r.split()[0]: r.split(' |')[0] for r in open(os.path.join(C, 'gen_simcondensed.md'), encoding='utf-8').read().splitlines()[2:] if r[:1] == 'S'}
COLS = [('Loop, per-layer, breaker off (a-nb) - Loop, aggregate telemetry (b)', 'Breaker off: per-layer minus aggregate'),
        ('Loop, per-layer telemetry (a) - Loop, per-layer, breaker off (a-nb)', 'Effect of the breaker: (a) minus breaker off'),
        ('Loop, per-layer, W=25 - Defensive static', 'Loop with W = 25 minus defensive'),
        ('Loop, per-layer, W=100 - Defensive static', 'Loop with W = 100 minus defensive')]
SC = sorted({k.split(' | ')[0] for k in b}, key=lambda s: int(s[1:]))
f = lambda u: f"{u['mean']:+.4f} [{u['lo']:+.4f}, {u['hi']:+.4f}]" + ('*' if u['p'] < 0.05 / 11 else '')
out = ['::table tab:simbreaker | Circuit-breaker isolation and loop window (simulation only; 20 held-out seeds, 2,000 tasks each, all other settings frozen). '
       'Paired difference in utility (success minus 0.002 times cost) with the 95% interval; * marks p < 0.05/11. The first column repeats the telemetry ablation of Table {tab:simtelpaired} with the breaker switched off in the per-layer loop as well, '
       'so that the two loops differ only in attribution. The reported loop uses W = 50. Synthetic data',
       'Scenario | ' + ' | '.join(c[1] for c in COLS)]
cnt = {c[0]: [0, 0, 0, 0] for c in COLS}
for s in SC:
    row = []
    for key, _ in COLS:
        u = b[f'{s} | {key}']['utility']; row.append(f(u))
        sig = u['lo'] > 0 or u['hi'] < 0; bon = u['p'] < 0.05 / 11
        if sig: cnt[key][0 if u['mean'] > 0 else 2] += 1
        if sig and bon: cnt[key][1 if u['mean'] > 0 else 3] += 1
    out.append(NAMES.get(s, s) + ' | ' + ' | '.join(row))
out.append('Better / worse (Bonferroni) | ' + ' | '.join(f'{c[0]} ({c[1]}) / {c[2]} ({c[3]})' for c in cnt.values()))
out += ['::end', '',
        '::table tab:simsweep | Sensitivity of the loop comparisons to the cost weight of the utility (simulation only). Number of the 11 scenarios in which the reported loop has a significantly higher or lower utility '
        '(95% paired interval excludes zero) than defensive static and than the aggregate-only loop; the reported weight is 0.002. Synthetic data',
        'Cost weight | Loop vs defensive static, better / worse | Per-layer vs aggregate-only loop, better / worse']
for mu, r in sw.items():
    d, a = r['Defensive static'], r['Loop, aggregate telemetry (b)']
    out.append(f"{mu} | {d['wins']} / {d['losses']} | {a['wins']} / {a['losses']}")
out.append('::end')
open(os.path.join(C, 'gen_simbreaker.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
