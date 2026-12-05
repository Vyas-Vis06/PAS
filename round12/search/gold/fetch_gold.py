"""Verify the picked surveys on arXiv/DOI and fetch their reference lists (S2 Graph API). Writes verify.json, gold_candidates.json."""
import json, os, re, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
def get(url):
    for i in range(12):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'PAS-gold/1.0'}), timeout=120).read()
        except Exception:
            time.sleep(min(60, 5 + 5 * i))
    raise RuntimeError(url)
picks = json.load(open(os.path.join(HERE, 'picks.json'), encoding='utf-8'))
ver, cand = [], []
for p in picks:
    ext = p.get('externalIds') or {}
    v = dict(concern=p['concern'], paperId=p['paperId'], s2_title=p['title'], arxiv=ext.get('ArXiv'), doi=ext.get('DOI'),
             venue=p.get('venue'), date=p.get('publicationDate'), citations=p['citationCount'], references_s2=p['referenceCount'])
    if v['arxiv']:
        x = get(f"http://export.arxiv.org/api/query?id_list={v['arxiv']}").decode()
        v['arxiv_title'] = ' '.join(re.search(r'<entry>.*?<title>(.*?)</title>', x, re.S).group(1).split())
        v['arxiv_published'] = re.search(r'<published>(.*?)</published>', x).group(1)
        v['arxiv_match'] = re.sub(r'\W', '', v['arxiv_title'].lower()) == re.sub(r'\W', '', p['title'].lower())
        time.sleep(4)
    if v['doi'] and not v['doi'].startswith('10.48550'):
        c = json.loads(get('https://api.crossref.org/works/' + urllib.parse.quote(v['doi'])))['message']
        v['crossref_title'] = ' '.join(c.get('title', [''])[0].split()); v['crossref_container'] = (c.get('container-title') or [''])[0]
    ver.append(v)
    off = 0
    while True:
        d = json.loads(get(f"https://api.semanticscholar.org/graph/v1/paper/{p['paperId']}/references?fields=externalIds,title,year,abstract,citationCount&limit=500&offset={off}"))
        for r in d['data']:
            c = r.get('citedPaper') or {}
            if c.get('title'): cand.append(dict(survey=p['concern'], paperId=c.get('paperId'), externalIds=c.get('externalIds'), title=c['title'], year=c.get('year'), abstract=c.get('abstract'), citationCount=c.get('citationCount')))
        if 'next' not in d: break
        off = d['next']; time.sleep(3)
    time.sleep(3)
    print(p['concern'], len(cand), flush=True)
json.dump(ver, open(os.path.join(HERE, 'verify.json'), 'w', encoding='utf-8'), indent=1)
json.dump(cand, open(os.path.join(HERE, 'gold_candidates_all_refs.json'), 'w', encoding='utf-8'))
