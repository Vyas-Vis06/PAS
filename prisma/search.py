"""Systematic database search for the PAS survey (PRISMA 2020, identification stage).

Runs the database-specific strings below, saves every raw response page under raw/, and
writes search_log.json (exact URL, UTC execution time, filters, reported total, records kept).
The raw pages are the evidence for the counts reported in the paper."""
import json, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'raw')
os.makedirs(RAW, exist_ok=True)

# concept block A (LLM) AND block B (agent) AND one layer block C_k
A = '("large language model" | "large language models" | LLM | LLMs)'
B = '(agent | agents | agentic | "multi-agent")'
C = {
    'planning': '("task planning" | "task decomposition" | "tree search" | "self-reflection" | "plan generation" | "reasoning and acting")',
    'memory': '("long-term memory" | "memory mechanism" | "agent memory" | "episodic memory" | "memory management")',
    'knowledge': '("retrieval-augmented generation" | "retrieval augmented generation" | "knowledge graph" | "agentic RAG")',
    'tools': '("tool use" | "tool learning" | "function calling" | "API calls" | "model context protocol")',
    'orchestration': '("multi-agent framework" | "multi-agent collaboration" | orchestration | "agent workflow")',
    'evaluation': '("agent benchmark" | "evaluating LLM agents" | "evaluation of LLM agents" | "agentic tasks" | "interactive environments")',
    'observability': '(observability | tracing | telemetry | "failure analysis" | debugging)',
    'production': '(production | deployment | "fault tolerance" | reliability | "inference serving" | "cost-efficient")',
    'governance': '("prompt injection" | guardrail | governance | "agent security" | "agent safety" | jailbreak)',
}
# recency-adjusted citation floor (Semantic Scholar counts on the search date)
S2_WINDOWS = [('2022-2024', 100), ('2025-2026', 40)]
S2_FIELDS = 'paperId,externalIds,title,abstract,year,venue,publicationVenue,publicationTypes,citationCount,authors,journal,publicationDate'

# arXiv: same blocks, fielded. A in abstract, B and C in title, cs.* only, submitted 2022-01-01..2026-09-30
AX_A = '(abs:"large language model" OR abs:"large language models" OR abs:LLM OR abs:LLMs)'
AX_B = '(ti:agent OR ti:agents OR ti:agentic OR ti:"multi-agent")'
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
}
AX_FILTER = 'cat:cs.* AND submittedDate:[202201010000 TO 202609302359]'


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def fetch(url, tries=10):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'PAS-survey-search/1.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception:  # noqa: BLE001  (429 / timeouts: back off and retry)
            time.sleep(5 + 5 * i)
    raise RuntimeError(url)


def s2(layer, years, mincite):
    q = f'{A} + {B} + {C[layer]}'
    params = dict(query=q, fields=S2_FIELDS, year=years, minCitationCount=mincite, fieldsOfStudy='Computer Science')
    url = 'https://api.semanticscholar.org/graph/v1/paper/search/bulk?' + urllib.parse.urlencode(params)
    recs, token, page, total, t0 = [], None, 0, None, now()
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
    return dict(db='Semantic Scholar', layer=layer, query=q,
                filters=dict(year=years, minCitationCount=mincite, fieldsOfStudy='Computer Science'),
                url=url, executed_utc=t0, reported_total=total, retrieved=len(recs)), recs


def arxiv_query(layer):
    return f'{AX_A} AND {AX_B} AND {AX_C[layer]} AND {AX_FILTER}'


def arxiv(layer):
    q = arxiv_query(layer)
    base = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode(
        dict(search_query=q, sortBy='submittedDate', sortOrder='descending'))
    ns = {'a': 'http://www.w3.org/2005/Atom', 'o': 'http://a9.com/-/spec/opensearch/1.1/'}
    recs, start, total, t0 = [], 0, None, now()
    while total is None or start < total:
        body = fetch(base + f'&start={start}&max_results=500')
        open(os.path.join(RAW, f'arxiv_{layer}_s{start}.xml'), 'wb').write(body)
        root = ET.fromstring(body)
        total = int(root.find('o:totalResults', ns).text) if total is None else total
        entries = root.findall('a:entry', ns)
        for e in entries:
            recs.append(dict(arxiv=re.sub(r'v\d+$', '', e.find('a:id', ns).text.rsplit('/abs/', 1)[-1]),
                             title=' '.join(e.find('a:title', ns).text.split()),
                             abstract=' '.join(e.find('a:summary', ns).text.split()),
                             year=int(e.find('a:published', ns).text[:4])))
        start += 500
        time.sleep(4)
        if not entries:
            break
    return dict(db='arXiv', layer=layer, query=q, filters='cs.* categories; submitted 2022-01-01 to 2026-09-30',
                url=base, executed_utc=t0, reported_total=total, retrieved=len(recs)), recs


if __name__ == '__main__':
    if sys.argv[1:] == ['count']:
        for k in AX_C:
            b = fetch('https://export.arxiv.org/api/query?' + urllib.parse.urlencode(dict(search_query=arxiv_query(k), max_results=1)))
            print('arXiv', k, re.search(rb'totalResults>(\d+)', b).group(1).decode(), flush=True)
            time.sleep(3)
        sys.exit()
    log, records = [], []
    for layer in C:
        for years, mc in S2_WINDOWS:
            entry, recs = s2(layer, years, mc)
            log.append(entry)
            records += [dict(src='s2', layer=layer, **r) for r in recs]
            print(entry['db'], layer, years, entry['reported_total'], entry['retrieved'], flush=True)
        entry, recs = arxiv(layer)
        log.append(entry)
        records += [dict(src='arxiv', layer=layer, **r) for r in recs]
        print(entry['db'], layer, entry['reported_total'], entry['retrieved'], flush=True)
    json.dump(log, open(os.path.join(HERE, 'search_log.json'), 'w', encoding='utf-8'), indent=1)
    json.dump(records, open(os.path.join(HERE, 'records_raw.json'), 'w', encoding='utf-8'))
