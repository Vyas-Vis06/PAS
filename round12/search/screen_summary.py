"""out/batch_*.csv + records_map.tsv -> screen_r12_summary.json: title/abstract screen of the new above-floor records of the coverage search.
EC5 records with >= 500 citations are eligible by the citation route of IC4 (the screener was not shown citation counts)."""
import csv, glob, json, os, collections
import numpy as np
from scipy import stats
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
rm = {r['rid']: r for r in csv.DictReader(open(os.path.join(H, 'records_map.tsv'), encoding='utf-8'), delimiter='\t')}
rows = [r for f in sorted(glob.glob(os.path.join(H, 'out', 'batch_*.csv'))) for r in csv.DictReader(open(f, encoding='utf-8'))]
assert len(rows) == len(rm), (len(rows), len(rm))
prop = [r for r in rows if r['decision'] == 'include']
cite = [r for r in rows if r['reason'] == 'EC5' and int(rm[r['record']]['cites'] or 0) >= 500]
elig = prop + cite
reasons = collections.Counter(r['reason'] for r in rows)
layers = collections.Counter(r['layer'] for r in prop)
props = collections.Counter(r['property'] for r in prop)
years = collections.Counter(rm[r['record']]['year'] for r in elig)
# layer mix of the 106 property-route records (the 4 citation-route records have no layer code) against two baselines:
# the cited core (full-text coding) and the eligible below-floor arm of T06 (abstract coding, same prompt). round12/floor_bias uses the same layer names.
FB = json.load(open(os.path.join(R, 'round12', 'floor_bias', 'floor_bias.json'), encoding='utf-8'))['layer']
def compare(base):
    ks = [k for k in base if base[k] + layers.get(k, 0) > 0]
    tab = np.array([[base[k] for k in ks], [layers.get(k, 0) for k in ks]]); nb_, nn_ = tab.sum(1)
    chi2, p, dof, _ = stats.chi2_contingency(tab)
    fp = {k: stats.fisher_exact([[n_, nn_ - n_], [c_, nb_ - c_]])[1] for k, c_, n_ in zip(ks, tab[0], tab[1])}
    o = sorted(fp, key=fp.get); holm = {k: min(1.0, max(fp[x] * (len(o) - j) for j, x in enumerate(o[:i + 1]))) for i, k in enumerate(o)}
    return dict(keys=ks, base=[int(x) for x in tab[0]], new=[int(x) for x in tab[1]], chi2=round(float(chi2), 2), dof=int(dof), p=float(p),
                cramers_v=round(float(np.sqrt(chi2 / tab.sum())), 3), holm_significant={k: round(holm[k], 4) for k in ks if holm[k] < 0.05},
                share_pct={k: [round(100 * c_ / nb_, 1), round(100 * n_ / nn_, 1)] for k, c_, n_ in zip(ks, tab[0], tab[1])})
vc, vb = compare(FB['core']), compare(FB['below'])
_ki = [i for i, k in enumerate(vb['keys']) if k != 'Interaction']
_c2, _p, _d, _ = stats.chi2_contingency(np.array([[vb['base'][i] for i in _ki], [vb['new'][i] for i in _ki]]))
vb['without_interaction'] = dict(chi2=round(float(_c2), 2), dof=int(_d), p=float(_p))
vc['core'] = vc['base']  # figs_r12b.py reads 'core'
pool = {k: FB['core'][k] + layers.get(k, 0) for k in FB['core']}; npool = sum(pool.values())
rank = lambda d: sorted(d, key=lambda k: -d[k])
pooled = {k: dict(core_pct=round(100 * FB['core'][k] / sum(FB['core'].values()), 1), pooled_pct=round(100 * pool[k] / npool, 1),
                  core_rank=rank(FB['core']).index(k) + 1, pooled_rank=rank(pool).index(k) + 1) for k in FB['core']}
out = dict(screened=len(rows), eligible=len(elig), eligible_property_route=len(prop), eligible_citation_route=len(cite),
           reasons=dict(reasons), layers_property_route=dict(layers), properties=dict(props), eligible_by_year=dict(sorted(years.items())),
           layer_mix_vs_core=vc, layer_mix_vs_below_floor=vb, core_pooled_with_new=pooled,
           citation_route_titles=[rm[r['record']]['title'] for r in cite])
pg, po = pooled['Governance'], pooled['Orchestration']
f = lambda d: ', '.join(d) if d else 'none'
pv = '< 0.001' if vc['p'] < 0.001 else f"= {vc['p']:.3f}"
out['sentence'] = (f"Of the {len(rows)} records that the coverage search added above the floor, {len(elig)} ({100 * len(elig) / len(rows):.0f}%) met the criteria on title and abstract "
                   f"({len(prop)} by the production-property route, {len(cite)} by the citation route); the most common exclusions are capability-only studies "
                   f"({reasons['EC5'] - len(cite)}) and domain-specific studies ({reasons['EC1']}). The layer mix of the {len(prop)} property-route records differs from the cited core "
                   f"(chi-square {vc['chi2']:.1f}, p {pv}, V {vc['cramers_v']:.2f}; Holm-significant: {f([k.lower() for k in vc['holm_significant']])}), "
                   f"but against the candidate records below the floor, which were coded the same way from abstracts, only {f([k.lower() for k in vb['holm_significant']])} differs after Holm correction "
                   f"(overall chi-square {vb['chi2']:.1f}, p {'< 0.001' if vb['p'] < 0.001 else f'= {vb[chr(112)]:.3f}'}, V {vb['cramers_v']:.2f}); with interaction left out the two do not differ "
                   f"(chi-square {vb['without_interaction']['chi2']:.1f}, p = {vb['without_interaction']['p']:.2f}). Apart from interaction, which has a search block of its own only in the revised strings, the new records therefore resemble other recent eligible work. "
                   f"Added to the core, they would lower the governance share from {pg['core_pct']:.0f}% to {pg['pooled_pct']:.0f}% (it stays the largest layer) and move orchestration from rank {po['core_rank']} ({po['core_pct']:.0f}%) to rank {po['pooled_rank']} ({po['pooled_pct']:.0f}%). "
                   "These records would go to full-text assessment in a further update; they are not added to the review pool. ")
# blind re-screen of a stratified 150-record sample by a different model (recheck/), if present
rcp = os.path.join(H, 'recheck', 'out', 'recheck.csv')
if os.path.exists(rcp):
    from sklearn.metrics import cohen_kappa_score as ck
    first = {r['record']: r for r in rows}; sec = list(csv.DictReader(open(rcp, encoding='utf-8')))
    a = np.array([first[r['record']]['decision'] for r in sec]); b = np.array([r['decision'] for r in sec])
    rng = np.random.default_rng(20261203); bs = [ck(a[i], b[i]) for i in (rng.integers(0, len(a), len(a)) for _ in range(2000))]
    po = float(np.mean(a == b)); pi = (np.mean(a == 'include') + np.mean(b == 'include')) / 2; pe = 2 * pi * (1 - pi)
    both = [(first[r['record']]['layer'], r['layer']) for r in sec if r['decision'] == 'include' == first[r['record']]['decision']]
    out['recheck'] = dict(n=len(sec), agree=round(po, 3), kappa=round(float(ck(a, b)), 3), ci=[round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)],
                          ac1=round((po - pe) / (1 - pe), 3), first_includes=int((a == 'include').sum()), second_includes=int((b == 'include').sum()),
                          layer_agree_on_joint_includes=[sum(x == y for x, y in both), len(both)])
    rc = out['recheck']
    out['sentence'] += (f"A blind re-screen of a stratified sample of {rc['n']} of these records by Claude Haiku (the screen itself was by Claude Sonnet) agrees on {100 * rc['agree']:.0f}% of decisions "
                        f"(kappa {rc['kappa']:.2f} [{rc['ci'][0]:.2f}, {rc['ci'][1]:.2f}], AC1 {rc['ac1']:.2f}; {rc['first_includes']} against {rc['second_includes']} inclusions), in line with the 0.66 of the Haiku re-screen of the main pool. ")
# screen sensitivity: reference-set studies (gold includes) that are among the new above-floor records
import re as _re
_n = lambda t: _re.sub(r'[^a-z0-9]', '', (t or '').lower())
gold_inc = {_n(r['title']) for r in csv.DictReader(open(os.path.join(H, 'gold', 'gold_decisions.csv'), encoding='utf-8')) if r['decision'] == 'include'}
gm = [r for r in rows if _n(rm[r['record']]['title']) in gold_inc]
out['sensitivity_vs_reference_set'] = dict(n=len(gm), included=sum(r['decision'] == 'include' for r in gm) + sum(r in cite for r in gm),
                                          excluded_reasons=dict(collections.Counter(r['reason'] for r in gm if r['decision'] != 'include' and r not in cite)))
sv = out['sensitivity_vs_reference_set']
if sv['n']:
    ec5 = sv['excluded_reasons'].get('EC5', 0); other = sum(sv['excluded_reasons'].values()) - ec5
    out['sentence'] += (f"Of the {sv['n']} reference-set studies among these records, the screen includes {sv['included']} and excludes {ec5} as capability-only, a criterion the reference-set judge did not apply; "
                        f"on the criteria both share it includes {sv['included']} of {sv['included'] + other}. ")
json.dump(out, open(os.path.join(H, 'screen_r12_summary.json'), 'w', encoding='utf-8'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'citation_route_titles'}, indent=1))
