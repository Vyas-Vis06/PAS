"""Revised search (round 12) for the PAS survey. Same two sources as the 6 Oct 2026 search.

  python search_r12.py count          count-only test queries (limit 1, nothing stored except the log line)
  python search_r12.py table          write gen_tab_searchstrings_r12.md (hit columns filled from search_log_r12.json if it exists)
  python search_r12.py EXECUTE_FULL   the full search + dedupe + floor -> records_r12.json, new_above_floor.json,
                                      new_below_floor.json, search_log_r12.json   (NOT to be run before the authors say so)

Differences from prisma/search.py: (1) twelve layer blocks (nine reused verbatim, three new); (2) on arXiv the agent and
layer blocks match title OR abstract; (3) window to 2026-11-30; (4) Semantic Scholar is queried WITHOUT the citation floor so
that below-floor records can be listed; the same age-adjusted floor is applied locally after dedupe.
Raw responses are cached under raw_r12/. Every run asserts retrieved == reported."""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'raw_r12')
ORIG = os.path.join(HERE, '..', '..', 'prisma', 'records_unique.json')
LAST = '2026-11-30'

A = '("large language model" | "large language models" | LLM | LLMs)'
B = '(agent | agents | agentic | "multi-agent")'
C = {  # first nine: verbatim from prisma/search.py
    'planning': '("task planning" | "task decomposition" | "tree search" | "self-reflection" | "plan generation" | "reasoning and acting")',
    'memory': '("long-term memory" | "memory mechanism" | "agent memory" | "episodic memory" | "memory management")',
    'knowledge': '("retrieval-augmented generation" | "retrieval augmented generation" | "knowledge graph" | "agentic RAG")',
    'tools': '("tool use" | "tool learning" | "function calling" | "API calls" | "model context protocol")',
    'orchestration': '("multi-agent framework" | "multi-agent collaboration" | orchestration | "agent workflow")',
    'evaluation': '("agent benchmark" | "evaluating LLM agents" | "evaluation of LLM agents" | "agentic tasks" | "interactive environments")',
    'observability': '(observability | tracing | telemetry | "failure analysis" | debugging)',
    'production': '(production | deployment | "fault tolerance" | reliability | "inference serving" | "cost-efficient")',
    'governance': '("prompt injection" | guardrail | governance | "agent security" | "agent safety" | jailbreak)',
    # new dedicated blocks
    'interaction': '(streaming | "agent session" | "session management" | "human-agent interaction" | "human-agent interface" | interruption | "human-in-the-loop")',
    'execution': '("agent runtime" | sandbox | sandboxing | checkpointing | retry | "durable execution")',
    'infrastructure': '("LLM serving" | "inference serving" | "inference engine" | "KV cache" | scheduling | GPU)',
}
# arXiv term lists. Original nine verbatim (ti: terms); each ti:X is expanded to (ti:X OR abs:X) at query time.
AX_C = {
    'planning': '(ti:planning OR ti:"task decomposition" OR ti:"tree search" OR ti:reflection)',
    'memory': '(ti:memory)',
    'knowledge': '(ti:retrieval OR ti:RAG OR ti:"knowledge graph")',
    'tools': '(ti:tool OR ti:tools OR ti:"function calling" OR ti:"model context protocol")',
    'orchestration': '(ti:orchestration OR ti:framework OR ti:workflow OR ti:collaboration)',
    'evaluation': '(ti:benchmark OR ti:benchmarking OR ti:evaluating OR ti:evaluation)',
    'observability': '(ti:observability OR ti:tracing OR ti:telemetry OR ti:monitoring OR ti:debugging OR ti:failures)',
    'production': '(ti:production OR ti:deployment OR ti:reliability OR ti:reliable OR ti:serving OR ti:efficient)',
    'governance': '(ti:security OR ti:safety OR ti:"prompt injection" OR ti:guardrail OR ti:governance OR ti:attack OR ti:attacks)',
    'interaction': '(ti:streaming OR ti:session OR ti:sessions OR ti:"human-agent" OR ti:interruption OR ti:"human-in-the-loop")',
    'execution': '(ti:runtime OR ti:sandbox OR ti:sandboxing OR ti:checkpointing OR ti:retry OR ti:"durable execution")',
    'infrastructure': '(ti:serving OR ti:"inference engine" OR ti:"KV cache" OR ti:scheduling OR ti:GPU)',
}
AX_A = '(abs:"large language model" OR abs:"large language models" OR abs:LLM OR abs:LLMs)'
AX_B_TERMS = ['agent', 'agents', 'agentic', '"multi-agent"']
S2_WINDOWS = ['2022-2024', '2025-2026']
FLOOR = {range(2022, 2025): 100, range(2025, 2027): 40}
S2_FIELDS = 'paperId,externalIds,title,abstract,year,venue,publicationVenue,publicationTypes,citationCount,authors,journal,publicationDate'
AX_FILTER = f'cat:cs.* AND submittedDate:[202201010000 TO {LAST.replace("-", "")}2359]'


def ti_or_abs(expr):  # ti:X -> (ti:X OR abs:X)
    return re.sub(r'ti:("[^"]+"|[^\s)]+)', lambda m: f'(ti:{m.group(1)} OR abs:{m.group(1)})', expr)


def ax_query(layer, upto=None):
    b = '(' + ' OR '.join(f'(ti:{t} OR abs:{t})' for t in AX_B_TERMS) + ')'
    f = AX_FILTER if upto is None else AX_FILTER.replace(f'{LAST.replace("-", "")}2359', upto)
    return f'{AX_A} AND {b} AND {ti_or_abs(AX_C[layer])} AND {f}'


def s2_query(layer):
    return f'{A} + {B} + {C[layer]}'


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def fetch(url, data=None, tries=12):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': 'PAS-survey-search/1.0', 'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception:  # noqa: BLE001  (429 / timeouts: back off and retry)
            time.sleep(min(60, 5 + 5 * i))
    raise RuntimeError(url)


def s2_url(layer, years, floor=None):
    p = dict(query=s2_query(layer), fields=S2_FIELDS, year=years, fieldsOfStudy='Computer Science')
    if floor is not None:
        p['minCitationCount'] = floor
    return 'https://api.semanticscholar.org/graph/v1/paper/search/bulk?' + urllib.parse.urlencode(p)


def ax_url(layer, upto=None):
    return 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode(
        dict(search_query=ax_query(layer, upto), sortBy='submittedDate', sortOrder='descending'))


def log_line(path, **kw):
    open(path, 'a', encoding='utf-8').write(json.dumps(dict(utc=now(), **kw)) + '\n')


def count_mode():
    lf = os.path.join(HERE, 'test_queries.log')
    for layer in C:
        for years in S2_WINDOWS:
            for fl in (None, 100 if years == '2022-2024' else 40):
                u = re.sub(r'fields=[^&]+', 'fields=paperId', s2_url(layer, years, fl))
                d = json.loads(fetch(u))  # bulk search returns 'total' on page 1; page content is discarded
                log_line(lf, db='S2', layer=layer, years=years, minCitationCount=fl, total=d['total'], query=s2_query(layer))
                print('S2', layer, years, fl, d['total'], flush=True)
                time.sleep(3)
        b = fetch(ax_url(layer) + '&start=0&max_results=1')
        n = int(re.search(rb'totalResults[^>]*>(\d+)', b).group(1))
        log_line(lf, db='arXiv', layer=layer, total=n, query=ax_query(layer))
        print('arXiv', layer, n, flush=True)
        time.sleep(4)


# ---------------------------------------------------------------- full run
def s2_run(layer, years):
    url, recs, token, page, total, t0 = s2_url(layer, years), [], None, 0, None, now()
    while True:
        body = fetch(url + (f'&token={token}' if token else ''))
        open(os.path.join(RAW, f's2_{layer}_{years}_p{page}.json'), 'wb').write(body)
        d = json.loads(body)
        total = d['total'] if total is None else total
        recs += d.get('data', [])
        token, page = d.get('token'), page + 1
        time.sleep(3)
        if not token:
            break
    assert len(recs) == total, (layer, years, len(recs), total)
    return dict(db='Semantic Scholar', layer=layer, query=s2_query(layer), filters=dict(year=years, minCitationCount=None, fieldsOfStudy='Computer Science'),
                url=url, executed_utc=t0, reported_total=total, retrieved=len(recs)), [dict(src='s2', layer=layer, **r) for r in recs]


AX_CAP = 10000  # the arXiv API refuses start >= 10000; larger result sets are paged in date windows (newest first)


def ax_run(layer):
    ns = {'a': 'http://www.w3.org/2005/Atom', 'o': 'http://a9.com/-/spec/opensearch/1.1/'}
    recs, seen, upto, t0, total, windows = [], set(), None, now(), None, []
    while True:
        base, start, wt, oldest = ax_url(layer, upto), 0, None, None
        while wt is None or start < min(wt, AX_CAP):
            f = os.path.join(RAW, f'arxiv_{layer}' + (f'_w{upto}' if upto else '') + f'_s{start}.xml')
            if os.path.exists(f):  # page cache: resume without re-fetching
                body = open(f, 'rb').read()
            else:
                body = fetch(base + f'&start={start}&max_results=500'); open(f, 'wb').write(body); time.sleep(4)
            root = ET.fromstring(body)
            wt = int(root.find('o:totalResults', ns).text) if wt is None else wt
            entries = root.findall('a:entry', ns)
            for e in entries:
                aid = re.sub(r'v\d+$', '', e.find('a:id', ns).text.rsplit('/abs/', 1)[-1]); pub = e.find('a:published', ns).text
                oldest = pub
                if aid not in seen:
                    seen.add(aid)
                    recs.append(dict(src='arxiv', layer=layer, arxiv=aid, title=' '.join(e.find('a:title', ns).text.split()),
                                     abstract=' '.join(e.find('a:summary', ns).text.split()), year=int(pub[:4])))
            start += 500
            if not entries:
                break
        total = wt if total is None else total; windows.append(dict(upto=upto, reported=wt))
        if wt <= AX_CAP:
            break
        # next window ends at the minute of the oldest record fetched (inclusive; duplicates dropped by id)
        upto = oldest[:16].replace('-', '').replace('T', '').replace(':', '')
    assert len(recs) == total, (layer, len(recs), total)
    return dict(db='arXiv', layer=layer, query=ax_query(layer), filters=f'cs.* categories; submitted 2022-01-01 to {LAST}; blocks B and C in title OR abstract',
                url=ax_url(layer), executed_utc=t0, reported_total=total, retrieved=len(recs), date_windows=windows), recs


def norm(t):
    return re.sub(r'[^a-z0-9]', '', (t or '').lower())


def floor_of(year):
    return next((v for r, v in FLOOR.items() if year in r), None)


def keys(r):  # same rule order as prisma/dedupe.py: arXiv id -> DOI -> normalized title
    ext = r.get('externalIds') or {}
    ax = r.get('arxiv') if r.get('src') == 'arxiv' else ext.get('ArXiv')
    return [('ax', ax), ('doi', (ext.get('DOI') or '').lower() or None), ('t', norm(r.get('title')))]


def orig_index():
    idx = {}
    for i, w in enumerate(json.load(open(ORIG, encoding='utf-8'))):
        for r in (w.get('s2'), w.get('arxiv')):
            if r:
                for k in keys(r):
                    if k[1]:
                        idx.setdefault(k, i)
    return idx


def cached(kind, layer, years=None):
    # Resume: rebuild a finished (layer, window) run from its saved raw pages. None if the pages are incomplete.
    # ponytail: assumes raw pages of a finished run are never edited; delete raw_r12/ to force a fresh fetch.
    mt = lambda f: datetime.fromtimestamp(os.path.getmtime(f), timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    if kind == 's2':
        url, recs, page, total = s2_url(layer, years), [], 0, None
        while os.path.exists(f := os.path.join(RAW, f's2_{layer}_{years}_p{page}.json')):
            d = json.load(open(f, encoding='utf-8')); total = d['total'] if total is None else total; recs += d.get('data', [])
            if not d.get('token'):
                if len(recs) != total: return None
                return dict(db='Semantic Scholar', layer=layer, query=s2_query(layer), filters=dict(year=years, minCitationCount=None, fieldsOfStudy='Computer Science'),
                            url=url, executed_utc=mt(os.path.join(RAW, f's2_{layer}_{years}_p0.json')), reported_total=total, retrieved=len(recs)), [dict(src='s2', layer=layer, **r) for r in recs]
            page += 1
        return None
    return None  # arXiv runs are cheap and never rate-limited here; re-fetch


def retry(fn, *a):
    for i in range(4):
        try:
            return fn(*a)
        except RuntimeError:  # pagination token can expire during a long back-off: restart this run from page 0
            print('rate limited, restarting', fn.__name__, a, flush=True); time.sleep(300)
    raise RuntimeError(a)


def full_run():
    os.makedirs(RAW, exist_ok=True)
    log, raw = [], []
    for layer in C:
        for years in S2_WINDOWS:
            e, r = cached('s2', layer, years) or retry(s2_run, layer, years); log.append(e); raw += r
            print(e['db'], layer, years, e['reported_total'], e['retrieved'], flush=True)
        e, r = retry(ax_run, layer); log.append(e); raw += r
        print(e['db'], layer, e['reported_total'], e['retrieved'], flush=True)
    json.dump(raw, open(os.path.join(HERE, 'records_raw_r12.json'), 'w', encoding='utf-8'))
    json.dump(log, open(os.path.join(HERE, 'search_runs_r12.json'), 'w', encoding='utf-8'))
    post()


def post():  # dedupe against the original, S2 metadata for arXiv-only works, floor; re-runnable from the saved raw file
    raw = json.load(open(os.path.join(HERE, 'records_raw_r12.json'), encoding='utf-8'))
    log = json.load(open(os.path.join(HERE, 'search_runs_r12.json'), encoding='utf-8'))
    oidx, works, idx, overlap = orig_index(), [], {}, 0
    for r in raw:
        ks = keys(r)
        if any(k[1] and k in oidx for k in ks):
            overlap += 1
            continue
        hit = next((idx[k] for k in ks if k[1] and k in idx), None)
        if hit is None:
            hit = len(works); works.append(dict(found_by=[], s2=None, arxiv=None))
        w = works[hit]
        w['found_by'].append(f"{r['src']}:{r['layer']}")
        w['s2' if r['src'] == 's2' else 'arxiv'] = w['s2' if r['src'] == 's2' else 'arxiv'] or r
        for k in ks:
            if k[1]:
                idx.setdefault(k, hit)
    dup_new = len(raw) - overlap - len(works)
    # metadata for arXiv-only new works (S2 batch), then exact-title recheck of zero-count pre-2507 stubs (as in prisma/dedupe.py)
    need = [w['arxiv']['arxiv'] for w in works if w['s2'] is None]
    meta = {}
    mf = os.path.join(HERE, 's2_meta_r12.json')
    meta = json.load(open(mf, encoding='utf-8')) if os.path.exists(mf) else {}
    need = [a for a in need if a not in meta]
    for i in range(0, len(need), 500):
        ch = need[i:i + 500]
        body = fetch(f'https://api.semanticscholar.org/graph/v1/paper/batch?fields={S2_FIELDS}', data=json.dumps({'ids': [f'ARXIV:{a}' for a in ch]}).encode())
        open(os.path.join(RAW, f's2_batch_{i}.json'), 'wb').write(body)
        meta.update(zip(ch, json.loads(body)))
        json.dump(meta, open(mf, 'w', encoding='utf-8'))
        time.sleep(3)
    cf = os.path.join(HERE, 's2_titlecheck_r12.json')
    chk = json.load(open(cf, encoding='utf-8')) if os.path.exists(cf) else {}
    for n, w in enumerate(works):
        if w['s2'] is None:
            w['s2'] = meta.get(w['arxiv']['arxiv'])
        s = w['s2']
        if w['arxiv'] and s and not s.get('citationCount') and w['arxiv']['arxiv'] < '2507':
            a = w['arxiv']['arxiv']
            if a not in chk:
                try:
                    d = json.loads(fetch('https://api.semanticscholar.org/graph/v1/paper/search/match?query=' + urllib.parse.quote(w['arxiv']['title']) + '&fields=title,citationCount,year,venue,externalIds', tries=3))
                    chk[a] = (d.get('data') or [None])[0]
                except RuntimeError:
                    chk[a] = None
                if len(chk) % 50 == 0:
                    json.dump(chk, open(cf, 'w', encoding='utf-8'))
                time.sleep(1.2)
            m = chk[a]
            if m and norm(m['title']) == norm(w['arxiv']['title']) and (m.get('citationCount') or 0) > 0:
                w['s2'] = dict(s, citationCount=m['citationCount'], recheck=m)
    json.dump(chk, open(cf, 'w', encoding='utf-8'))
    above, below = [], []
    for w in works:
        s = w['s2']
        y = (s or {}).get('year') or (w['arxiv'] or {}).get('year') or (w['s2'] or {}).get('year')
        f = floor_of(y)
        w['title'] = (s or {}).get('title') or (w['arxiv'] or {}).get('title')
        w['year'] = y
        w['abstract'] = (s or {}).get('abstract') or (w['arxiv'] or {}).get('abstract')
        w['found_by'] = sorted(set(w['found_by']))
        if not s:
            w['auto'] = 'no Semantic Scholar record'; below.append(w)
        elif f is None or (s.get('citationCount') or 0) < f:
            w['auto'] = f'below citation floor ({s.get("citationCount")} < {f}, year {y})'; below.append(w)
        else:
            w['auto'] = 'passed'; above.append(w)
    assert len(raw) - overlap - dup_new == len(works) == len(above) + len(below)
    out = lambda n, o: json.dump(o, open(os.path.join(HERE, n), 'w', encoding='utf-8'))
    out('records_r12.json', works); out('new_above_floor.json', above); out('new_below_floor.json', below)
    out('search_log_r12.json', dict(runs=log, records_raw=len(raw), overlap_with_original=overlap, duplicates_within_new=dup_new,
                                    unique_new=len(works), above_floor=len(above), below_floor=len(below),
                                    no_s2_metadata=sum(w['auto'].startswith('no ') for w in works), finished_utc=now()))
    print(len(raw), overlap, dup_new, len(works), len(above), len(below))


def table():
    lf, hits = os.path.join(HERE, 'search_log_r12.json'), {}
    if os.path.exists(lf):
        for e in json.load(open(lf, encoding='utf-8'))['runs']:
            hits.setdefault((e['db'], e['layer']), []).append((e['reported_total'], e['executed_utc'][11:19]))
    P = '[PENDING: run]'
    rows = []
    for k in C:
        s, a = hits.get(('Semantic Scholar', k)), hits.get(('arXiv', k))
        rows.append(f"{k.capitalize()} | {C[k].replace('|', 'OR')} | {' / '.join(str(x[0]) for x in s) if s else P} | "
                    f"{' / '.join(x[1] for x in s) if s else P} | {AX_C[k]} | {a[0][0] if a else P} | {a[0][1] if a else P}")
    cap = ('Revised search strings (round 12), window 2022-01-01 to 2026-11-30. Every query is block A AND block B AND one layer block C. '
           'Semantic Scholar (bulk search, title and abstract, computer science, no citation floor in the query; the floor is applied after retrieval): '
           f'A = {A.replace("|", "OR")}, B = {B.replace("|", "OR")}; each query ran for 2022-2024 and 2025-2026 (hits given in that order). '
           f'arXiv (export API): A in the abstract field; B = (agent OR agents OR agentic OR "multi-agent") and C in the title or the abstract field, '
           'that is, every term ti:X in the table stands for (ti:X OR abs:X) and every term of B likewise; filter cat:cs.* and submittedDate 2022-01-01 to 2026-11-30. '
           'The first nine layer blocks are those of the search of 6 October 2026; interaction, execution and infrastructure are new. Semantic Scholar\'s "|" operator is written OR here')
    open(os.path.join(HERE, 'gen_tab_searchstrings_r12.md'), 'w', encoding='utf-8').write(
        '::table tab:searchstrings_r12 | ' + cap + '\nLayer | Semantic Scholar block C | S2 hits | S2 run (UTC) | arXiv block C | arXiv hits | arXiv run (UTC)\n' + '\n'.join(rows) + '\n::end\n')


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'count': count_mode, 'table': table, 'EXECUTE_FULL': full_run, 'POST': post}[mode]()
