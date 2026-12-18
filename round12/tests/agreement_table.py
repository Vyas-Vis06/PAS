"""content/gen_tab_agreement.md: every automated reproducibility check of the review in one table (paper, Section sec:humanval).
Reads the result files; nothing is typed by hand. All coders are Claude models, so none of this is human agreement."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
J = lambda *p: json.load(open(os.path.join(R, *p), encoding='utf-8'))
la, S, A = J('prisma', 'llm_agreement.json'), J('round12', 'tests', 'stats_r12.json'), J('round12', 'tests', 'agreement_r12.json')
u3, sc = J('round12', 'agreement', 'systems_url', 'coder3_agreement.json'), J('round12', 'search', 'screen_r12_summary.json')
ex, sy, fr, gd, rc = A['extraction_qa'], A['systems'], S['floor_recheck'], A['gold'], sc['recheck']
k = lambda d, kk='kappa', ci='ci': f"{d[kk]:.2f} [{d[ci][0]:.2f}, {d[ci][1]:.2f}]"
pc = lambda x: f"{100 * x:.0f}%"
ac = lambda d: f"{d['ac1']:.2f}" if 'ac1' in d else '-'
P = la['passes']
rows = [
    ('Title-abstract screening, main pool', la['n'], 'Haiku, Sonnet and Opus 5.5, each against the first pass',
     ' / '.join(pc(P[m]['agreement']) for m in ('haiku', 'sonnet', 'opus')), ' / '.join(k(P[m], ci='kappa_ci95') for m in ('haiku', 'sonnet', 'opus')), f"Fleiss {la['fleiss_automated']:.2f}"),
    ('Screening below the citation floor', fr['n'], 'Sonnet 5.5, second run', pc(fr['agree']), k(fr), '-'),
    ('Screening of new records of the coverage search', rc['n'], 'Haiku 5.5 against Sonnet 5.5', pc(rc['agree']), k(rc), f"{rc['ac1']:.2f}"),
    ('Recall reference set', gd['n'], 'Sonnet 5.5, second judge', pc(gd['agree']), k(gd), ac(gd)),
    ('Extraction: primary layer', ex['layer']['n'], 'Sonnet 5.5 from abstracts', pc(ex['layer']['agree']), k(ex['layer']), ac(ex['layer'])),
    ('Extraction: study type', ex['type']['n'], 'Sonnet 5.5 from abstracts', pc(ex['type']['agree']), k(ex['type']), ac(ex['type'])),
    ('Extraction: production properties', ex['layer']['n'], 'Sonnet 5.5 from abstracts', f"mean Jaccard {ex['properties']['mean_jaccard']:.2f}", '-', '-'),
] + [(f'Quality appraisal: {q} ({lab})', ex[q]['n'], 'Sonnet 5.5 from abstracts', pc(ex[q]['agree']), k(ex[q]) + ' (weighted)', ac(ex[q]))
     for q, lab in (('Q2', 'public benchmark or real environment'), ('Q3', 'baselines or ablations'), ('Q5', 'production property measured'))] + [
    ('Framework units: layer', sy['layer']['n'], 'Sonnet 5.5 from the first coder\'s paraphrases', pc(sy['layer']['agree']), k(sy['layer']), ac(sy['layer'])),
    ('Framework units: layer', u3['layer']['n'], 'Sonnet 5.5 after opening each documentation page', pc(u3['layer']['agree']), k(u3['layer']), '-'),
    ('Framework units: boundary crossing', sy['boundary']['n'], 'Sonnet 5.5 from paraphrases', pc(sy['boundary']['agree']), k(sy['boundary']), ac(sy['boundary'])),
    ('Failure modes: primary owner', sy['failure_modes']['n'], 'Sonnet 5.5', pc(sy['failure_modes']['primary_owner_agree']), '-', '-'),
]
out = ['::table tab:agreement | Automated reproducibility checks. In every row both coders are Claude language models, and the second coder worked blind to the first coder\'s decisions; '
       'these figures measure how reproducibly the written criteria are applied and are not agreement between people. Kappa is Cohen\'s kappa with a 95% bootstrap interval; '
       'AC1 is Gwet\'s coefficient, which is not distorted when one category dominates. The second coders of the extraction and appraisal saw abstracts only',
       'Check | n | Second coder | Agreement | Kappa [95% CI] | AC1']
out += [' | '.join(map(str, r)) for r in rows] + ['::end']
open(os.path.join(R, 'content', 'gen_tab_agreement.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
