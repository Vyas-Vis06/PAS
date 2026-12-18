"""Springer Nature reference list (Artificial Intelligence Review: name-year citations, alphabetical list).

Every entry is regenerated from publisher / repository metadata, never truncated:
  authors  Crossref (records with a publisher DOI) > ACL Anthology BibTeX > arXiv API > Semantic Scholar > curated text
  pages    curated text > Crossref > Semantic Scholar > NeurIPS / PMLR proceedings BibTeX
  DOI      publisher DOI; for arXiv-only work the arXiv DOI 10.48550/arXiv.<id>
The curated IEEE strings in refs.py supply title, venue and year. Output: ../refs_springer.json
{key: {text, cite, narrative, sort, n_authors, sources}} read by build_paper.py.
Usage: python springer_refs.py [--offline]"""
import gzip, html, json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REV = os.path.dirname(HERE)
sys.path.insert(0, REV)
sys.path.insert(0, HERE)
OFFLINE = '--offline' in sys.argv
UA = {'User-Agent': 'PAS-survey-refcheck/1.0 (mailto:pas-survey@example.org)'}


def cache(name):
    p = os.path.join(HERE, name)
    return p, (json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {})


def fetch(url, accept_404=True):
    if OFFLINE:
        return None
    for t in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 and accept_404:
                return None
            time.sleep(4 + 6 * t)
        except Exception:  # noqa: BLE001
            time.sleep(4 + 6 * t)
    return None


def norm(t):
    t = unicodedata.normalize('NFKD', html.unescape(t or '')).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', t.lower())


# ---------------------------------------------------------------- metadata sources
CRF_P, CRF = cache('crossref_full.json')
CRS_P, CRS = cache('crossref_search.json')


def crossref(doi):
    if doi not in CRF:
        body = fetch('https://api.crossref.org/works/' + urllib.parse.quote(doi))
        if body is None and OFFLINE:
            return None
        m = json.loads(body)['message'] if body else None
        CRF[doi] = m and {k: m.get(k) for k in ('author', 'page', 'volume', 'issue', 'article-number', 'container-title',
                                                 'issued', 'type', 'title', 'publisher', 'event')}
        json.dump(CRF, open(CRF_P, 'w', encoding='utf-8'))
        time.sleep(0.3)
    return CRF[doi]


def crossref_search(title, year):
    """Publisher record of a conference paper found by exact title (proceedings with DOIs: AAAI, IJCAI, CVPR, NeurIPS 2022+)."""
    if title not in CRS:
        q = urllib.parse.urlencode({'query.bibliographic': title, 'rows': 8,
                                    'select': 'DOI,title,type,issued,page,author,container-title,volume,issue'})
        body = fetch('https://api.crossref.org/works?' + q)
        if body is None and OFFLINE:
            return None
        hit = None
        for it in (json.loads(body)['message']['items'] if body else []):
            if norm((it.get('title') or [''])[0]) == norm(title) and it.get('type') in ('proceedings-article', 'journal-article', 'book-chapter') \
                    and not it['DOI'].startswith('10.48550'):
                y = ((it.get('issued') or {}).get('date-parts') or [[None]])[0][0]
                if y and year and abs(int(y) - int(year)) <= 1:
                    hit = it
                    break
        CRS[title] = hit
        json.dump(CRS, open(CRS_P, 'w', encoding='utf-8'))
        time.sleep(0.5)
    return CRS[title]


_acl = None


def acl_authors(title):
    global _acl
    if _acl is None:
        _acl = {}
        for e in gzip.open(os.path.join(HERE, 'anthology.bib.gz'), 'rt', encoding='utf-8').read().split('\n@')[1:]:
            t = re.search(r'\btitle\s*=\s*"(.*?)",?\n', e, re.S)
            a = re.search(r'\bauthor\s*=\s*"(.*?)",?\n', e, re.S)
            if t and a:
                names = [' '.join(x.split()) for x in re.sub(r'[{}]', '', a.group(1)).split(' and\n')]
                names = [n for x in names for n in x.split(' and ')]
                _acl[norm(re.sub(r'[{}]', '', t.group(1)))] = [tuple(p.strip() for p in n.split(',', 1)[::-1]) if ',' in n
                                                               else split_name(n) for n in names]
    return _acl.get(norm(title))


NIPS_P, NIPS = cache('neurips_pages.json')
PMLR_P, PMLR = cache('pmlr_pages.json')
PMLR_VOL = {2019: 97, 2020: 119, 2021: 139, 2022: 162, 2023: 202, 2024: 235, 2025: 267}


def neurips_pages(title, year):
    """Pages from the NeurIPS proceedings BibTeX (proceedings.neurips.cc lists pages for 1987-2023)."""
    y = str(year)
    if y not in NIPS:
        idx = fetch(f'https://proceedings.neurips.cc/paper_files/paper/{y}')
        NIPS[y] = {'_index': {}}
        if idx:
            for href, t in re.findall(r'<a title="paper title" href="([^"]+)">(.*?)</a>', idx.decode('utf-8', 'ignore')):
                NIPS[y]['_index'][norm(t)] = href
        json.dump(NIPS, open(NIPS_P, 'w', encoding='utf-8'))
    n = norm(title)
    href = NIPS[y]['_index'].get(n)
    if not href:
        return None
    if n not in NIPS[y]:
        bib_url = 'https://proceedings.neurips.cc' + href.replace('/hash/', '/file/').replace('-Abstract', '-Bibtex').replace('.html', '.bib')
        body = fetch(bib_url)
        m = re.search(r'pages\s*=\s*\{([^}]*)\}', body.decode('utf-8', 'ignore')) if body else None
        vol = re.search(r'volume\s*=\s*\{([^}]*)\}', body.decode('utf-8', 'ignore')) if body else None
        NIPS[y][n] = dict(pages=m.group(1).replace('--', '-') if m else None, volume=vol.group(1) if vol else None,
                          url='https://proceedings.neurips.cc' + href)
        json.dump(NIPS, open(NIPS_P, 'w', encoding='utf-8'))
        time.sleep(1)
    return NIPS[y][n]


def pmlr_pages(title, year):
    v = PMLR_VOL.get(int(year))
    if not v:
        return None
    key = str(v)
    if key not in PMLR:
        body = fetch(f'https://proceedings.mlr.press/v{v}/')
        PMLR[key] = {}
        if body:
            for blk in re.findall(r'<div class="paper">(.*?)</div>', body.decode('utf-8', 'ignore'), re.S):
                t = re.search(r'<p class="title">(.*?)</p>', blk, re.S)
                pg = re.search(r'PMLR \d+:(\d+)-(\d+)', blk)
                ab = re.search(r'href="(https://proceedings\.mlr\.press/v\d+/[^"]+\.html)"', blk)
                if t:
                    PMLR[key][norm(t.group(1))] = dict(pages=f'{pg.group(1)}-{pg.group(2)}' if pg else None, volume=v,
                                                       url=ab.group(1) if ab else None)
        json.dump(PMLR, open(PMLR_P, 'w', encoding='utf-8'))
    return PMLR[key].get(norm(title))


# ---------------------------------------------------------------- names
PARTICLES = {'el', 'al', 'de', 'van', 'von', 'der', 'den', 'da', 'di', 'la', 'le', 'du', 'dos', 'del', 'van der', 'ter'}
SUFFIX = {'Jr', 'Jr.', 'II', 'III', 'IV', 'Sr', 'Sr.'}
MONONYMS = {'Mausam'}


def split_name(full):
    """'Ashish Vaswani' -> ('Ashish', 'Vaswani'); keeps surname particles ('van der Maaten')."""
    toks = full.replace(',', ' ').split()
    suf = ''
    if len(toks) > 1 and toks[-1] in SUFFIX:
        suf = ' ' + toks.pop().rstrip('.')
    if len(toks) <= 1:
        return ('', (toks[0] if toks else full) + suf)
    i = len(toks) - 1
    while i > 1 and toks[i - 1].lower() in PARTICLES:
        i -= 1
    return (' '.join(toks[:i]), ' '.join(toks[i:]) + suf)


def initials(given):
    out = []
    given = re.sub(r'\([^)]*\)?', ' ', given)  # arXiv 'Frank F. (Fangzheng)': a nickname is not an initial
    for g in given.replace('.', '. ').split():
        g = g.strip('.')
        if not g:
            continue
        out.append('-'.join(p[0] for p in g.split('-') if p))
    return ''.join(x if '-' not in x else x for x in out)


def springer_name(given, family):
    # ponytail: known mononyms only; Crossref repeats them as given name, but 'Wei Wei' and 'Yang Yang' are real names
    if family.strip() in MONONYMS and given.strip() in ('', family.strip()):
        return family.strip()
    toks = given.split()
    # Crossref 'Diego de Las' + 'Casas'; a lone given name that looks like a particle ('Le' Wang, 'Di' Wu) stays given
    while len(toks) > 1 and toks[-1].lower() in PARTICLES | {'las', 'los', 'del'}:
        family = toks.pop() + ' ' + family
    ini = initials(' '.join(toks))
    return f'{family} {ini}'.strip()


# ---------------------------------------------------------------- curated text
GROUP = {}  # no consortium bylines: every entry lists its authors
ORG = {'mcp_spec': 'Model Context Protocol', 'a2a_spec': 'A2A Project', 'awsbench': 'Amazon Web Services',
       'otel_genai': 'OpenTelemetry', 'bedrock_guardrails': 'Amazon Web Services', 'promptfoo': 'Promptfoo'}


def parse(text):
    m = re.match(r'^(.*?), "(.*?)(?:,"|\.?")\s*(.*)$', text, re.S)
    auth, title, rest = m.group(1), m.group(2).rstrip(','), m.group(3)
    d = dict(auth=auth, title=title.rstrip('.'), rest=rest)
    d['doi'] = (re.search(r'doi: (\S+?)\.?(?:\s|$)', rest) or [None, None])[1]
    d['arxiv'] = (re.search(r'arXiv:(\d{4}\.\d{4,5})', rest) or re.search(r'arxiv\.org/abs/(\d{4}\.\d{4,5})', rest) or [None, None])[1]
    d['pages'] = (re.search(r'pp\. ([\w-]+(?: - \w+)?)', rest) or [None, None])[1]
    d['vol'] = (re.search(r'vol\. (\w+)', rest) or [None, None])[1]
    d['no'] = (re.search(r'(?<!Art\. )no\. (\w+)', rest) or [None, None])[1]
    d['art'] = (re.search(r'Art\. no\. ([\w.]+?)(?:,|$)', rest) or [None, None])[1]
    # page ranges such as "pp. 2014-2037" look like years, so they are removed before the year is read
    yrs = re.findall(r'\b(19\d\d|20\d\d)\b', re.sub(r'arXiv:\S+|https?://\S+|doi: \S+|revision \S+|pp\. \S+', '', rest))
    d['year'] = yrs[-1] if yrs else None
    d['url'] = (re.search(r'Available: (\S+?)(?: \(accessed|$)', rest) or [None, None])[1]
    venue = re.sub(r'^in ', '', rest)
    venue = re.split(r',\s*(?:vol\.|no\.|pp\.|Art\.|LNCS|(?:19|20)\d\d\b)|\. \[Online\]|,? doi:|\.$', venue)[0].strip(' ,.')
    d['venue'] = venue
    d['conf'] = rest.startswith('in ')
    return d


EXPAND = [(r'\bProc\.', 'Proceedings of the'), (r'\bInt\.', 'International'), (r'\bConf\.', 'Conference on'),
          (r'\bAnnu\.', 'Annual'), (r'\bAssoc\.', 'Association for'), (r'\bSymp\.', 'Symposium on'), (r'\bWorkshop on', 'Workshop on')]
FIX = [('Conference on Artificial Intelligence', 'Conference on Artificial Intelligence'),
       ('Proceedings of the Conference on Empirical', 'Proceedings of the Conference on Empirical'),
       ('Meeting Association for', 'Meeting of the Association for'),
       ('North American Chapter Association for', 'North American Chapter of the Association for'),
       ('European Chapter Association for', 'European Chapter of the Association for'),
       ('Findings Association for', 'Findings of the Association for'), ('Findings of the Association for', 'Findings of the Association for'),
       ('Proceedings of the AAAI Conference on', 'Proceedings of the AAAI Conference on'),
       ('Symposium on Security and Privacy', 'Symposium on Security and Privacy'),
       ('Symposium on Security Symposium', 'Security Symposium'), ('USENIX Security Symposium on', 'USENIX Security Symposium'),
       ('Conference on Language Modeling', 'Conference on Language Modeling')]


# Titles corrected to the publisher record found by audit/doi_check.py
TITLE_FIX = {'wang2025mcptox': [('A benchmark for tool poisoning attack on real-world', 'A benchmark for tool poisoning on real-world')]}


def proceedings(venue, year):
    v = venue
    for a, b in EXPAND:
        v = re.sub(a, b, v)
    for a, b in FIX:
        v = v.replace(a, b)
    v = re.sub(r'\s+', ' ', v).replace('on on', 'on').replace('Conference on Language Modeling', 'Conference on Language Modeling')
    v = re.sub(r'Symposium on (Operating Systems|User Interface|Principles|Software Testing|High-Performance|Network and)',
               r'Symposium on \1', v)
    v = v.replace('Network and Distributed System Security Symposium on', 'Network and Distributed System Security Symposium')
    v = v.replace('Proceedings of the Network and Distributed System Security Symposium on', 'Proceedings of the Network and Distributed System Security Symposium')
    # abbreviation in parentheses gets the year: (NeurIPS) -> (NeurIPS 2023)
    if re.search(r'\(([A-Za-z&/-]+)\)', v):
        v = re.sub(r'\(([A-Za-z&/-]+)\)', lambda m: f'({m.group(1)} {year})', v, count=1)
    elif year and not re.search(r'\b(19|20)\d\d\b', v):
        v = f'{v} {year}'
    return v


# ---------------------------------------------------------------- assembly
def collect():
    from refs import REFS
    from synthesize import arxiv_authors
    meta = json.load(open(os.path.join(HERE, 'ref_meta.json'), encoding='utf-8'))
    S = {s['sid']: s for s in json.load(open(os.path.join(HERE, 'screening.json'), encoding='utf-8'))}
    W = json.load(open(os.path.join(HERE, 'records_unique.json'), encoding='utf-8'))
    wk = {('ax:' + w['arxiv']['arxiv'] if w.get('arxiv') else 's2:' + w['s2']['paperId']): w for w in W}
    inc = {x['key']: x for x in json.load(open(os.path.join(HERE, 'included_full.json'), encoding='utf-8'))}

    def s2(k):
        if k in meta and meta[k].get('s2'):
            return meta[k]['s2']
        if k in inc and inc[k]['sid']:
            return wk[S[inc[k]['sid']]['key']]['s2']
        return {}
    recs = {}
    for k, v in REFS.items():
        if v['text'].startswith('see refs_springer.json'):  # ponytail: round-12/13 keys, text added by round12/add_refs_r12.py
            continue
        d = parse(v['text'])
        r = s2(k)
        ext = r.get('externalIds') or {}
        d['arxiv'] = d['arxiv'] or (meta.get(k) or {}).get('arxiv') or (inc.get(k) or {}).get('arxiv') or ext.get('ArXiv')
        if not d['doi'] and ext.get('DOI') and not ext['DOI'].lower().startswith('10.48550'):
            d['doi'] = ext['DOI']
        d['s2'] = r
        recs[k] = d
    axa = arxiv_authors([d['arxiv'] for d in recs.values()])
    return recs, axa


def build():
    recs, axa = collect()
    out = {}
    for k, d in recs.items():
        src = []
        cr = crossref(d['doi']) if d['doi'] and not d['doi'].startswith('10.48550') else None
        if not d['doi'] and d['year'] and k not in ORG and d['venue'] and not d['venue'].startswith('arXiv'):
            hit = crossref_search(d['title'], d['year'])
            if hit:
                d['doi'] = hit['DOI']
                cr = crossref(hit['DOI'])
                src.append('DOI found by Crossref title search')
        # a DOI that names the proceedings year (NDSS, AAAI volume) outranks the preprint year of the source record
        dy = re.search(r'ndss\.(20\d\d)', d['doi'] or '') or re.search(r'aaai\.v(\d\d)i', d['doi'] or '')
        if dy:
            d['year'] = dy.group(1) if len(dy.group(1)) == 4 else str(1986 + int(dy.group(1)))   # AAAI-25 = vol 39
        # ---- authors
        names = None
        if k in GROUP or k in ORG:
            names = [('', GROUP.get(k) or ORG[k])]
            src.append('group/organization author')
        elif cr and cr.get('author') and all(a.get('family') for a in cr['author']):
            names = [(a.get('given') or '', a['family']) for a in cr['author']]
            src.append('authors: Crossref')
        if not names and re.search(r'Computational Linguistics|Empirical Methods', d['venue']):
            names = acl_authors(d['title'])
            if names:
                src.append('authors: ACL Anthology')
        if not names and d['arxiv'] and axa.get(d['arxiv']):
            names = [split_name(n) for n in axa[d['arxiv']]]
            src.append('authors: arXiv')
        if not names and d['s2'].get('authors'):
            names = [split_name(a['name']) for a in d['s2']['authors']]
            src.append('authors: Semantic Scholar')
        if not names:
            if 'et al' in d['auth']:
                raise SystemExit(f'{k}: no complete author list available')
            parts = re.split(r',\s*(?:and\s+)?|\s+and\s+', d['auth'])
            names = [split_name(p) for p in parts if p.strip()]
            src.append('authors: curated text')
        # ---- pages / volume
        pages, vol, issue, art = d['pages'], d['vol'], d['no'], d['art']
        if cr:
            pages = pages or (cr.get('page') or '').replace('--', '-') or None
            vol = vol or cr.get('volume')
            issue = issue or cr.get('issue')
            art = art or cr.get('article-number')
        j = d['s2'].get('journal') or {}
        if not pages and j.get('pages') and j.get('name') != 'ArXiv':
            pages = j['pages'].replace('--', '-').strip()
            src.append('pages: Semantic Scholar')
        if not pages and 'NeurIPS' in d['venue'] and d['year']:
            np_ = neurips_pages(d['title'], d['year'])
            if np_ and np_.get('pages'):
                pages = np_['pages']
                src.append('pages: NeurIPS proceedings')
            elif np_:
                d['url'] = d['url'] or np_['url']
        icml_vol = None
        if 'ICML' in d['venue'] and d['year']:
            pm = pmlr_pages(d['title'], d['year'])
            if pm:
                icml_vol = pm['volume']
                pages = pages or pm['pages']
                d['proc_url'] = pm['url']
                src.append('pages: PMLR')
        d.update(pages=pages, vol=vol, issue=issue, art=art, icml_vol=icml_vol, names=names, src=src)
        out[k] = d
    return out


def fmt_authors(names):
    return ', '.join(springer_name(g, f) for g, f in names)


def title_s(t):
    t = t.strip()
    return t if t.endswith(('?', '!')) else t + '.'


def link(d):
    if d['doi']:
        return f' https://doi.org/{d["doi"]}'
    if d['arxiv']:
        return f' https://doi.org/10.48550/arXiv.{d["arxiv"]}'
    if d.get('proc_url'):
        return ' ' + d['proc_url']
    if d['url']:
        return ' ' + d['url']
    return ''


def entry(k, d):
    a = fmt_authors(d['names'])
    y = d['year']
    t = title_s(d['title'])
    v = d['venue']
    if k in ORG:
        extra = {'mcp_spec': 'Specification, revision 2026-07-28', 'a2a_spec': 'Protocol specification, Linux Foundation',
                 'awsbench': 'Research preview released 24 July 2026', 'otel_genai': 'Semantic conventions, status: Development',
                 'bedrock_guardrails': 'Amazon Bedrock User Guide', 'promptfoo': 'Open-source software, MIT license'}[k]
        return f'{a} ({y or "n.d."}) {t} {extra}. {d["url"]}. Accessed 30 September 2026'
    if k == 'kitchenham2007slr':
        return f'{a} ({y}) {t} Technical Report EBSE-2007-01, Keele University and Durham University, UK'
    if k == 'tyndall2010aacods':
        return f'{a} ({y}) {t} Flinders University, Adelaide, Australia. {d["url"]}'
    if v.startswith('arXiv') or not v:
        return f'{a} ({y}) {t} arXiv preprint arXiv:{d["arxiv"]}.' + link(d) if d['arxiv'] else f'{a} ({y}) {t}' + link(d)
    if d['conf']:
        p = proceedings(v, y)
        if d.get('icml_vol'):
            p += f', Proceedings of Machine Learning Research, vol {d["icml_vol"]}'
        if 'LNCS' in d['rest']:
            p += ', Lecture Notes in Computer Science, vol 6806, Springer'
        s = f'{a} ({y}) {t} In: {p}'
        if d['pages']:
            s += f', pp {d["pages"].replace("-", "–")}'
        elif d['art']:
            s += f', article {d["art"]}'
        return s + '.' + link(d)
    j = re.sub(r'\s*\((TMLR|TACL)\)', '', v)
    s = f'{a} ({y}) {t} {j}'
    if d['vol'] and not str(d['vol']).startswith('abs'):
        s += f' {d["vol"]}'
        if d['issue']:
            s += f'({d["issue"]})'
        if d['pages']:
            s += f':{d["pages"].replace("-", "–")}'
        elif d['art']:
            s += f':{d["art"]}'
    elif d['pages']:
        s += f', pp {d["pages"].replace("-", "–")}'
    return s + '.' + link(d)


def sortkey(d):
    fam = [norm(f) or norm(g) for g, f in d['names']]
    n = len(fam)
    return (fam[0], 0 if n == 1 else 1 if n == 2 else 2, fam[1] if n == 2 else '', d['year'] or '', norm(d['title']))


def main():
    out = build()
    # in-text labels; identical labels get a/b suffixes in reference-list order
    def base(d):
        fam = [f or g for g, f in d['names']]
        lab = fam[0] if len(fam) == 1 else f'{fam[0]} and {fam[1]}' if len(fam) == 2 else f'{fam[0]} et al.'
        return lab, d['year'] or 'n.d.'
    order = sorted(out, key=lambda k: sortkey(out[k]))
    groups = {}
    for k in order:
        groups.setdefault(base(out[k]), []).append(k)
    res = {}
    for (lab, y), ks in groups.items():
        for i, k in enumerate(ks):
            yy = y + ('abcdefghijklmnopqrstuvwxyz'[i] if len(ks) > 1 else '')
            d = out[k]
            text = entry(k, d)
            for x, y_ in TITLE_FIX.get(k, ()):
                text = text.replace(x, y_)
            if len(ks) > 1:
                text = text.replace(f'({y})', f'({yy})', 1)
            res[k] = dict(text=text, cite=f'{lab} {yy}', narrative=f'{lab} ({yy})', sort=order.index(k), lab=lab, year=y,
                          n_authors=len(d['names']), sources=d['src'])
    json.dump(res, open(os.path.join(REV, 'refs_springer.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    return res


if __name__ == '__main__':
    assert parse('A. B, "T," in Proc. X (EACL), 2023, pp. 2014-2037.')['year'] == '2023'
    assert split_name('Ludwig van Beethoven') == ('Ludwig', 'van Beethoven')
    assert springer_name('Jian-Guang', 'Lou') == 'Lou J-G'
    assert springer_name('Aidan N.', 'Gomez') == 'Gomez AN'
    assert springer_name('Le', 'Wang') == 'Wang L' and springer_name('Di', 'Wu') == 'Wu D'
    assert springer_name('Mausam', 'Mausam') == 'Mausam' and springer_name('', 'Mausam') == 'Mausam'
    assert springer_name('Wei', 'Wei') == 'Wei W' and springer_name('Yang', 'Yang') == 'Yang Y'
    assert springer_name('Diego de Las', 'Casas') == 'de Las Casas D'
    assert springer_name('Frank F. (Fangzheng)', 'Xu') == 'Xu FF' and springer_name('Frank (Fangzheng', 'Xu') == 'Xu F'
    r = main()
    for k, v in r.items():   # year in the entry must agree with a year-bearing DOI
        dy = re.search(r'ndss\.(20\d\d)', v['text']) or re.search(r'aaai\.v(\d\d)i', v['text'])
        assert not dy or v['year'] == (dy.group(1) if len(dy.group(1)) == 4 else str(1986 + int(dy.group(1)))), (k, v['year'])
    bad = [k for k, v in r.items() if 'et al' in v['text']]
    print(len(r), 'entries;', 'with et al:', bad)
