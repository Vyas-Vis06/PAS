"""Metadata for the references already cited in the paper (the 'other methods' arm):
arXiv identifier by exact-title search, then one Semantic Scholar batch call for citation
counts, full author lists, venue, journal volume/pages and external identifiers.
Writes ref_meta.json keyed by reference key."""
import json, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from refs import REFS  # noqa: E402
from fetch_refs import title_of, norm  # noqa: E402

OUT = os.path.join(HERE, 'ref_meta.json')
NS = {'a': 'http://www.w3.org/2005/Atom'}
S2F = 'title,authors,venue,publicationVenue,year,journal,externalIds,citationCount,publicationTypes,abstract'


def get(url, data=None, tries=10):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': 'PAS-survey-refcheck/1.0',
                                                                  'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception:  # noqa: BLE001
            time.sleep(5 + 5 * i)
    raise RuntimeError(url)


def arxiv_id(title):
    q = ' '.join(re.sub(r'[^\w\s-]', ' ', title).split()[:14])
    body = get('https://export.arxiv.org/api/query?' + urllib.parse.urlencode(dict(search_query=f'ti:"{q}"', max_results=5)))
    for e in ET.fromstring(body).findall('a:entry', NS):
        t = ' '.join(e.find('a:title', NS).text.split())
        if norm(t)[:45] == norm(title)[:45]:
            return re.sub(r'v\d+$', '', e.find('a:id', NS).text.rsplit('/abs/', 1)[-1])
    return None


if __name__ == '__main__':
    meta = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    for k, v in REFS.items():
        if k in meta:
            continue
        m = re.search(r'arXiv:(\d{4}\.\d{4,5})', v['text'])
        t = title_of(v['text'])
        meta[k] = dict(title=t, arxiv=m.group(1) if m else (arxiv_id(t) if t else None))
        json.dump(meta, open(OUT, 'w', encoding='utf-8'), indent=0)
        print(k, meta[k]['arxiv'], flush=True)
        time.sleep(3)
    ids = [(k, m['arxiv']) for k, m in meta.items() if m.get('arxiv') and 's2' not in m]
    if ids:
        body = json.dumps({'ids': [f'ARXIV:{a}' for _, a in ids]}).encode()
        res = json.loads(get(f'https://api.semanticscholar.org/graph/v1/paper/batch?fields={S2F}', data=body))
        open(os.path.join(HERE, 'raw', 's2_refs_batch.json'), 'w', encoding='utf-8').write(json.dumps(res))
        for (k, _), r in zip(ids, res):
            meta[k]['s2'] = r
        json.dump(meta, open(OUT, 'w', encoding='utf-8'), indent=0)
    print('no arXiv id:', [k for k, m in meta.items() if not m.get('arxiv')])
