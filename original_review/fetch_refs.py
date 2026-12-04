"""Fetch bibliographic metadata for every reference in refs.py from OpenAlex (title match),
saving all candidate records so volume/pages/author lists can be checked against them."""
import json, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from refs import REFS  # noqa: E402

OUT = os.path.join(HERE, 'refs_openalex.json')
UA = {'User-Agent': 'PAS-survey-reference-check/1.0'}
SEL = 'id,doi,title,publication_year,type,authorships,biblio,primary_location,locations,ids,abstract_inverted_index'


def norm(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


def get(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            time.sleep(2 + 3 * i)
    raise RuntimeError(url)


def title_of(text):
    m = re.search(r'"(.+?),?"', text)
    return m.group(1).rstrip(',') if m else None


if __name__ == '__main__':
    done = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    for key, v in REFS.items():
        if key in done:
            continue
        t = title_of(v['text'])
        if not t:
            done[key] = {'title': None, 'cands': []}
            continue
        q = urllib.parse.quote(re.sub(r'[,:;!?()"\']', ' ', t))
        res = get(f'https://api.openalex.org/works?filter=title.search:{q}&per_page=10&select={SEL}')
        cands = [w for w in res['results'] if w.get('title') and norm(w['title']).startswith(norm(t)[:40])]
        done[key] = {'title': t, 'cands': cands}
        json.dump(done, open(OUT, 'w', encoding='utf-8'))
        print(key, len(cands), t[:60], flush=True)
        time.sleep(0.15)
