"""Apply selection_rule.md mechanically. Writes select_candidates.json (every title-passing candidate with its verdict) and picks.json."""
import json, os, re, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
PR = os.path.join(HERE, '..', '..', '..', 'prisma')
REV = os.path.join(HERE, '..', '..', '..')
norm = lambda t: re.sub(r'[^a-z0-9]', '', (t or '').lower())
CONCERN = {
 'evaluation': ('(evaluation | benchmark | benchmarks | assessment)', r'evaluat|benchmark|assess'),
 'security': ('(security | safety | privacy | attack | attacks | threat | trustworthy)', r'secur|safety|privacy|attack|threat|trust'),
 'memory': ('(memory)', r'memory'),
 'multiagent': ('("multi-agent" | collaboration | coordination)', r'multi-?agent|collaborat|coordinat'),
 'operations': ('(AgentOps | observability | deployment | production | reliability | serving | infrastructure | runtime | protocol | protocols)', r'operation|agentops|observab|deploy|production|reliab|serving|infrastructure|runtime|protocol'),
}
TITLE = re.compile(r'survey|review|systematiz|\bSoK\b|taxonomy|roadmap|landscape|overview', re.I)
AGENT = re.compile(r'agent', re.I)
F = 'paperId,externalIds,title,year,venue,publicationTypes,citationCount,referenceCount,publicationDate'

# exclusion list: seed table surveys + whole manuscript reference list
excl_ax, excl_t = set(), []
for k, v in json.load(open(os.path.join(PR, 'ref_meta.json'), encoding='utf-8')).items():
    if v.get('arxiv'): excl_ax.add(v['arxiv'])
    excl_t.append(norm(v.get('title')))
for k, v in json.load(open(os.path.join(REV, 'refs_springer.json'), encoding='utf-8')).items():
    excl_t.append(norm(v['text']))
excl_t = [t for t in excl_t if len(t) > 15]

def get(url):
    for i in range(12):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'PAS-gold/1.0'}), timeout=120))
        except Exception:
            time.sleep(min(60, 5 + 5 * i))
    raise RuntimeError(url)

def verdict(p, key):
    ext = p.get('externalIds') or {}
    t = norm(p['title'])
    if ext.get('ArXiv') in excl_ax or any(t and t in e for e in excl_t): return 'in manuscript references/seed table'
    if not re.search(key, p['title'], re.I): return 'title lacks concern word'
    if (p.get('publicationDate') or '0') < '2025-01-01': return 'before 2025-01-01'
    peer = 'JournalArticle' in (p.get('publicationTypes') or []) or 'Conference' in (p.get('publicationTypes') or [])
    venue = (p.get('venue') or '').lower()
    peer = peer and venue not in ('', 'arxiv', 'corr', 'arxiv.org') and 'arxiv' not in venue
    if not (peer or (p.get('citationCount') or 0) >= 100): return 'not peer-reviewed and <100 citations'
    if not 60 <= (p.get('referenceCount') or 0) <= 500: return f"referenceCount {p.get('referenceCount')} outside 60-500"
    return 'PASS'

cands, picks = {}, []
for c, (q, key) in CONCERN.items():
    url = 'https://api.semanticscholar.org/graph/v1/paper/search/bulk?' + urllib.parse.urlencode(dict(
        query=f'(survey | review | taxonomy | roadmap | "systematization of knowledge") + (agent | agents | agentic) + {q}',
        fields=F, year='2025-2026', fieldsOfStudy='Computer Science', sort='citationCount:desc'))
    rows, token = [], None
    for page in range(5):  # sorted by citations, so five pages (5,000 hits) are far more than needed to find the top passing candidate
        d = get(url + (f'&token={token}' if token else ''))
        rows += d['data']; token = d.get('token'); time.sleep(3)
        if not token: break
    out = []
    for p in rows:
        if TITLE.search(p['title']) and AGENT.search(p['title']):
            p['verdict'] = verdict(p, key)
            if p['verdict'] == 'PASS' and p['paperId'] in [x['paperId'] for x in picks]: p['verdict'] = 'already picked for another concern'
            out.append(p)
    cands[c] = dict(hits_scanned=len(rows), candidates=out)
    first = next((p for p in out if p['verdict'] == 'PASS'), None)
    if first: picks.append(dict(first, concern=c))
    print(c, len(rows), len(out), first and (first['title'], first['citationCount'], first['referenceCount']), flush=True)
json.dump(cands, open(os.path.join(HERE, 'select_candidates.json'), 'w', encoding='utf-8'), indent=1)
json.dump(picks, open(os.path.join(HERE, 'picks.json'), 'w', encoding='utf-8'), indent=1)
