"""PRISMA identification stage after the search: merge records across queries and databases,
remove duplicates, fetch Semantic Scholar metadata (citation count, venue, authors) for
arXiv-only records, and apply the recency-adjusted citation floor as the automation step.

Writes records_unique.json (one row per unique work, with every query/database that found it)
and identification.json (the counts for the flow diagram)."""
import json, os, re, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'raw')
FLOOR = {range(2022, 2025): 100, range(2025, 2027): 40}   # same floor as the Semantic Scholar queries
S2F = 'paperId,externalIds,title,abstract,year,venue,publicationVenue,publicationTypes,citationCount,authors,journal,publicationDate'


def norm(t):
    return re.sub(r'[^a-z0-9]', '', (t or '').lower())


def floor(year):
    return next((v for r, v in FLOOR.items() if year in r), None)


def s2_batch(arxiv_ids):
    out = {}
    for i in range(0, len(arxiv_ids), 400):
        chunk = arxiv_ids[i:i + 400]
        body = json.dumps({'ids': [f'ARXIV:{a}' for a in chunk]}).encode()
        for t in range(10):
            try:
                req = urllib.request.Request(f'https://api.semanticscholar.org/graph/v1/paper/batch?fields={S2F}',
                                             data=body, headers={'Content-Type': 'application/json'})
                with urllib.request.urlopen(req, timeout=120) as r:
                    raw = r.read()
                break
            except Exception:  # noqa: BLE001
                time.sleep(5 + 5 * t)
        else:
            raise RuntimeError('batch failed')
        open(os.path.join(RAW, f's2_batch_{i}.json'), 'wb').write(raw)
        for a, rec in zip(chunk, json.loads(raw)):
            out[a] = rec
        time.sleep(3)
    return out


if __name__ == '__main__':
    raw = json.load(open(os.path.join(HERE, 'records_raw.json'), encoding='utf-8'))
    n_s2 = sum(r['src'] == 's2' for r in raw)
    n_ax = sum(r['src'] == 'arxiv' for r in raw)

    # merge: key on arXiv id, then DOI, then normalized title
    works, index = [], {}
    for r in raw:
        if r['src'] == 's2':
            ext = r.get('externalIds') or {}
            ids = [('ax', ext.get('ArXiv')), ('doi', (ext.get('DOI') or '').lower() or None), ('t', norm(r['title']))]
        else:
            ids = [('ax', r['arxiv']), ('t', norm(r['title']))]
        hit = next((index[i] for i in ids if i[1] and i in index), None)
        if hit is None:
            hit = len(works)
            works.append(dict(found_by=[], s2=None, arxiv=None))
        w = works[hit]
        w['found_by'].append(f"{r['src']}:{r['layer']}")
        if r['src'] == 's2':
            w['s2'] = w['s2'] or r
        else:
            w['arxiv'] = w['arxiv'] or r
        for i in ids:
            if i[1]:
                index.setdefault(i, hit)
    within_dupes = len(raw) - len(works)

    # metadata for arXiv-only works
    need = [w['arxiv']['arxiv'] for w in works if w['s2'] is None]
    cache_f = os.path.join(HERE, 's2_lookup.json')
    cache = json.load(open(cache_f, encoding='utf-8')) if os.path.exists(cache_f) else {}
    todo = [a for a in need if a not in cache]
    if todo:
        cache.update(s2_batch(todo))
        json.dump(cache, open(cache_f, 'w', encoding='utf-8'))
    for w in works:
        if w['s2'] is None:
            w['s2'] = cache.get(w['arxiv']['arxiv'])

    # zero-count arXiv-ID matches submitted before July 2025 are often stub records: re-check by exact title
    chk_f = os.path.join(HERE, 's2_titlecheck.json')
    chk = json.load(open(chk_f, encoding='utf-8')) if os.path.exists(chk_f) else {}
    for w in works:
        s = w['s2']
        # ponytail: only records at least ~3 months old; a zero count on newer preprints is normal
        if w['arxiv'] and s and not s.get('citationCount') and w['arxiv']['arxiv'] < '2507':
            a = w['arxiv']['arxiv']
            if a not in chk:
                q = urllib.parse.quote(w['arxiv']['title'])
                for t in range(8):
                    try:
                        with urllib.request.urlopen(f'https://api.semanticscholar.org/graph/v1/paper/search/match?query={q}&fields=title,citationCount,year,venue,externalIds', timeout=60) as r:
                            chk[a] = json.load(r).get('data', [None])[0]
                        break
                    except urllib.error.HTTPError as e:
                        if e.code == 404:
                            chk[a] = None
                            break
                        time.sleep(5 + 5 * t)
                    except Exception:  # noqa: BLE001
                        time.sleep(5 + 5 * t)
                json.dump(chk, open(chk_f, 'w', encoding='utf-8'))
                time.sleep(3)
            m = chk.get(a)
            if m and norm(m['title']) == norm(w['arxiv']['title']) and (m.get('citationCount') or 0) > 0:
                w['s2'] = dict(s, citationCount=m['citationCount'], recheck=m)

    # automation step: citation floor; records with no Semantic Scholar entry fail it (no count)
    kept, below, nometa = [], 0, 0
    for w in works:
        s = w['s2']
        if not s:
            nometa += 1
            w['auto'] = 'no Semantic Scholar record'
            continue
        y = s.get('year') or (w['arxiv'] or {}).get('year')
        f = floor(y)
        if f is None or (s.get('citationCount') or 0) < f:
            below += 1
            w['auto'] = f'below citation floor ({s.get("citationCount")} < {f}, year {y})'
            continue
        w['auto'] = 'passed'
        kept.append(w)

    for w in works:
        s = w['s2'] or {}
        w['title'] = s.get('title') or (w['arxiv'] or {}).get('title')
        w['year'] = s.get('year') or (w['arxiv'] or {}).get('year')
        w['abstract'] = s.get('abstract') or (w['arxiv'] or {}).get('abstract')
        w['found_by'] = sorted(set(w['found_by']))
    json.dump(works, open(os.path.join(HERE, 'records_unique.json'), 'w', encoding='utf-8'))
    ident = dict(records_s2=n_s2, records_arxiv=n_ax, records_total=n_s2 + n_ax, duplicates_removed=within_dupes,
                 unique=len(works), auto_below_floor=below, auto_no_metadata=nometa, to_screening=len(kept))
    assert ident['records_total'] - ident['duplicates_removed'] == ident['unique']
    assert ident['unique'] - below - nometa == ident['to_screening']
    json.dump(ident, open(os.path.join(HERE, 'identification.json'), 'w'), indent=1)
    print(ident)
