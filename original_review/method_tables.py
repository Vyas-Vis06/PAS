"""Search-strategy tables of the review methodology, generated from search_log.json (the executed queries).

Outputs ../content/gen_tab_searchstrings.md (block C strings, hits and UTC execution time per database and layer)
and ../content/gen_tab_searchexec.md (interface, fields, filters, pagination and execution window per source)."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), 'content')
LAYERS = ['planning', 'memory', 'knowledge', 'tools', 'orchestration', 'evaluation', 'observability', 'production', 'governance']


def block_c(q, db):
    if db == 'arXiv':
        return '(' + re.split(r'\)\s+AND\s+\(', q.split(' AND cat:')[0])[-1].rstrip(')') + ')'
    return '(' + q.rsplit('+ (', 1)[-1].replace(' | ', ' OR ')


def main():
    log = json.load(open(os.path.join(HERE, 'search_log.json'), encoding='utf-8'))
    by = {(r['db'], r['layer'], (r['filters'].get('year') if isinstance(r['filters'], dict) else 'ax')): r for r in log}
    rows = []
    for L in LAYERS:
        a, b, x = by[('Semantic Scholar', L, '2022-2024')], by[('Semantic Scholar', L, '2025-2026')], by[('arXiv', L, 'ax')]
        assert a['retrieved'] == a['reported_total'] and b['retrieved'] == b['reported_total'] and x['retrieved'] == x['reported_total']
        t = lambda r: r['executed_utc'][11:19]  # noqa: E731
        rows.append(' | '.join([L.capitalize(), block_c(a['query'], 'S2'), f'{a["retrieved"]} / {b["retrieved"]}', f'{t(a)} / {t(b)}',
                                block_c(x['query'], 'arXiv'), str(x['retrieved']), t(x)]))
    s2_total = sum(r['retrieved'] for r in log if r['db'] == 'Semantic Scholar')
    ax_total = sum(r['retrieved'] for r in log if r['db'] == 'arXiv')
    t0, t1 = min(r['executed_utc'] for r in log), max(r['executed_utc'] for r in log)
    cap = ('Database-specific search strings and hits, executed on 6 October 2026 (times in UTC). Every query is block A AND block B AND one '
           'layer block C. Semantic Scholar (bulk search, title and abstract): A = ("large language model" OR "large language models" OR LLM '
           'OR LLMs), B = (agent OR agents OR agentic OR "multi-agent"); each query ran twice, for 2022-2024 with at least 100 citations and '
           'for 2025-2026 with at least 40 (hits and times given in that order). arXiv (export API): A in the abstract field (abs:), B and C '
           'in the title field (ti:). Semantic Scholar\'s "|" operator is written OR here')
    open(os.path.join(CONTENT, 'gen_tab_searchstrings.md'), 'w', encoding='utf-8').write(
        f'::table tab:searchstrings | {cap}\n'
        'Layer | Semantic Scholar block C | S2 hits | S2 run (UTC) | arXiv block C | arXiv hits | arXiv run (UTC)\n'
        + '\n'.join(rows) + '\n::end\n')
    ex = [
        ['Semantic Scholar Academic Graph', 'Bulk search API (graph/v1/paper/search/bulk)', 'Title and abstract',
         'fieldsOfStudy = Computer Science; year 2022-2024 with minCitationCount = 100; year 2025-2026 with minCitationCount = 40',
         'Continuation token until exhausted; every response page stored', f'{t0[11:16]}-{t1[11:16]}', f'{s2_total:,} (18 runs)'],
        ['arXiv', 'Export API (export.arxiv.org/api/query)', 'Abstract (block A), title (blocks B and C)',
         'cat:cs.*; submittedDate 2022-01-01 to 2026-09-30; citation floor applied after matching to Semantic Scholar by arXiv id',
         '500 records per page, sorted by submission date, 4 s between pages; every page stored', f'{t0[11:16]}-{t1[11:16]}',
         f'{ax_total:,} (9 runs)'],
        ['Other methods', 'Citation chasing, specifications, targeted searches', 'Full record', 'Same eligibility criteria as database records',
         'Backward and forward chasing from seed surveys and included studies', '30 Sep-6 Oct', '142 assessed'],
    ]
    open(os.path.join(CONTENT, 'gen_tab_searchexec.md'), 'w', encoding='utf-8').write(
        '::table tab:searchexec | Retrieval procedure and filter configuration for each information source. All database searches ran on '
        '6 October 2026 (UTC); the raw response pages, the exact request URLs and the execution times are kept in the replication package\n'
        'Source | Interface | Fields searched | Filters | Retrieval procedure | Run (UTC) | Records\n'
        + '\n'.join(' | '.join(r) for r in ex) + '\n::end\n')
    print('tables written', s2_total, ax_total)


if __name__ == '__main__':
    main()
