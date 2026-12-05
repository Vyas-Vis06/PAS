"""Robustness of two automated steps of the selection (reviewer round 7).

1. Citation floor: what it removed, by year band and layer query; which included studies of the other-methods arm
   it would have removed; and an audit sample of below-floor records screened on title and abstract.
2. IC4 lexical rule of the full-text stage: sensitivity to its window and threshold, and a precision sample of
   auto-included reports whose evidence snippets are read.

    python floor_ic4_audit.py           write the two audit samples (only if they do not exist yet) and the stats
    python floor_ic4_audit.py --score   also read the filled samples and write audit_result.json
Decisions in the samples were made with the LLM-assisted procedure of the main screening (Section 2.3) and are
stored with a one-line note each.
"""
import csv, json, math, os, random, re, sys, collections
import fulltext_assess as FA

HERE = os.path.dirname(os.path.abspath(__file__))
U = json.load(open(os.path.join(HERE, 'records_unique.json'), encoding='utf-8'))
INC = json.load(open(os.path.join(HERE, 'included_full.json'), encoding='utf-8'))
# the rule as it was applied, before this audit corrected two of its decisions (fulltext_manual.tsv, round 7)
FT = {r['key']: r for r in csv.DictReader(open(os.path.join(HERE, 'fulltext_decisions_round6.tsv'), encoding='utf-8'), delimiter='\t')}
FLOOR_S, IC4_S = os.path.join(HERE, 'audit_floor_sample.tsv'), os.path.join(HERE, 'audit_ic4_sample.tsv')
N_FLOOR, N_IC4, SEED = 150, 40, 20261016


def floor(y):
    return 100 if 2022 <= y <= 2024 else 40 if 2025 <= y <= 2026 else None


def year(r):
    s = r.get('s2') or {}
    return s.get('year') or (r.get('arxiv') or {}).get('year')


def wilson(k, n, z=1.96):
    if not n:
        return (0.0, 0.0)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, c - h), min(1.0, c + h))


# ---------------------------------------------------------------- 1. citation floor
below = [r for r in U if (r.get('auto') or '').startswith('below citation floor')]
band = lambda y: '2022-2024' if y and y <= 2024 else '2025-2026'
stats = dict(unique=len(U), below=len(below), kept=sum(1 for r in U if r.get('auto') == 'passed'))
stats['by_band'] = {b: dict(records=sum(1 for r in U if year(r) and band(year(r)) == b),
                            below=sum(1 for r in below if band(year(r)) == b)) for b in ('2022-2024', '2025-2026')}
layer_of = lambda r: {fb.split(':')[1] for fb in r['found_by']}
stats['by_layer'] = {L: dict(records=sum(1 for r in U if L in layer_of(r)), below=sum(1 for r in below if L in layer_of(r)))
                     for L in sorted({l for r in U for l in layer_of(r)})}
cites = sorted((r.get('s2') or {}).get('citationCount') or 0 for r in below)
stats['below_cites'] = dict(zero=sum(1 for c in cites if c == 0), median=cites[len(cites) // 2],
                            within_half_of_floor=sum(1 for r in below if ((r.get('s2') or {}).get('citationCount') or 0) >= floor(year(r)) / 2))

ax_below = {(r.get('arxiv') or {}).get('arxiv'): r for r in below if r.get('arxiv')}
NOW = {r['key']: r['decision'] for r in csv.DictReader(open(os.path.join(HERE, 'fulltext_decisions.tsv'), encoding='utf-8'), delimiter='	')}
om = [x for x in INC if x['arm'] == 'OM' and x['type'] != 'P' and NOW.get(x['key']) == 'INC']   # included after the full-text stage
rows = []
for x in om:
    y = 2000 + int(x['arxiv'][:2]) if x.get('arxiv') and re.match(r'\d{4}\.', x['arxiv']) else None
    if y is None:
        m = re.findall(r'\b(19\d\d|20[0-2]\d)\b', x['reftext'])
        y = int(m[-1]) if m else None
    status = ('before 2022 (outside the search window)' if y and y < 2022 else
              'below the floor' if y and floor(y) and (x['cites'] or 0) < floor(y) else 'above the floor')
    rows.append((x['key'], y, x['cites'], status, x['arxiv'] in ax_below))
stats['other_methods'] = dict(primary=len(om), by_status=dict(collections.Counter(r[3] for r in rows)),
                              found_by_search_but_removed_by_floor=sorted(r[0] for r in rows if r[4]))

if not os.path.exists(FLOOR_S):
    rnd = random.Random(SEED)
    smp = rnd.sample(below, N_FLOOR)
    with open(FLOOR_S, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['id', 'year', 'cites', 'layer_queries', 'title', 'abstract', 'decision', 'reason', 'note'])
        for r in smp:
            s = r.get('s2') or {}
            a = r.get('arxiv') or {}
            w.writerow([a.get('arxiv') or s.get('paperId'), year(r), s.get('citationCount') or 0, ' '.join(sorted(layer_of(r))),
                        ' '.join((r.get('title') or s.get('title') or a.get('title') or '').split()),
                        ' '.join((r.get('abstract') or s.get('abstract') or a.get('abstract') or '').split()), '', '', ''])


# ---------------------------------------------------------------- 2. IC4 lexical rule
def hits(part, prop, win):
    return sum(1 for m in re.finditer(FA.VOCAB[prop], part, re.I) if re.search(r'\d', part[max(0, m.start() - win):m.end() + win]))


auto = [x for x in INC if FT.get(x['key'], {}).get('reason', '').startswith('IC4 evidence')]
review = [x for x in INC if FT.get(x['key'], {}).get('reason', '').startswith('manual check') and x['type'] != 'P']
parts = {}
for x in auto + review:
    t = FA.load(x['key'])
    if t:
        parts[x['key']] = FA.experimental_part(t)[0]
grid = {}
for win in (60, 120, 240):
    for mh in (1, 3, 5):
        ok = lambda x: any(hits(parts[x['key']], p, win) >= mh for p in (x['props'] or '').split(',') if p and p != 'CIT')
        grid[f'{win}/{mh}'] = dict(auto_still_pass=sum(1 for x in auto if x['key'] in parts and ok(x)),
                                   manual_would_pass=sum(1 for x in review if x['key'] in parts and ok(x)))
stats['ic4'] = dict(auto_included=len(auto), manual=len(review), grid=grid)

if not os.path.exists(IC4_S):
    rnd = random.Random(SEED + 1)
    with open(IC4_S, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['key', 'props', 'title', 'snippets', 'measured', 'note'])
        for x in rnd.sample([x for x in auto if x['key'] in parts], N_IC4):
            sn = []
            for p in (x['props'] or '').split(','):
                if p and p != 'CIT':
                    h, s = FA.evidence(parts[x['key']], p)
                    if h >= FA.MIN_HITS:
                        sn += [f'[{p}] ' + z for z in s]
            title = x['reftext'].split('"')[1] if '"' in x['reftext'] else x['short']
            w.writerow([x['key'], x['props'], title, ' || '.join(sn), '', ''])

# ---------------------------------------------------------------- scoring
if '--score' in sys.argv:
    fs = list(csv.DictReader(open(FLOOR_S, encoding='utf-8'), delimiter='\t'))
    assert all(r['decision'] in ('INC', 'EXC') for r in fs), 'floor sample not fully screened'
    k = sum(r['decision'] == 'INC' for r in fs)
    lo, hi = wilson(k, len(fs))
    stats['floor_audit'] = dict(n=len(fs), eligible=k, share=k / len(fs), ci95=[lo, hi],
                                projected=[round(lo * len(below)), round(k / len(fs) * len(below)), round(hi * len(below))],
                                by_band={b: dict(n=sum(1 for r in fs if band(int(r['year'])) == b),
                                                 eligible=sum(1 for r in fs if band(int(r['year'])) == b and r['decision'] == 'INC'))
                                         for b in ('2022-2024', '2025-2026')},
                                reasons=dict(collections.Counter(r['reason'] for r in fs if r['decision'] == 'EXC')),
                                by_type=dict(collections.Counter(r['type'] for r in fs if r['decision'] == 'INC')),
                                by_property=dict(collections.Counter(r['property'] for r in fs if r['decision'] == 'INC')),
                                borderline_inc=sum(1 for r in fs if r['decision'] == 'INC' and 'borderline' in r['note']),
                                borderline_exc=sum(1 for r in fs if r['decision'] == 'EXC' and 'borderline' in r['note']))
    ic = list(csv.DictReader(open(IC4_S, encoding='utf-8'), delimiter='\t'))
    assert all(r['measured'] in ('yes', 'no') for r in ic), 'IC4 sample not fully read'
    k = sum(r['measured'] == 'yes' for r in ic)
    stats['ic4_precision'] = dict(n=len(ic), measured=k, precision=k / len(ic), ci95=list(wilson(k, len(ic))),
                                  not_measured=[r['key'] for r in ic if r['measured'] == 'no'])
    # census: every automatic inclusion outside the sample was then read as well (audit_ic4_census.tsv)
    cen = list(csv.DictReader(open(os.path.join(HERE, 'audit_ic4_census.tsv'), encoding='utf-8'), delimiter='	'))
    fails = [r['key'] for r in cen if r['measured'] == 'no'] + stats['ic4_precision']['not_measured']
    stats['ic4_census'] = dict(read=len(cen) + len(ic), failed=len(fails), failed_keys=fails,
                               borderline=sum('borderline' in r['note'] for r in cen))
    json.dump(stats, open(os.path.join(HERE, 'audit_result.json'), 'w', encoding='utf-8'), indent=1)
print(json.dumps({k: v for k, v in stats.items()}, indent=1)[:4000])
