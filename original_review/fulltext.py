"""Full-text retrieval for the eligibility stage (PRISMA 'reports sought for retrieval').

For every study that passed title/abstract assessment (included_full.json), fetch the full text (arXiv PDF, else the
open-access PDF recorded by Semantic Scholar), extract the text with PyMuPDF and store it gzipped in fulltext/<key>.txt.gz.
PDFs are downloaded to a temporary directory outside the project and deleted after extraction.
Log: fulltext_log.json {key: {source, url, pages, chars, retrieved_utc} or {error}}.
Usage: python -I fulltext.py <tmpdir>"""
import gzip, json, os, sys, time, urllib.parse, urllib.request

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'fulltext')
LOG = os.path.join(HERE, 'fulltext_log.json')
UA = {'User-Agent': 'PAS-survey-fulltext/1.0 (systematic review; contact via corresponding author)'}
OVERRIDE = {  # open full texts that the arXiv id / Semantic Scholar lookup did not find
    'patil2025the': ('https://raw.githubusercontent.com/mlresearch/v267/main/assets/patil25a/patil25a.pdf', 'PMLR proceedings'),
    'chen2025meta': ('https://arxiv.org/pdf/2507.02735', 'arXiv'),
    'yagoubi2026agentleak': ('https://arxiv.org/pdf/2602.11510', 'arXiv'),
    'pitre2025consensagent': ('https://aclanthology.org/2025.findings-acl.1141.pdf', 'ACL Anthology'),
}
SPECS = {'mcp_spec', 'a2a_spec', 'awsbench', 'otel_genai', 'bedrock_guardrails', 'promptfoo'}


def get(url, timeout=120):
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read(), r.geturl()
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(5 + 10 * t)
    raise err


def s2_pdf(title):
    q = urllib.parse.urlencode(dict(query=title, fields='externalIds,openAccessPdf,title', limit=3))
    body, _ = get('https://api.semanticscholar.org/graph/v1/paper/search?' + q)
    for p in json.loads(body).get('data', []):
        if ''.join(c for c in p['title'].lower() if c.isalnum())[:40] == ''.join(c for c in title.lower() if c.isalnum())[:40]:
            ax = (p.get('externalIds') or {}).get('ArXiv')
            if ax:
                return f'https://arxiv.org/pdf/{ax}', 'arXiv (via Semantic Scholar)'
            u = (p.get('openAccessPdf') or {}).get('url')
            if u:
                return u, 'open-access PDF (Semantic Scholar)'
    return None, None


def main(tmp):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    log = json.load(open(LOG, encoding='utf-8')) if os.path.exists(LOG) else {}
    inc = json.load(open(os.path.join(HERE, 'included_full.json'), encoding='utf-8'))
    for i, rec in enumerate(inc):
        k = rec['key']
        if k in SPECS or (k in log and 'error' not in log[k]):
            continue
        if k in OVERRIDE:
            url, src = OVERRIDE[k]
        elif rec['arxiv']:
            url, src = f'https://arxiv.org/pdf/{rec["arxiv"]}', 'arXiv'
        else:
            title = rec['reftext'].split('"')[1].rstrip(',')
            try:
                url, src = s2_pdf(title)
            except Exception:  # noqa: BLE001
                url, src = None, None
            if not url:
                log[k] = dict(error='no open full text found')
                continue
        try:
            body, final = get(url)
            pdf = os.path.join(tmp, k + '.pdf')
            open(pdf, 'wb').write(body)
            doc = fitz.open(pdf)
            text = '\n'.join(p.get_text() for p in doc)
            n = doc.page_count
            doc.close()
            os.remove(pdf)
            with gzip.open(os.path.join(OUT, k + '.txt.gz'), 'wt', encoding='utf-8') as f:
                f.write(text)
            log[k] = dict(source=src, url=final, pages=n, chars=len(text),
                          retrieved_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        except Exception as e:  # noqa: BLE001
            log[k] = dict(error=f'{type(e).__name__}: {e}', url=url)
        json.dump(log, open(LOG, 'w', encoding='utf-8'), indent=0)
        print(i, k, log[k].get('pages', log[k].get('error')), flush=True)
        time.sleep(3.5)  # arXiv API etiquette
    print('done', sum('error' not in v for v in log.values()), 'retrieved;', sum('error' in v for v in log.values()), 'failed')


if __name__ == '__main__':
    main(sys.argv[1])
