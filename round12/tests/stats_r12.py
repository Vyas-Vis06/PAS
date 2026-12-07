"""Round-12 statistical tests that need no new LLM coding. Writes stats_r12.json next to this file.
T1 utility-weight sweep (loop vs defensive / aggregate); T2 floor-bias significance; T3 recall Wilson CIs;
T4 eligibility by citation band below the floor; T5 NMF stability (NMI vs k, bootstrap); T6 year trend of layer shares.
"""
import csv, glob, json, os, sys, collections, random
import numpy as np
from scipy import stats
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
OUT = os.path.join(H, 'stats_r12.json')
out = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}   # keeps keys written by other scripts (floor_recheck)

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - h) / d, 4), round((c + h) / d, 4))

# T1 utility weight sweep
tel = json.load(open(os.path.join(R, 'sim', 'results_r12', 'telemetry.json'), encoding='utf-8'))['raw']
A, D, B = 'Loop, per-layer telemetry (a)', 'Defensive static', 'Loop, aggregate telemetry (b)'
sweep = {}
for mu in (0, 0.0005, 0.001, 0.002, 0.004, 0.008):
    row = {}
    for base in (D, B):
        w = l = 0
        for sid, sc in tel.items():
            ua = np.array(sc[A]['success']) - mu * np.array(sc[A]['cost'])
            ub = np.array(sc[base]['success']) - mu * np.array(sc[base]['cost'])
            d = ua - ub
            if d.std() == 0: continue
            lo, hi = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d))
            w += lo > 0; l += hi < 0
        row[base] = dict(wins=int(w), losses=int(l))
    sweep[str(mu)] = row
out['T1_utility_sweep'] = sweep

# T2 floor bias significance
fb = json.load(open(os.path.join(R, 'round12', 'floor_bias', 'floor_bias.json'), encoding='utf-8'))
t2 = {}
for block in ('layer', 'prop'):
    c, b = fb[block]['core'], fb[block]['below']
    ks = [k for k in c if c[k] + b[k] > 0]
    tab = np.array([[c[k] for k in ks], [b[k] for k in ks]])
    chi2, p, dof, _ = stats.chi2_contingency(tab)
    V = np.sqrt(chi2 / (tab.sum() * (min(tab.shape) - 1)))
    nc, nb = tab[0].sum(), tab[1].sum()
    per = {}
    for k in ks:
        pv = stats.fisher_exact([[c[k], nc - c[k]], [b[k], nb - b[k]]])[1]
        per[k] = dict(core=round(c[k] / nc, 4), below=round(b[k] / nb, 4), p=pv)
    order = sorted(per, key=lambda k: per[k]['p']); m = len(order)
    for i, k in enumerate(order):   # Holm
        per[k]['p_holm'] = min(1.0, max(per[o]['p'] * (m - j) for j, o in enumerate(order[:i + 1])))
        per[k]['sig_holm'] = per[k]['p_holm'] < 0.05
    t2[block] = dict(chi2=round(chi2, 2), dof=dof, p=p, cramers_v=round(float(V), 3), per=per)
out['T2_floor_bias'] = t2

# T3 recall CIs
rec = json.load(open(os.path.join(R, 'round12', 'search', 'gold', 'recall_original.json'), encoding='utf-8'))
t3 = {}
for grp, d in [('overall', rec['overall'])] + list(rec['by_survey'].items()):
    t3[grp] = dict(n=d['n'], before=round(d['recall_before_floor'], 4), before_ci=wilson(d['found_before_floor'], d['n']),
                   after=round(d['recall_after_floor'], 4), after_ci=wilson(d['found_after_floor'], d['n']))
out['T3_recall'] = t3

# T4 eligibility by citation band below the floor
rm = {r['rid']: r for r in csv.DictReader(open(os.path.join(R, 'round12', 'floor_screen', 'records_map.tsv'), encoding='utf-8'), delimiter='\t')}
dec = {}
for f in sorted(glob.glob(os.path.join(R, 'round12', 'floor_screen', 'out', 'batch_*.csv'))):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        dec[r['record']] = r['decision']
bands = [(0, 0), (1, 4), (5, 19), (20, 39), (40, 99)]
t4 = {}
for lo, hi in bands:
    ids = [k for k, r in rm.items() if lo <= int(r['cites'] or 0) <= hi and k in dec]
    k = sum(dec[i] == 'include' for i in ids)
    t4[f'{lo}-{hi}'] = dict(n=len(ids), eligible=k, share=round(k / len(ids), 4) if ids else None, ci=wilson(k, len(ids)))
cites = np.array([int(rm[i]['cites'] or 0) for i in dec]); inc = np.array([dec[i] == 'include' for i in dec])
# the 40-99 band can only hold 2022-24 work (2025-26 floor is 40): split bands by year window, and test within window
yrs = np.array([int(rm[i]['year'] or 0) for i in dec]); t4w = {}
for wname, wsel in (('2022-2024', yrs <= 2024), ('2025-2026', yrs >= 2025)):
    rows_ = {}
    for lo, hi in bands:
        sel = wsel & (cites >= lo) & (cites <= hi); n_, k_ = int(sel.sum()), int(inc[sel].sum())
        if n_: rows_[f'{lo}-{hi}'] = dict(n=n_, eligible=k_, share=round(k_ / n_, 4), ci=wilson(k_, n_))
    c_, i_ = cites[wsel], inc[wsel]
    t4w[wname] = dict(bands=rows_, n=int(wsel.sum()), share=round(float(i_.mean()), 4), spearman=round(float(stats.spearmanr(c_, i_).correlation), 4),
                      mannwhitney_p=float(stats.mannwhitneyu(c_[i_], c_[~i_]).pvalue), median_eligible=float(np.median(c_[i_])), median_ineligible=float(np.median(c_[~i_])))
out['T4_citation_band'] = dict(bands=t4, by_window=t4w, spearman_cites_vs_eligible=float(stats.spearmanr(cites, inc).correlation),
                               mannwhitney_p=float(stats.mannwhitneyu(cites[inc], cites[~inc]).pvalue),
                               median_cites_eligible=float(np.median(cites[inc])), median_cites_ineligible=float(np.median(cites[~inc])))

# T6 year trend of layer shares (below-floor eligible, by year)
yr = collections.defaultdict(collections.Counter)
for f in sorted(glob.glob(os.path.join(R, 'round12', 'floor_screen', 'out', 'batch_*.csv'))):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        if r['decision'] == 'include':
            yr[rm[r['record']]['year']][r['layer']] += 1
out['T6_below_floor_layer_by_year'] = {y: dict(c) for y, c in sorted(yr.items())}

# T5 NMF stability: NMI vs k (full vocabulary) and 100 bootstrap resamples at the chosen k
sys.path.insert(0, os.path.join(R, 'round12', 'open_coding'))
import unsupervised as U
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics import normalized_mutual_info_score as nmi, adjusted_rand_score as ari
ids, texts = U.read_blocks(os.path.join(R, 'round12', 'open_coding', 'blind_llm', 'studies.txt'))
if any(t.endswith('[removed]') for t in texts):   # public repository copy: abstracts are not redistributed
    print('T5 skipped: blind_llm/studies.txt holds no abstracts (not redistributed); the published T5 values are kept')
    out['T5_nmf'] = json.load(open(os.path.join(H, 'stats_r12.json'), encoding='utf-8'))['T5_nmf']
else:
    lab = U.read_labels(os.path.join(R, 'round12', 'open_coding', 'blind_map.tsv'))
    vec = TfidfVectorizer(stop_words=sorted(ENGLISH_STOP_WORDS | U.GENERIC), ngram_range=(1, 2), min_df=4, max_df=0.5, sublinear_tf=True,
                          token_pattern=r'(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b')
    X = vec.fit_transform(texts); terms = vec.get_feature_names_out()
    keep = [i for i, t in enumerate(terms) if not (set(t.split()) & U.GENERIC)]; X = X[:, keep]
    y = np.array([lab.get(i, '?') for i in ids]); ok = y != '?'
    byk = {}
    for k in range(6, 17):
        m, W = min((U.nmf_fit(X, k, s) for s in range(U.NRESTART)), key=lambda r: r[0].reconstruction_err_)
        c = W.argmax(1); byk[k] = dict(nmi=round(float(nmi(y[ok], c[ok])), 4), ari=round(float(ari(y[ok], c[ok])), 4))
    rng = np.random.default_rng(20261206); boot = []
    for b in range(100):
        idx = rng.choice(len(ids), len(ids), replace=True)
        m, W = U.nmf_fit(X[idx], 9, b)
        c = W.argmax(1); yy = y[idx]; o = yy != '?'
        boot.append(float(nmi(yy[o], c[o])))
    out['T5_nmf'] = dict(nmi_by_k=byk, bootstrap_k9=dict(mean=round(float(np.mean(boot)), 4), ci=[round(float(np.percentile(boot, 2.5)), 4), round(float(np.percentile(boot, 97.5)), 4)]))
json.dump(out, open(os.path.join(H, 'stats_r12.json'), 'w'), indent=1, default=float)
print(json.dumps({k: (v if k != 'T6_below_floor_layer_by_year' else '...') for k, v in out.items()}, default=float)[:4000])
