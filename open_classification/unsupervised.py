"""Layer-blind topic discovery (TF-IDF + NMF, LSA + Ward) compared with PAS labels only AFTERWARDS.
Usage: python unsupervised.py --input studies.txt --labels blind_map.tsv [--label-col primary_layer] [--k N] [--out-prefix unsupervised]
Input: blocks '### ID / Title: .. / Abstract: ..'. Labels: TSV with an id column and a label column.
No label or layer name is used to build features or seeds.
k rule (fixed in advance): the k in 6..16 with the highest mean pairwise cosine similarity of Hungarian-matched
topic-term matrices over 10 NMF restarts (ties -> smaller k).
"""
import argparse, json, os, re, itertools, collections
import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.decomposition import NMF, TruncatedSVD
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import normalize
from sklearn.metrics import normalized_mutual_info_score as nmi, adjusted_rand_score as ari

GENERIC = {'llm', 'llms', 'agent', 'agents', 'agentic', 'language', 'model', 'models', 'large', 'paper', 'propose', 'proposed', 'introduce',
           'introduces', 'present', 'presents', 'show', 'shows', 'results', 'using', 'based', 'novel', 'new', 'approach', 'method', 'methods',
           'work', 'study', 'demonstrate', 'demonstrates', 'existing', 'across', 'tasks', 'task', 'ai'}
KS = range(6, 17)
NRESTART, NPERM = 10, 1000


def read_blocks(path):
    ids, texts = [], []
    for b in re.split(r'^### ', open(path, encoding='utf-8').read(), flags=re.M)[1:]:
        i, rest = b.split('\n', 1)
        t = re.search(r'^Title: (.*)$', rest, re.M)
        a = re.search(r'^Abstract: (.*)$', rest, re.M)
        ab = (a.group(1) if a else '').replace('(no abstract)', '')
        ids.append(i.strip())
        texts.append((t.group(1) if t else '') + '. ' + ab)
    return ids, texts


def read_labels(path, id_col='id', label_col='primary_layer'):
    rows = [l.rstrip('\n').split('\t') for l in open(path, encoding='utf-8') if l.strip()]
    h = rows[0]
    return {r[h.index(id_col)]: r[h.index(label_col)] for r in rows[1:]}


def nmf_fit(X, k, seed):
    m = NMF(k, init='random', random_state=seed, max_iter=3000, tol=1e-4)
    return m, m.fit_transform(X)


def stability(Hs):
    sims = []
    for a, b in itertools.combinations(Hs, 2):
        C = normalize(a) @ normalize(b).T
        r, c = linear_sum_assignment(-C)
        sims.append(C[r, c].mean())
    return float(np.mean(sims))


def contingency(y, c):
    ls, cs = sorted(set(y)), sorted(set(c))
    return ls, cs, np.array([[sum(1 for a, b in zip(y, c) if a == l and b == t) for t in cs] for l in ls])


def hung_purity(y, c):
    """Hungarian-matched purity: one-to-one match of clusters to labels, share of items in matched cells."""
    T = contingency(y, c)[2]
    r, cc = linear_sum_assignment(-T)
    return T[r, cc].sum() / len(y)


def verdicts(ls, cs, T):
    """Per-layer verdict. p = share of the layer's members in a cluster, q = share of the cluster's members from the layer.
    recovered: some cluster has p>=.5 and q>=.5. merged: p>=.5 but q<.5 (layer lives inside a mixed cluster).
    split: p_max<.5 but lift>=1.5 somewhere (enriched yet spread over 2+ clusters). not recovered: p_max<.5 and lift<1.5.
    Emergent cluster: no layer has p>=.5 or q>=.5 in it."""
    N = T.sum()
    P = T / T.sum(1, keepdims=True)
    Q = T / T.sum(0, keepdims=True)
    lift = P / (T.sum(0) / N)
    out = {}
    for i, l in enumerate(ls):
        j = int(P[i].argmax())
        pm = P[i, j]
        if pm >= .5 and Q[i, j] >= .5:
            v = 'recovered'
        elif pm >= .5:
            v = 'merged'
        elif lift[i].max() >= 1.5:
            v = 'split'
        else:
            v = 'not recovered'
        top = np.argsort(-P[i])[:3]
        out[l] = dict(verdict=v, n=int(T[i].sum()), main_topic=str(cs[j]), p_main=round(float(pm), 3), q_main=round(float(Q[i, j]), 3),
                      max_lift=round(float(lift[i].max()), 2), top_clusters={str(cs[t]): round(float(P[i, t]), 3) for t in top})
    emergent = [str(cs[j]) for j in range(len(cs)) if not ((P[:, j] >= .5).any() or (Q[:, j] >= .5).any())]
    return out, emergent


def compare(y, c, nperm=NPERM, seed=1):
    """y: PAS labels, c: partition (same order). Metrics + permutation null (labels shuffled nperm times)."""
    rng = np.random.default_rng(seed)
    y, c = list(y), list(c)
    fns = dict(NMI=nmi, ARI=ari, purity=hung_purity)
    obs = {k: f(y, c) for k, f in fns.items()}
    null = {k: [] for k in fns}
    for _ in range(nperm):
        s = list(rng.permutation(y))
        for k, f in fns.items():
            null[k].append(f(s, c))
    res = {}
    for k in fns:
        n = np.array(null[k])
        res[k] = dict(obs=round(float(obs[k]), 4), null_mean=round(float(n.mean()), 4), null_p95=round(float(np.percentile(n, 95)), 4),
                      null_max=round(float(n.max()), 4), p=round(float((1 + (n >= obs[k]).sum()) / (nperm + 1)), 4))
    ls, cs, T = contingency(y, c)
    v, em = verdicts(ls, cs, T)
    return dict(metrics=res, layers=ls, clusters=[str(x) for x in cs], contingency=T.tolist(), verdicts=v, emergent_clusters=em,
                n=len(y), n_perm=nperm)


def md_compare(title, R):
    L = [f'### {title}', '', '| metric | observed | null mean | null 95th pct | null max | permutation p |', '|---|---|---|---|---|---|']
    for k, m in R['metrics'].items():
        L.append(f"| {k} | {m['obs']} | {m['null_mean']} | {m['null_p95']} | {m['null_max']} | {m['p']} |")
    L += ['', f"Contingency (rows = PAS primary layer, columns = cluster), n = {R['n']}:", '',
          '| layer | ' + ' | '.join(R['clusters']) + ' | n |', '|---|' + '---|' * (len(R['clusters']) + 1)]
    for l, row in zip(R['layers'], R['contingency']):
        L.append(f'| {l} | ' + ' | '.join(map(str, row)) + f' | {sum(row)} |')
    L += ['', '| layer | n | verdict | main cluster | share of layer in it | layer share of cluster | max lift |', '|---|---|---|---|---|---|---|']
    for l, v in R['verdicts'].items():
        L.append(f"| {l} | {v['n']} | {v['verdict']} | {v['main_topic']} | {v['p_main']} | {v['q_main']} | {v['max_lift']} |")
    L += ['', 'Emergent clusters (no layer has >=50% of them and none has >=50% of its own members there): ' + (', '.join(R['emergent_clusters']) or 'none'), '']
    return L


def query_terms():
    """Every word that appears in a search block string of prisma/search.py or round12/search/search_r12.py."""
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
    words = set()
    for p in (os.path.join(root, 'prisma', 'search.py'), os.path.join(root, 'round12', 'search', 'search_r12.py')):
        if os.path.exists(p):
            for lit in re.findall(r"'([^'\n]*[|(][^'\n]*)'", open(p, encoding='utf-8').read()):
                lit = re.sub(r'\b(ti|abs|all|AND|OR|ANDNOT)\b', ' ', lit)
                words |= {w.lower() for w in re.findall(r'[A-Za-z][A-Za-z\-]{2,}', lit)}
    return words


def run(ids, texts, labels, k=None, out_prefix='unsupervised', outdir='.'):
    vec = TfidfVectorizer(stop_words=sorted(ENGLISH_STOP_WORDS | GENERIC), ngram_range=(1, 2), min_df=4, max_df=0.5, sublinear_tf=True,
                          token_pattern=r'(?u)\b[a-zA-Z][a-zA-Z\-]{2,}\b')
    X = vec.fit_transform(texts)
    terms = np.array(vec.get_feature_names_out())
    keep = [i for i, t in enumerate(terms) if not (set(t.split()) & GENERIC)]  # drop bigrams that contain a generic word
    X, terms = X[:, keep], terms[keep]
    sel = []
    for kk in KS:
        runs = [nmf_fit(X, kk, s) for s in range(NRESTART)]
        sel.append(dict(k=kk, stability=round(stability([m.components_ for m, _ in runs]), 4),
                        recon_err_mean=round(float(np.mean([m.reconstruction_err_ for m, _ in runs])), 4),
                        recon_err_min=round(float(min(m.reconstruction_err_ for m, _ in runs)), 4)))
    kc = k or max(sel, key=lambda r: (r['stability'], -r['k']))['k']
    runs = [nmf_fit(X, kc, s) for s in range(NRESTART)]
    m, W = min(runs, key=lambda r: r[0].reconstruction_err_)
    nmf_c = W.argmax(1)
    nc = min(100, X.shape[1] - 1, X.shape[0] - 1)
    Z = normalize(TruncatedSVD(nc, random_state=0).fit_transform(X))
    agg_c = AgglomerativeClustering(n_clusters=kc, linkage='ward').fit_predict(Z)
    topics = []
    for t in range(kc):
        mem = [i for i in range(len(ids)) if nmf_c[i] == t]
        topics.append(dict(topic=t, size=len(mem), top_terms=terms[np.argsort(-m.components_[t])[:12]].tolist(),
                           layers=dict(collections.Counter(labels.get(ids[i], '?') for i in mem).most_common()), members=[ids[i] for i in mem]))
    lab = [i for i, x in enumerate(ids) if x in labels]
    y = [labels[ids[i]] for i in lab]
    res = dict(n_docs=len(ids), n_features=int(X.shape[1]), generic_removed=sorted(GENERIC), k_selection=sel, k_chosen=kc,
               selection_rule='max mean pairwise cosine of Hungarian-matched topic-term matrices over 10 restarts; ties -> smaller k',
               nmf=compare(y, [f'T{nmf_c[i]}' for i in lab]), agglomerative=compare(y, [f'C{agg_c[i]}' for i in lab]),
               nmf_vs_agglomerative_NMI=round(float(nmi(nmf_c, agg_c)), 4), topics=topics,
               assignments={ids[i]: dict(nmf=int(nmf_c[i]), agg=int(agg_c[i])) for i in range(len(ids))})
    json.dump(res, open(os.path.join(outdir, out_prefix + '_results.json'), 'w', encoding='utf-8'), indent=1)
    L = [f'# Unsupervised layer-blind structure ({out_prefix})', '',
         f'{len(ids)} studies, {X.shape[1]} TF-IDF features (unigrams and bigrams, min_df 4, max_df 0.5, English stop words plus generic words: '
         f'{", ".join(sorted(GENERIC))}). No layer name or label enters the features or seeds; labels appear only in the comparison sections.', '',
         '## Choice of k', '', 'Rule fixed in advance: highest mean pairwise cosine similarity of Hungarian-matched topic-term matrices over 10 NMF restarts '
         '(k = 6..16); ties go to the smaller k.', '', '| k | stability | mean recon. error | min recon. error |', '|---|---|---|---|']
    L += [f"| {r['k']} | {r['stability']} | {r['recon_err_mean']} | {r['recon_err_min']} |" for r in sel]
    L += ['', f'Chosen k = {kc}' + (' (fixed by --k)' if k else '') + '.', '', '## Topics (NMF, dominant-topic assignment)', '']
    for t in topics:
        L += [f"**T{t['topic']}** (n={t['size']}): {', '.join(t['top_terms'])}", f"PAS layers of members: {t['layers']}", '']
    L += ['## Comparison with PAS primary layers (done after clustering)', '']
    L += md_compare(f'NMF topics (k={kc})', res['nmf']) + md_compare(f'Agglomerative on LSA-{nc} (Ward, k={kc})', res['agglomerative'])
    L += [f"NMF vs agglomerative partition NMI = {res['nmf_vs_agglomerative_NMI']} (method-independence check, no labels).", '']
    open(os.path.join(outdir, out_prefix + '_report.md'), 'w', encoding='utf-8').write('\n'.join(L))
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--labels', required=True)
    ap.add_argument('--id-col', default='id')
    ap.add_argument('--label-col', default='primary_layer')
    ap.add_argument('--k', type=int)
    ap.add_argument('--out-prefix', default='unsupervised')
    ap.add_argument('--outdir', default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument('--drop-query-terms', action='store_true', help='also remove every word of the search query blocks (original + revised) from the vocabulary')
    a = ap.parse_args()
    if a.drop_query_terms:
        GENERIC |= query_terms()
    ids, texts = read_blocks(a.input)
    r = run(ids, texts, read_labels(a.labels, a.id_col, a.label_col), a.k, a.out_prefix, a.outdir)
    print('k', r['k_chosen'], {k: v['obs'] for k, v in r['nmf']['metrics'].items()}, {k: v['obs'] for k, v in r['agglomerative']['metrics'].items()})
