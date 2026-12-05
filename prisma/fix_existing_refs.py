"""Correct the references that were already in the paper (reviewer item 4).

For each entry: (1) author list to the IEEE rule (all authors when six or fewer, else first author
et al.), using arXiv author names, falling back to Semantic Scholar; (2) pages / volume / issue from
Crossref or the ACL Anthology when the venue is a journal or proceedings and pages are missing;
(3) a persistent identifier (DOI, or arXiv URL) when no pages exist (ICLR, NeurIPS without DOI, etc.).
The curated venue text is kept. Output: ../refs_fixed.json {key: {text, change}} applied by refs.py."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REV = os.path.dirname(HERE)
sys.path.insert(0, REV)
sys.path.insert(0, HERE)
import refformat  # noqa: E402
from synthesize import arxiv_authors  # noqa: E402

SKIP = {'mcp_spec', 'a2a_spec', 'awsbench', 'otel_genai', 'bedrock_guardrails', 'promptfoo', 'page2021prisma',
        'kitchenham2007slr', 'wohlin2014snowballing', 'cohen1960kappa', 'tyndall2010aacods', 'kwiatkowska2011prism',
        'honda2008mpst', 'cutler2024cedar', 'r6', 'r132', 'guo2024mas', 'r27', 'r18'}  # already complete / not papers


def main():
    import refs as R
    review = set(json.load(open(os.path.join(REV, 'refs_review.json'), encoding='utf-8')))
    meta = json.load(open(os.path.join(HERE, 'ref_meta.json'), encoding='utf-8'))
    keys = [k for k in R.REFS if k not in review and k not in SKIP]
    axa = arxiv_authors([meta.get(k, {}).get('arxiv') for k in keys])
    out = {}
    for k in keys:
        text = R.REFS[k]['text']
        m = re.match(r'^(.*?), "(.*)$', text, re.S)
        if not m:
            continue
        auth_old, rest = m.group(1), m.group(2)
        md = meta.get(k, {})
        s2 = md.get('s2') or {}
        names = axa.get(md.get('arxiv')) or [a.get('name') for a in s2.get('authors') or []]
        changes = []
        if names and not re.search(r'\(DeepSeek-AI\)', auth_old):
            new_auth = refformat.authors_ieee(names)
            if new_auth.replace(' ', '') != auth_old.replace(' ', ''):
                # keep curated diacritics when the list is identical apart from accents/initial style
                if ('et al.' in auth_old) != ('et al.' in new_auth) or len(names) > 6 or auth_old.count(',') != new_auth.count(','):
                    changes.append(f'authors: "{auth_old}" -> "{new_auth}"')
                    auth_old = new_auth
        title_venue = rest
        has_pages = re.search(r'\bpp\. \d|Art\. no\.', title_venue)
        has_id = re.search(r'doi:|arXiv:\d|\[Online\]', title_venue)
        ext = s2.get('externalIds') or {}
        doi = ext.get('DOI') if ext.get('DOI') and not ext['DOI'].lower().startswith('10.48550') else None
        acl = ext.get('ACL')
        if not doi and re.search(r'Assoc\. Computational|Empirical Methods|Chapter Assoc', title_venue):
            hit = refformat.acl_lookup(md.get('title') or '')
            if hit and hit[0]:
                acl = hit[0]
        if acl and not doi:
            doi = f'10.18653/v1/{acl}'
        add = ''
        if not has_pages and doi:
            cr = refformat.crossref(doi) or {}
            bits = []
            journal = not re.search(r'\bin (Proc|Advances|Findings|Conference|NeurIPS|Companion)', title_venue)
            if journal and cr.get('volume') and 'vol.' not in title_venue:
                bits.append(f'vol. {cr["volume"]}')
            if journal and cr.get('issue') and 'no.' not in title_venue:
                bits.append(f'no. {cr["issue"]}')
            if cr.get('page'):
                bits.append(f'pp. {cr["page"].replace("--", "-")}')
            elif cr.get('article-number'):
                bits.append(f'Art. no. {cr["article-number"]}')
            if bits:
                add = ', ' + ', '.join(bits)
            if 'doi:' not in title_venue:
                add += f', doi: {doi}'
            changes.append('pages/doi from Crossref' if bits else 'doi added')
        elif not has_pages and not has_id and md.get('arxiv'):
            add = f'. [Online]. Available: https://arxiv.org/abs/{md["arxiv"]}'
            changes.append('arXiv identifier added (venue has no page numbers)')
        if add:
            body = title_venue.rstrip()
            body = body[:-1] if body.endswith('.') else body
            ym = re.search(r', (\d{4})$', body)
            if not add.startswith('. [Online]') and ym and not re.search(r'\bin (Proc|Advances|Findings|Conference|Companion)', body):
                # journal: IEEE order is volume, issue, pages, year
                pre, _, doi_part = add.partition(', doi:')
                title_venue = body[:ym.start()] + pre + f', {ym.group(1)}' + (f', doi:{doi_part}' if doi_part else '') + '.'
            elif add.startswith('. [Online]'):
                title_venue = body + add
            else:
                title_venue = body + add + '.'
        new = f'{auth_old}, "{title_venue}'
        if changes and new != text:
            out[k] = dict(text=new, change='; '.join(changes))
    json.dump(out, open(os.path.join(REV, 'refs_fixed.json'), 'w', encoding='utf-8'), indent=0)
    print(len(out), 'references corrected')


if __name__ == '__main__':
    main()
