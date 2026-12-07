"""Recall of a search on the gold set. python recall.py            -> recall_original.json (records_unique.json, 6 Oct 2026)
                                          python recall.py --r12      -> recall_r12.json (original UNION new records_r12.json); also reports r12-new-only"""
import csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(HERE, '..'); PR = os.path.join(S, '..', '..', 'prisma')
norm = lambda t: re.sub(r'[^a-z0-9]', '', (t or '').lower())
dec = {r['record']: r for r in csv.DictReader(open(os.path.join(HERE, 'gold_decisions.csv'), encoding='utf-8'))}
cands = {x['gid']: x for x in json.load(open(os.path.join(HERE, 'gold_candidates.json'), encoding='utf-8'))}
gold = [x for g, x in cands.items() if dec[g]['decision'] == 'include']

def keyset(r):
    ext = r.get('externalIds') or {}
    ks = {('ax', r.get('arxiv') if r.get('src') == 'arxiv' else ext.get('ArXiv')), ('doi', (ext.get('DOI') or '').lower() or None), ('t', norm(r.get('title'))), ('p', r.get('paperId'))}
    return {k for k in ks if k[1]}

def load(path):  # -> list of (keys, passed_floor)
    if not os.path.exists(path) and path.endswith('records_r12.json'):
        return load_ids(os.path.join(os.path.dirname(path), 'records_r12_ids.tsv'))
    out = []
    for w in json.load(open(path, encoding='utf-8')):
        ks = set()
        for r in (w.get('s2'), w.get('arxiv')):
            if r: ks |= keyset(r)
        ks.add(('t', norm(w.get('title'))))
        out.append((ks, w.get('auto') == 'passed'))
    return out

def load_ids(path):  # same keys from the identifier table of the replication package
    out = []
    for r in csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'):
        ks = {('ax', r['arxiv'] or None), ('doi', r['doi'].lower() or None), ('p', r['s2_paperId'] or None)}
        ks |= {('t', norm(r[c])) for c in ('title', 's2_title', 'arxiv_title') if r.get(c)}
        out.append(({k for k in ks if k[1]}, r['floor_status'] == 'passed'))
    return out


def gkeys(x):
    ext = x.get('externalIds') or {}
    return {k for k in [('ax', ext.get('ArXiv')), ('doi', (ext.get('DOI') or '').lower() or None), ('t', norm(x['title'])), ('p', x['paperId'])] if k[1]}

def recall(sets):
    idx_all, idx_pass = {}, {}
    for ks, ok in sets:
        for k in ks:
            idx_all[k] = 1
            if ok: idx_pass[k] = 1
    rows = [(x, bool(gkeys(x) & idx_all.keys()), bool(gkeys(x) & idx_pass.keys())) for x in gold]
    def stat(sel):
        n = len(sel); a = sum(r[1] for r in sel); b = sum(r[2] for r in sel)
        return dict(n=n, found_before_floor=a, recall_before_floor=round(a / n, 4) if n else None, found_after_floor=b, recall_after_floor=round(b / n, 4) if n else None)
    res = dict(overall=stat(rows),
               by_survey={s: stat([r for r in rows if s in r[0]['surveys']]) for s in sorted({s for x in gold for s in x['surveys']})},
               by_year={str(y): stat([r for r in rows if r[0]['year'] == y]) for y in sorted({x['year'] for x in gold})})
    return res, rows

if '--r12' in sys.argv:
    sets = load(os.path.join(PR, 'records_unique.json')) + load(os.path.join(S, 'records_r12.json'))
    res, rows = recall(sets)
    only, _ = recall(load(os.path.join(S, 'records_r12.json')))
    res['revised_new_records_only'] = only['overall']; name = 'recall_r12.json'
else:
    res, rows = recall(load(os.path.join(PR, 'records_unique.json'))); name = 'recall_original.json'
res['gold_size'] = len(gold); res['candidates_judged'] = len(cands)
res['note'] = 'before_floor = found among all unique records of the search; after_floor = found among records that passed the age-adjusted floor (>=100 citations 2022-24, >=40 2025-26). Surveys cite some works jointly, so by_survey rows overlap.'
res['missed_after_floor'] = [dict(gid=x['gid'], title=x['title'], year=x['year']) for x, a, b in rows if not b]
json.dump(res, open(os.path.join(HERE, name), 'w', encoding='utf-8'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'missed_after_floor'}, indent=1))
