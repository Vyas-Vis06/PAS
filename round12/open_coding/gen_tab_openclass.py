"""-> content/gen_tab_openclass.md: layer recovery in the three open-ended classifications (Section 4.1)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, '..', '..', 'content')
A = [('NMF topics', 'unsupervised_results.json'), ('NMF, query words removed', 'unsupervised_noquery_results.json'),
     ('Blind open coding', 'open_llm_results.json')]
R = [json.load(open(os.path.join(H, f), encoding='utf-8')) for _, f in A]
R = [r.get('nmf', r) for r in R]
NAME = dict(EV='Evaluation', EX='Execution', GV='Governance', IN='Infrastructure', KN='Knowledge', ME='Memory',
            OB='Observability', OR='Orchestration', PL='Planning', TO='Tools')
L = ['::table tab:openclass | Recovery of the PAS layers by three classifications that never saw the layer names, on the 299 primary studies included before this version (the five added since are not in it)'
     '. Each cell gives the verdict and the share of the layer\'s studies that fall in its main cluster. Recovered: one cluster is dominated by '
     'the layer; split: the layer is spread over two or more clusters; merged: it shares its cluster with other layers. Interaction has no primary '
     'study in the core. Last rows: agreement with the layer labels and the mean of 1,000 shuffled-label permutations',
     'Layer | ' + ' | '.join(a for a, _ in A)]
for k in sorted(NAME, key=NAME.get):
    L.append(f'{NAME[k]} ({R[0]["verdicts"][k]["n"]}) | ' + ' | '.join(f'{r["verdicts"][k]["verdict"]}, {r["verdicts"][k]["p_main"]:.2f}' for r in R))
L.append('Clusters or categories | ' + ' | '.join(str(len(r['clusters'])) for r in R))
for m in ('NMI', 'ARI'):
    L.append(f'{m} (null mean) | ' + ' | '.join(f'{r["metrics"][m]["obs"]:.2f} ({r["metrics"][m]["null_mean"]:.2f})' for r in R))
L.append('::end')
open(os.path.join(C, 'gen_tab_openclass.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
