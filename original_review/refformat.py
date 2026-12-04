"""IEEE-style reference strings from Semantic Scholar / Crossref metadata.

Rules (IEEE Reference Guide): list every author when there are six or fewer, otherwise the first
author followed by "et al."; give volume, issue and pages for journals and pages for proceedings
when the publisher record has them; otherwise give a persistent identifier (DOI or arXiv URL)."""
import json, os, re, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CR_CACHE = os.path.join(HERE, 'crossref_cache.json')
_cr = json.load(open(CR_CACHE, encoding='utf-8')) if os.path.exists(CR_CACHE) else {}

PARTICLES = {'de', 'van', 'von', 'der', 'den', 'da', 'di', 'la', 'le', 'du', 'dos', 'del'}

# Semantic Scholar venue name -> IEEE-style venue phrase (proceedings get "in" prepended)
VENUES = [
    (r'Neural Information Processing Systems', 'Advances in Neural Information Processing Systems (NeurIPS)', 'conf'),
    (r'International Conference on Learning Representations', 'Proc. Int. Conf. Learning Representations (ICLR)', 'conf'),
    (r'International Conference on Machine Learning', 'Proc. Int. Conf. Machine Learning (ICML)', 'conf'),
    (r'Annual Meeting of the Association for Computational Linguistics', 'Proc. Annu. Meeting Assoc. Computational Linguistics (ACL)', 'conf'),
    (r'Empirical Methods in Natural Language Processing', 'Proc. Conf. Empirical Methods in Natural Language Processing (EMNLP)', 'conf'),
    (r'North American Chapter', 'Proc. Conf. North American Chapter Assoc. Computational Linguistics (NAACL)', 'conf'),
    (r'European Chapter of the Association', 'Proc. Conf. European Chapter Assoc. Computational Linguistics (EACL)', 'conf'),
    (r'AAAI Conference on Artificial Intelligence', 'Proc. AAAI Conf. Artificial Intelligence (AAAI)', 'conf'),
    (r'AAAI Fall Symposia', 'Proc. AAAI Fall Symposium Series', 'conf'),
    (r'Network and Distributed System Security', 'Proc. Network and Distributed System Security Symp. (NDSS)', 'conf'),
    (r'Secure and Trustworthy Machine Learning', 'Proc. IEEE Conf. Secure and Trustworthy Machine Learning (SaTML)', 'conf'),
    (r'IEEE Symposium on Security and Privacy', 'Proc. IEEE Symp. Security and Privacy (S&P)', 'conf'),
    (r'The Web Conference', 'Proc. ACM Web Conference (WWW)', 'conf'),
    (r'Knowledge Discovery and Data Mining', 'Proc. ACM SIGKDD Conf. Knowledge Discovery and Data Mining (KDD)', 'conf'),
    (r'Proceedings of the VLDB Endowment', 'Proc. VLDB Endowment', 'journal'),
    (r'Trans\. Mach\. Learn\. Res\.', 'Transactions on Machine Learning Research (TMLR)', 'journal'),
    (r'Database Systems for Advanced Applications', 'Proc. Int. Conf. Database Systems for Advanced Applications (DASFAA)', 'conf'),
    (r'European Conference on Artificial Intelligence', 'Proc. European Conf. Artificial Intelligence (ECAI)', 'conf'),
    (r'NIER@ICSE', 'Proc. IEEE/ACM Int. Conf. Software Engineering: New Ideas and Emerging Results (ICSE-NIER)', 'conf'),
    (r'ICSE-SEIP|Software Engineering in Practice', 'Proc. IEEE/ACM Int. Conf. Software Engineering: Software Engineering in Practice (ICSE-SEIP)', 'conf'),
    (r'International Conference on Software Engineering', 'Proc. IEEE/ACM Int. Conf. Software Engineering (ICSE)', 'conf'),
    (r'Defense \+ Security', 'Proc. SPIE Defense + Security', 'conf'),
    (r'^eScience$', 'Proc. IEEE Int. Conf. e-Science', 'conf'),
    (r'International Joint Conference on Computational Intelligence', 'Proc. Int. Joint Conf. Computational Intelligence (IJCCI)', 'conf'),
    (r'Information and Knowledge Management', 'Proc. ACM Int. Conf. Information and Knowledge Management (CIKM)', 'conf'),
    (r'Human Factors in Computing Systems', 'Proc. CHI Conf. Human Factors in Computing Systems (CHI)', 'conf'),
    (r'High-Performance Computer Architecture', 'Proc. IEEE Int. Symp. High-Performance Computer Architecture (HPCA)', 'conf'),
    (r'Machine Learning and Systems', 'Proc. Machine Learning and Systems (MLSys)', 'conf'),
    (r'SIGSOFT FSE Companion', 'Companion Proc. ACM Int. Conf. Foundations of Software Engineering (FSE)', 'conf'),
    (r'ACM Multimedia', 'Proc. ACM Int. Conf. Multimedia (MM)', 'conf'),
    (r'International Conference on Computational Linguistics', 'Proc. Int. Conf. Computational Linguistics (COLING)', 'conf'),
    (r'International Joint Conference on Artificial Intelligence', 'Proc. Int. Joint Conf. Artificial Intelligence (IJCAI)', 'conf'),
    (r'European Conference on Computer Vision', 'Proc. European Conf. Computer Vision (ECCV)', 'conf'),
    (r'^AI Open$', 'AI Open', 'journal'),
]


def initials(name):
    toks = name.replace('.', ' ').split()
    if len(toks) <= 1:
        return name
    i = len(toks) - 1
    while i > 1 and toks[i - 1].lower() in PARTICLES:
        i -= 1
    given, last = toks[:i], ' '.join(toks[i:])
    ini = ' '.join('-'.join(p[0].upper() + '.' for p in g.split('-') if p) for g in given)
    return f'{ini} {last}'


def authors_ieee(names):
    names = [initials(n) for n in names if n]
    if not names:
        return ''
    if len(names) > 6:
        return f'{names[0]} et al.'
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f'{names[0]} and {names[1]}'
    return ', '.join(names[:-1]) + ', and ' + names[-1]


def crossref(doi):
    if doi in _cr and (_cr[doi] is None or 'issued' in _cr[doi]):
        return _cr[doi]
    m = None
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(f'https://api.crossref.org/works/{doi}',
                                        headers={'User-Agent': 'PAS-survey-refcheck/1.0'}), timeout=60) as r:
                msg = json.load(r)['message']
            m = {k: msg.get(k) for k in ('volume', 'issue', 'page', 'article-number', 'container-title')}
            m['issued'] = ((msg.get('issued') or {}).get('date-parts') or [[None]])[0][0]
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                break
            time.sleep(3 + 3 * t)
        except Exception:  # noqa: BLE001
            time.sleep(3 + 3 * t)
    _cr[doi] = m
    json.dump(_cr, open(CR_CACHE, 'w', encoding='utf-8'))
    time.sleep(0.5)
    return m


OR_CACHE = os.path.join(HERE, 'openreview_cache.json')
_or = json.load(open(OR_CACHE, encoding='utf-8')) if os.path.exists(OR_CACHE) else {}


def openreview_venue(title):
    """Accepted venue and year recorded on OpenReview, e.g. ('ICLR', 2025); None if not found."""
    if title in _or:
        return _or[title]
    url = 'https://api2.openreview.net/notes/search?' + urllib.parse.urlencode(dict(term=title, limit=10, source='forum'))
    found = None
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'PAS-survey-refcheck/1.0'}), timeout=60) as r:
                notes = json.load(r).get('notes', [])
            for n in notes:
                c = n.get('content', {})
                tt = (c.get('title') or {}).get('value') or ''
                v = (c.get('venue') or {}).get('value') or ''
                m = re.match(r'(ICLR|ICML|NeurIPS|COLM|TMLR)\b\D*(\d{4})', v.replace('Trans. Mach. Learn. Res.', 'TMLR'))
                if not m and v == 'Accepted by TMLR' and (n.get('pdate') or n.get('odate')):
                    yr = time.strftime('%Y', time.gmtime((n.get('pdate') or n.get('odate')) / 1000))
                    m = re.match(r'(TMLR) (\d{4})', f'TMLR {yr}')
                if m and re.sub(r'\W', '', tt.lower()) == re.sub(r'\W', '', title.lower()) and 'submitted' not in v.lower():
                    found = [m.group(1), int(m.group(2))]
                    break
            break
        except Exception:  # noqa: BLE001
            time.sleep(3 + 3 * t)
    _or[title] = found
    json.dump(_or, open(OR_CACHE, 'w', encoding='utf-8'))
    time.sleep(1)
    return found


_acl = None


def acl_lookup(title):
    """(anthology id, pages, booktitle) from the ACL Anthology BibTeX export (anthology.bib.gz), matched by title."""
    global _acl
    if _acl is None:
        import gzip
        _acl = {}
        f = os.path.join(HERE, 'anthology.bib.gz')
        if os.path.exists(f):
            for e in gzip.open(f, 'rt', encoding='utf-8').read().split('\n@')[1:]:
                def g(k, e=e):
                    m = re.search(r'\b' + k + r'\s*=\s*"(.*?)",?\n', e, re.S)
                    return m.group(1) if m else None
                t, url = g('title'), g('url')
                if t and url:
                    _acl[re.sub(r'[^a-z0-9]', '', re.sub(r'[{}]', '', t).lower())] = (url.rstrip('/').rsplit('/', 1)[-1], g('pages'),
                                                                                      ' '.join((g('booktitle') or '').split()))
    return _acl.get(re.sub(r'[^a-z0-9]', '', title.lower()))


def venue_of(name):
    for pat, phrase, kind in VENUES:
        if name and re.search(pat, name):
            return phrase, kind
    return None, None


KEEP = {'ChatGPT', 'GPT', 'Hugging', 'Face', 'Python', 'GitHub', 'Google', 'Android', 'Windows', 'Minecraft', 'English',
        'Chinese', 'Monte', 'Carlo', 'Saga', 'Zettelkasten', 'Model', 'Context', 'Protocol', 'Internet', 'Bayesian', 'Markov',
        'Claude', 'Meta', 'OpenAI', 'Linux', 'Java', 'JavaScript', 'TypeScript', 'Rust', 'C', 'Go', 'AI', 'R1', 'Web'}


def sentence_case(title):
    """First word and words after a colon keep their case; acronyms, mixed-case names and KEEP words are preserved;
    other Title-Case words (including each part of a hyphenated word) are lower-cased."""
    words = title.split(' ')
    mcp = 'Model Context Protocol' in title

    def low(part):
        core = re.sub(r'[^A-Za-z]', '', part)
        if not core or core in KEEP and (core not in {'Model', 'Context', 'Protocol'} or mcp) and core not in {'Web'}:
            return part
        if core[0].isupper() and core[1:].islower():
            return part.replace(core[0], core[0].lower(), 1)
        return part
    # the part before the first colon is usually the system's name: keep it as published
    cut = next((i + 1 for i, w in enumerate(words) if w.endswith(':')), 0) if ':' in title else 0
    out = words[:cut]
    for i, w in enumerate(words[cut:], cut):
        if i == cut or words[i - 1].endswith(('?', '!')):
            first, *rest = w.split('-')
            out.append('-'.join([first] + [low(r) for r in rest]))
        else:
            out.append('-'.join(low(p) for p in w.split('-')))
    return ' '.join(out)


def format_s2(rec, arxiv=None):
    """IEEE string for a Semantic Scholar record. Returns (text, provenance note)."""
    ext = rec.get('externalIds') or {}
    arxiv = arxiv or ext.get('ArXiv')
    year = rec.get('year')
    auth = authors_ieee([a.get('name') for a in rec.get('authors') or []])
    title = sentence_case(rec['title'].rstrip('.'))
    phrase, kind = venue_of(rec.get('venue') or '')
    doi = (ext.get('DOI') or '')
    real_doi = doi if doi and not doi.lower().startswith('10.48550') else ''
    acl = ext.get('ACL') or ''
    if acl and not real_doi:
        real_doi = f'10.18653/v1/{acl}'
    if not real_doi and re.search(r'ACL|EMNLP|NAACL|EACL|COLING', phrase or ''):
        hit = acl_lookup(rec['title'])
        if hit:
            acl, real_doi = hit[0], f'10.18653/v1/{hit[0]}'
    m_find = re.search(r'findings-(\w+)', acl or real_doi)
    if m_find:
        phrase, kind = f'Findings Assoc. Computational Linguistics: {m_find.group(1).upper()}', 'conf'
    j = rec.get('journal') or {}
    vol, pages, issue, art = (j.get('volume') if j.get('name') != 'ArXiv' else None), j.get('pages'), None, None
    if real_doi:
        cr = crossref(real_doi) or {}
        vol = vol or cr.get('volume')
        issue = cr.get('issue')
        pages = pages or cr.get('page')
        art = cr.get('article-number')
    note = 'Semantic Scholar record'
    if real_doi:
        cr = crossref(real_doi) or {}
        if cr.get('issued'):
            year = cr['issued']
            note += '; year from Crossref'
    elif phrase and re.search(r'ICLR|ICML|NeurIPS|TMLR', phrase):
        orv = openreview_venue(rec['title'])
        if orv:
            year = orv[1]
            note += f'; venue/year confirmed on OpenReview ({orv[0]} {orv[1]})'
        else:
            note += '; NOT confirmed on OpenReview'
    if phrase is None:
        text = f'{auth}, "{title}," arXiv:{arxiv}, {year}.' if arxiv else f'{auth}, "{title}," {year}.'
        return text, 'Semantic Scholar record (preprint); arXiv identifier checked'
    parts = [f'{auth}, "{title}," ' + (f'in {phrase}' if kind == 'conf' else phrase)]
    if kind == 'journal':
        if vol and not str(vol).startswith('abs/'):
            parts.append(f'vol. {vol}')
        if issue:
            parts.append(f'no. {issue}')
    parts.append(str(year))
    if pages:
        parts.append(f'pp. {pages.replace("--", "-")}')
    elif art:
        parts.append(f'Art. no. {art}')
    text = ', '.join(parts)
    if real_doi:
        text += f', doi: {real_doi}.'
    elif arxiv and not pages:
        text += f'. [Online]. Available: https://arxiv.org/abs/{arxiv}'
    else:
        text += '.'
    return text, note + (' + Crossref DOI ' + real_doi if real_doi else '')


if __name__ == '__main__':
    assert sentence_case('Safeguard LLM Agents via Knowledge-Enabled Reasoning') == 'Safeguard LLM agents via knowledge-enabled reasoning'
    assert sentence_case('MCP-Zero: Active Tool Discovery') == 'MCP-Zero: Active tool discovery'
    assert initials('Jian-Guang Lou') == 'J.-G. Lou'
    assert initials('Ludwig van Beethoven') == 'L. van Beethoven'
    assert authors_ieee(['A B', 'C D', 'E F', 'G H', 'I J', 'K L', 'M N']) == 'A. B et al.'
    assert authors_ieee(['Ada Lovelace', 'Alan Turing']) == 'A. Lovelace and A. Turing'
    print('ok')
