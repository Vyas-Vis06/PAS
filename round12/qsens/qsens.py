"""Quality-sensitivity re-analysis of the principal findings (reviewer 1, point 8).

Recomputes the counts of prisma/synthesize.py (the 'cnt' block of main() and the metric
vocabulary loop) on four subsets of the included records, and tests each principal finding
in each subset. Reads prisma/included.csv and prisma/counts.json only. synthesize.py is
imported for its label dictionaries (LAYER, TYPE, MOD, PROP) and is not modified.

Subsets
  a   all 309 included records (the set counts.json is computed on; asserted to reproduce it)
  a0  control: the 304 primary studies, specifications dropped (isolates the effect of dropping the 5 specs)
  b   peer-reviewed only: primary studies with Q1 == 1
  c   quality total QA >= 4 (of 5): primary studies
  d   peer-reviewed AND QA >= 4
  Without Q3 (editor point 4, round 13), two cuts, both fixed by rule before looking at the findings:
  c3w Q1+Q2+Q4+Q5 >= 3 of 4: at most one point short of the maximum, the rule of c (>= 4 of 5); d3w = peer-reviewed AND c3w
  c3  Q1+Q2+Q4+Q5 >= 3.5 of 4: the smallest attainable total (steps of 0.5) at or above 80% of 4, the share of 4 of 5; d3 likewise
  Table columns: a, b, c, d, c' (= c3w), c'' (= c3); d3w and d3 are reported in the text.
  c45 Q3 kept, same strictness as c3: QA >= 4.5 of 5 (tests whether c3's changes come from the cut or from dropping Q3).
Specifications carry no Q1-Q5 scores (AACODS only), so they are not in b, c or d.

Run: python qsens.py   (writes qsens.json and gen_tab_qsens.md in this folder)
"""
import collections, csv, json, os, sys

QS = os.path.dirname(os.path.abspath(__file__))
PRISMA = os.path.abspath(os.path.join(QS, '..', '..', 'prisma'))
sys.path.insert(0, PRISMA)
from synthesize import LAYER, TYPE, MOD, PROP  # noqa: E402  (labels only; main() is not run)

LAYERS10 = ['Governance', 'Evaluation', 'Memory', 'Tools', 'Planning', 'Knowledge', 'Orchestration',
            'Infrastructure', 'Execution', 'Observability']   # order as stated in c13b RQ1
FUNCTIONAL = ['Planning', 'Memory', 'Knowledge', 'Tools', 'Orchestration', 'Execution', 'Infrastructure', 'Interaction']
PRODUCTION = ['Cost', 'Latency', 'Throughput', 'Reliability', 'Security', 'Privacy', 'Safety', 'Observability',
              'Interoperability', 'Memory integrity', 'Evaluation validity']
METRIC_TERMS = (('success', 'success rate'), ('accuracy', 'accuracy'), ('attack success', 'attack success rate'),
                ('pass', 'pass@k / pass^k'), ('f1', 'F1'), ('cost', 'cost'), ('token', 'tokens'), ('latency', 'latency'),
                ('throughput', 'throughput'), ('utility', 'utility'), ('resolve', 'resolve rate'), ('progress', 'progress rate'))


def load_rows():
    rows = list(csv.DictReader(open(os.path.join(PRISMA, 'included.csv'), encoding='utf-8')))
    for r in rows:
        for q in ('Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'QA'):
            r[q] = float(r[q]) if r[q] not in ('', None) else None
        r['year'] = int(r['year']) if r['year'] else None
    return rows


def stats(rows):
    """Same expressions as synthesize.py main() 'cnt' block, applied to a list of included records."""
    prim = [i for i in rows if i['type'] != 'P']
    S = {}
    S['total'] = len(rows)
    S['n_primary'] = len(prim)
    S['specs'] = sum(i['type'] == 'P' for i in rows)
    S['primary_layer'] = dict(collections.Counter(LAYER[i['layers'].split(',')[0]] for i in rows))
    S['any_layer'] = dict(collections.Counter(LAYER[c] for i in rows for c in i['layers'].split(',')))
    S['type'] = dict(collections.Counter(TYPE[i['type']] for i in rows))
    S['modality'] = dict(collections.Counter(MOD[i['modality']] for i in rows))
    S['props'] = dict(collections.Counter(PROP[p] for i in rows for p in i['props'].split(',') if p))
    S['gov_props'] = dict(collections.Counter(PROP[p] for i in rows if i['layers'].split(',')[0] == 'GV'
                                              for p in i['props'].split(',') if p))
    S['peer_reviewed'] = sum(i['Q1'] == 1 for i in prim)
    S['workshop'] = sum(i['Q1'] == 0.5 for i in prim)
    S['preprint'] = sum(i['Q1'] == 0 for i in prim)
    S['q_mean'] = {q: round(sum(float(i[q]) for i in prim) / len(prim), 2) for q in ('Q1', 'Q2', 'Q3', 'Q4', 'Q5')}
    S['qa_mean'] = round(sum(i['QA'] for i in prim) / len(prim), 2)
    S['reports_cost'] = sum('COST' in i['props'] for i in rows)
    S['bench_cost'] = sum(i['type'] == 'B' and 'COST' in i['props'] for i in rows)
    S['n_bench'] = sum(i['type'] == 'B' for i in rows)
    S['gov_recent'] = sum(i['layers'].split(',')[0] == 'GV' and (i['year'] or 0) >= 2025 for i in rows)
    S['mem_recent'] = sum(i['layers'].split(',')[0] == 'ME' and (i['year'] or 0) >= 2025 for i in rows)
    S['reliability_props'] = sum('REL' in i['props'] for i in rows)
    # metric vocabulary: identical matching rule to synthesize.py (ASR is not task success)
    mv = collections.Counter()
    for i in rows:
        m = (i['bench_metric'] or '').split(';')[-1].lower()
        for term, lab in METRIC_TERMS:
            if term in m.replace('attack success', 'asr' if term == 'success' else 'attack success'):
                mv[lab] += 1
    S['metrics'] = dict(mv.most_common())
    S['metric_passk'] = mv.get('pass@k / pass^k', 0)
    # diagnostic (not in counts.json): rows whose metric literally says pass^k
    S['pass_hat_k_literal'] = sum('pass^' in ((i['bench_metric'] or '').split(';')[-1].lower()) for i in rows)
    return S


KEYS_CHECK = ['total', 'n_primary', 'specs', 'primary_layer', 'any_layer', 'type', 'modality', 'props', 'gov_props',
              'peer_reviewed', 'workshop', 'preprint', 'q_mean', 'qa_mean', 'reports_cost', 'bench_cost', 'n_bench',
              'gov_recent', 'mem_recent', 'reliability_props', 'metrics', 'metric_passk']


def check_reproduces_counts(S):
    ref = json.load(open(os.path.join(PRISMA, 'counts.json'), encoding='utf-8'))
    bad = [k for k in KEYS_CHECK if S[k] != ref[k]]
    assert not bad, f'subset a does not reproduce counts.json: {bad}'
    return KEYS_CHECK


def ranked(d, exclude=()):
    return [k for k, v in sorted(d.items(), key=lambda kv: (-kv[1], kv[0])) if k not in exclude and v > 0]


# ---- principal findings: each returns (holds, short detail) for one subset's statistics
def f01_layer_order(S):
    pl = [S['primary_layer'].get(n, 0) for n in LAYERS10]
    broken = [f'{LAYERS10[k]} {pl[k]} < {LAYERS10[k + 1]} {pl[k + 1]}' for k in range(9) if pl[k] < pl[k + 1]]  # ties hold
    return (not broken), ', '.join(str(x) for x in pl) + (f'; broken: {"; ".join(broken)}' if broken else '')


def f02_ten_layers(S):
    n = sum(S['primary_layer'].get(n, 0) > 0 for n in LAYERS10)
    return n == 10 and S['primary_layer'].get('Interaction', 0) == 0, f'{n} of 11 layers are a primary layer; Interaction {S["primary_layer"].get("Interaction", 0)}'


def f03_observability_thinnest(S):
    pl = {n: S['primary_layer'].get(n, 0) for n in LAYERS10}
    m = min(pl.values())
    return pl['Observability'] == m, f'Observability {pl["Observability"]}, minimum over the 10 layers {m}'


def f04_method_over_system(S):
    t = S['type']
    return t.get('Method', 0) > t.get('System', 0), f'Method {t.get("Method", 0)}, System {t.get("System", 0)}'


def f05_cost_top_property(S):
    r = ranked(S['props'], exclude=('Foundational',))
    return bool(r) and r[0] == 'Cost', 'top: ' + ', '.join(f'{k} {S["props"][k]}' for k in r[:4])


def f06_named_four_are_top(S):
    r = ranked(S['props'], exclude=('Foundational',))
    return r[:4] == ['Cost', 'Memory integrity', 'Latency', 'Throughput'], 'top: ' + ', '.join(f'{k} {S["props"][k]}' for k in r[:5])


def f07_metric_order(S):
    r = ranked(S['metrics'])
    return r[:3] == ['accuracy', 'attack success rate', 'success rate'], ', '.join(f'{k} {S["metrics"][k]}' for k in r[:4])


def f08_text_then_code(S):
    r = ranked(S['modality'])
    return r[:2] == ['Text', 'Code'], ', '.join(f'{k} {S["modality"][k]}' for k in r[:3])


def f09_bench_cost_minority(S):
    share = S['bench_cost'] / S['n_bench'] if S['n_bench'] else 0
    return share < 0.5, f'{S["bench_cost"]} of {S["n_bench"]} benchmarks report cost ({share:.0%})'


def f10_passk_rare(S):
    share = S['pass_hat_k_literal'] / S['total']
    return share <= 0.05, f'literal pass^k {S["pass_hat_k_literal"]} of {S["total"]} ({share:.1%}); pass-type label {S["metric_passk"]}'


def f11_governance_largest(S):
    pl = S['primary_layer']
    return pl.get('Governance', 0) == max(pl.values()), f'Governance {pl.get("Governance", 0)}, next {max(v for k, v in pl.items() if k != "Governance")}'


def f12_gov_security_safety_privacy(S):
    r = ranked(S['gov_props'], exclude=('Foundational',))  # citation route is not a production property
    return r[:3] == ['Security', 'Safety', 'Privacy'], ', '.join(f'{k} {S["gov_props"][k]}' for k in r[:4])


def f13_gov_recent_majority(S):
    g = S['primary_layer'].get('Governance', 0)
    return g > 0 and S['gov_recent'] / g > 0.5, f'{S["gov_recent"]} of {g} governance-primary from 2025-26'


def f14_memory_top_functional(S):
    pl = {n: S['primary_layer'].get(n, 0) for n in FUNCTIONAL}
    top = max(pl, key=lambda k: pl[k])
    others = sorted(((v, k) for k, v in pl.items() if k != 'Memory'), reverse=True)
    return pl['Memory'] > max(v for k, v in pl.items() if k != 'Memory'), f'Memory {pl["Memory"]}, next {others[0][1]} {others[0][0]}'


def f15_reliability_thinnest_property(S):
    p = {n: S['props'].get(n, 0) for n in PRODUCTION}
    m = min(p, key=lambda k: p[k])
    return p['Reliability'] == min(p.values()), f'Reliability {p["Reliability"]}; smallest property {m} {p[m]}'


def f16_q4_weakest(S):
    q = S['q_mean']
    return q['Q4'] == min(q.values()), 'means ' + ', '.join(f'{k} {v}' for k, v in q.items())


FINDINGS = [
    ('F01', 'c13b RQ1', 'Governance 88, evaluation 47, memory 32 ... observability 9 (descending order as listed, ties allowed)', f01_layer_order),
    ('F02', 'c13b RQ1', 'Ten of the eleven layers are the primary layer of at least one included study; interaction is none', f02_ten_layers),
    ('F03', 'c13b RQ4; c14 l.69', 'Observability is the least studied layer (primary layer of 9 studies)', f03_observability_thinnest),
    ('F04', 'c13b RQ2', 'Method studies outnumber system studies', f04_method_over_system),
    ('F05', 'c13b RQ2', 'Cost is the production property most often targeted (69 studies, Foundational excluded)', f05_cost_top_property),
    ('F06', 'c13b RQ2', 'Cost, then memory integrity, latency and throughput: these four are the most frequent properties', f06_named_four_are_top),
    ('F07', 'c13b RQ3', 'Accuracy and attack success rate dominate, then task success rate', f07_metric_order),
    ('F08', 'c13b RQ3', 'Text is the modality of most studies, then code', f08_text_then_code),
    ('F09', 'c13b RQ3; c14 l.73', 'Only a minority of benchmarks report cost', f09_bench_cost_minority),
    ('F10', 'c13b RQ3; c14 l.73', 'pass^k is rare (literal pass^k; an earlier text gave 8, which was the pass-type label)', f10_passk_rare),
    ('F11', 'c13b RQ5; c14 l.61', 'Governance is the largest area (primary layer of most studies)', f11_governance_largest),
    ('F12', 'c13b RQ5', 'Among governance-primary studies, security, then safety, then privacy', f12_gov_security_safety_privacy),
    ('F13', 'c13b RQ5; c14 l.61', 'Most governance-primary studies date from 2025-2026', f13_gov_recent_majority),
    ('F14', 'c14 l.53', 'Memory is the functional layer with the most included studies', f14_memory_top_functional),
    ('F15', 'c14 conclusion', 'Reliability (11 studies) is the thinnest part of the evidence', f15_reliability_thinnest_property),
    ('F16', 'c13b RQ6', 'Code or data release (Q4) is the weakest quality item', f16_q4_weakest),
]


def main():
    rows = load_rows()
    prim = [i for i in rows if i['type'] != 'P']
    subsets = collections.OrderedDict([
        ('a', ('All included records (counts.json basis)', rows)),
        ('a0', ('Control: all primary studies, specifications dropped', prim)),
        ('b', ('Peer-reviewed only (Q1 = 1)', [i for i in prim if i['Q1'] == 1])),
        ('c', ('Quality total >= 4 of 5', [i for i in prim if i['QA'] >= 4])),
        ('d', ('Peer-reviewed and quality >= 4', [i for i in prim if i['Q1'] == 1 and i['QA'] >= 4])),
        ('c3', ('Quality without Q3 >= 3.5 of 4', [i for i in prim if i['QA'] - i['Q3'] >= 3.5])),
        ('d3', ('Peer-reviewed and quality without Q3 >= 3.5', [i for i in prim if i['Q1'] == 1 and i['QA'] - i['Q3'] >= 3.5])),
        ('c3w', ('Quality without Q3 >= 3 of 4', [i for i in prim if i['QA'] - i['Q3'] >= 3])),
        ('d3w', ('Peer-reviewed and quality without Q3 >= 3', [i for i in prim if i['Q1'] == 1 and i['QA'] - i['Q3'] >= 3])),
        ('c45', ('Quality total >= 4.5 of 5 (Q3 kept)', [i for i in prim if i['QA'] >= 4.5])),
    ])
    ST = {k: stats(v) for k, (_, v) in subsets.items()}
    checked = check_reproduces_counts(ST['a'])
    print('subset a reproduces counts.json on:', len(checked), 'keys')

    res = []
    for fid, src, sentence, fn in FINDINGS:
        per = {k: dict(zip(('holds', 'detail'), fn(ST[k]))) for k in subsets}
        base = per['a']['holds']
        changes = [k for k in subsets if per[k]['holds'] != base]
        res.append(dict(id=fid, source=src, sentence=sentence, baseline_holds=base, per_subset=per, changes_vs_a=changes))
        print(fid, ' '.join(f'{k}:{"Y" if per[k]["holds"] else "N"}' for k in subsets), '| changes:', changes or 'none')

    out = dict(
        subsets={k: dict(label=lab, n_records=len(v), n_primary=sum(i['type'] != 'P' for i in v)) for k, (lab, v) in subsets.items()},
        counts_reproduced_by_a=checked,
        stats=ST,
        findings=res,
    )
    json.dump(out, open(os.path.join(QS, 'qsens.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    # ---- table in the style of content/gen_tab_*.md
    cols = ['a', 'b', 'c', 'd', 'c3w', 'c3']
    tag = dict(a='a', b='b', c='c', d='d', c3w="c'", c3="c''")
    hdr = 'Finding | ' + ' | '.join(f'({tag[k]}) {subsets[k][0]}' for k in cols)
    lines = ['Subset size | ' + ' | '.join(f'{ST[k]["n_primary"]} primary' + (f' + {ST[k]["specs"]} specs' if ST[k]['specs'] else '')
                                        for k in cols)]
    for r in res:
        cells = []
        for k in cols:
            p = r['per_subset'][k]
            mark = 'holds' if p['holds'] else 'does not hold'
            cells.append(f'{mark}: {p["detail"]}')
        lines.append(f'{r["id"]} {r["sentence"]} | ' + ' | '.join(cells))
    cap = ('Principal findings re-tested on six subsets of the included studies: (a) all included records, the basis of '
           'Table {tab:layersummary}; (b) peer-reviewed only; (c) quality total of 4 or more out of 5; (d) both; (c\') and (c\'\') leave out Q3 (baselines '
           'or ablations), the item with low agreement: total of Q1, Q2, Q4 and Q5 of at least 3 out of 4 (c\', at most one point short '
           'of the maximum, the rule of (c)) or at least 3.5 out of 4 (c\'\', the same share of the maximum as 4 of 5). '
           'Specifications have no Q1 to Q5 scores and are excluded from (b) to (c\'\'). Each cell states whether the finding holds in that subset and the '
           'counts that decide it.')
    body = f'::table tab:qsens | {cap}\n' + hdr + '\n' + '\n'.join(lines) + '\n::end\n'
    for d_ in (QS, os.path.join(QS, '..', '..', 'content')):
        os.makedirs(d_, exist_ok=True)
        open(os.path.join(d_, 'gen_tab_qsens.md'), 'w', encoding='utf-8').write(body)
    print('wrote', os.path.join(QS, 'qsens.json'), 'and gen_tab_qsens.md')


if __name__ == '__main__':
    main()
