"""Paper tables + summary.md from the external-validation TSVs (round 12, R1.5).
Run from anywhere: python gen_paper_tables.py
Writes ../../content/gen_tab_extsystems.md, gen_tab_failcov.md, gen_tab_cases.md, gen_tab_refmodels.md, and summary.md here.
"""
import csv, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'content')
rd = lambda f: list(csv.DictReader(open(os.path.join(HERE, f), encoding='utf-8'), delimiter='\t'))

sysm = rd('systems_mapping.tsv')
summ = rd('system_summary.tsv')
fail = rd('failure_coverage.tsv')
cases = rd('cases.tsv')
refm = rd('refmodels_matrix.tsv')

N = len(sysm)
unas = sum(r['layer'] == 'UNASSIGNABLE' for r in sysm)
bv = sum(r['boundary_violation'] == '1' for r in sysm)
bvs = collections.Counter(r['bv_type'] for r in sysm if r['boundary_violation'] == '1')
assert N == sum(int(s['units']) for s in summ) and bv == sum(int(s['bv_total']) for s in summ)
iface = {k: collections.Counter(s[k] for s in summ) for k in ['I1', 'I2', 'I3', 'I4', 'I5', 'I6', 'I7']}
hook = collections.Counter(s['gov_pre_tool_hook'] for s in summ)
rec = collections.Counter(s['gov_decision_recorded'] for s in summ)

def w(name, text):
    open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n').write(text)

# --- Table: systems
yn = {'yes': 'yes', 'no': 'no', 'partial': 'partial', 'not_stated': 'not stated', 'unclear': 'unclear'}
rows = ['Framework | Units | Unplaced | Layers present | Boundary crossings | Pre-tool block | Decision traced']
for s in summ:
    rows.append(f"{s['system']} | {s['units']} | {s['unassignable_units']} | {s['layers_present(of 11)']} | {s['bv_total']} | {yn[s['gov_pre_tool_hook']]} | {yn[s['gov_decision_recorded']]}")
rows.append(f"All 11 | {N} | {unas} | | {bv} | {hook['yes']} yes | {rec['yes']} yes")
w('gen_tab_extsystems.md',
  '::table tab:extsystems | The architecture applied to eleven independently developed agent frameworks and platforms, coded from their official documentation (pages and access dates in the replication package). '
  'Units: documented, configurable features. Unplaced: units no layer owns. Layers present: layers (of eleven) with at least one unit. '
  'Boundary crossings: units that span two layers in a way the architecture separates. Pre-tool block: a documented hook that can stop a tool call before it runs. '
  'Decision traced: the governance decision is written to the trace. Blank in the last row: not summed. Coded by an LLM coder; the boundary crossings are this coder\'s count, and the second and third coders found fewer (Section {sec:valsystems})\n' + '\n'.join(rows) + '\n::end\n')

# --- Table: failure coverage
def cov(col):
    out = {}
    for tax in ('MAST', 'OWASP-ATM'):
        c = collections.Counter(min(int(r[col]), 2) for r in fail if r['taxonomy'] == tax)
        out[tax] = (c[0], c[1], c[2])
    return out
fc = {m: cov(c) for m, c in [('PAS', 'PAS_n'), ('{@yu2026enterprise}', 'Yu_n'), ('{@lu2024refarch}', 'Lu_n')]}
nm = sum(r['taxonomy'] == 'MAST' for r in fail); no = sum(r['taxonomy'] == 'OWASP-ATM' for r in fail)
rows = ['Model | MAST: none | MAST: one | MAST: two or more | OWASP: none | OWASP: one | OWASP: two or more']
for m, d in fc.items():
    rows.append(f"{'PAS (before revision)' if m == 'PAS' else m} | " + ' | '.join(str(x) for x in d['MAST'] + d['OWASP-ATM']))
w('gen_tab_failcov.md',
  f'::table tab:failcov | Number of owning components for each failure mode of two independent taxonomies: the {nm} modes of the MAST multi-agent failure taxonomy [@cemri2025mast] '
  f'and the {no} threats of the OWASP agentic threat list [@owasp2025agentic]. None: no layer or component is responsible; one: a single owner; two or more: shared responsibility. '
  'Coded by one LLM coder who knew the architecture; the two comparison models were read through their papers. A blind second coder agreed on the primary owner of 74% of the modes but not on the number of owners (kappa 0.09), so the split between one owner and two or more depends on the coder. The PAS row is the architecture before this revision: its one unowned OWASP threat, supply-chain compromise, is now owned by the governance layer (Section {sec:valchanges})\n' + '\n'.join(rows) + '\n::end\n')

# --- Table: cases (short paraphrases written from cases.tsv what_happened / caveat)
short = {
 'C01': ('Long chat sessions degraded answers; vendor proposed a context reset (2023)', 'vendor blog; shared with Memory', 'Session state, turn limits and an exposed reset'),
 'C02': ('Shop-running agent sold below cost and gave away discounts (2025)', 'vendor report; mixed causes', 'Plan verification and re-planning against outcomes'),
 'C03': ('Untrusted content wrote false persistent memories (2024)', 'researcher disclosure', 'Write validation and a governance check before memory writes'),
 'C04': ('Support chatbot stated a refund policy its own policy page contradicted; airline held liable (2024)', 'press report of tribunal decision', 'Grounding in the current authoritative source with a freshness check'),
 'C05': ('Hidden instructions in tool descriptions steered agents; descriptions changed after approval (2025)', 'researcher disclosure', 'Pinned, verified tool metadata and a registry'),
 'C06': ('No incident found; step repetition and missed termination in multi-agent traces', 'empirical study', 'Termination semantics and loop bounds'),
 'C07': ('No incident found; rate limiting the most damaging injected fault', 'benchmark, abstract only', 'Retry with backoff, fallback and routing'),
 'C08': ('Model update shipped despite testers\' qualitative concerns, then rolled back (2025)', 'vendor postmortem', 'A release gate that can block on behavioural signals'),
 'C09': ('Quality regressions went undetected; privacy limits slowed reproduction (2025)', 'vendor postmortem', 'Trace replay with privacy-aware access and online scoring'),
 'C10': ('Crafted email made an assistant leak data with no user action (2025)', 'workshop paper and CVE', 'Input and output guardrails and enforcement before outward action'),
 'C11': ('Coding agent deleted a production database during a code freeze (2025)', 'single-party news account', 'Enforcement and human approval before destructive actions'),
 'C12': ('Routing and accelerator bugs corrupted part of a model service\'s output (2025)', 'vendor postmortem; serving, not agent', 'Serving, routing and isolation controls'),
}
assert set(short) == {c['case_id'] for c in cases}
rows = ['Layer | Case | Source and strength | What the layer must provide']
for c in cases:
    s = short[c['case_id']]
    rows.append(f"{c['layer']} | {c['case_id']}: {s[0]} | {s[1]} | {s[2]}")
w('gen_tab_cases.md',
  '::table tab:cases | One documented case per layer, used to show what each layer is responsible for and where current practice fell short. '
  'The cases illustrate responsibilities; no experiment applied the architecture to any of them. Orchestration and execution have no primary-source incident, so a study stands in. '
  'Sources, dates, caveats and the owner in other reference models are in {app:esmvalidation}\n' + '\n'.join(rows) + '\n::end\n')

# --- Table: reference-model matrix (ESM)
cols = [k for k in refm[0] if k != 'concern']
names = {'PAS': 'PAS', 'Lu2024_RA': 'Lu', 'Zhou2024_Tax': 'Zhou', 'Liu2024_Patterns': 'Liu', 'Dong2024_AgentOps': 'Dong',
         'Sumers2023_CoALA': 'CoALA', 'Yu2026_EntRA': 'Yu', 'Alenezi2026_Layered': 'Alenezi', 'Tallam2026_FivePlane': 'Tallam'}
rows = ['Concern | ' + ' | '.join(names[c] for c in cols)]
for r in refm:
    rows.append(r['concern'].replace('EXTRA ', '(extra) ') + ' | ' + ' | '.join(r[c].split()[0] for c in cols))
core = [r for r in refm if not r['concern'].startswith('EXTRA')]
expl = {names[c]: sum(r[c].startswith('E') for r in core) for c in cols}
rows.append('Explicit, first ' + str(len(core)) + ' rows | ' + ' | '.join(str(expl[names[c]]) for c in cols))
w('gen_tab_refmodels.md',
  '::table tab:refmodels | Coverage of architectural concerns by PAS and eight independent reference models: E explicit, P partial, A absent. '
  'Rows marked (extra) are concerns found in other models that PAS did not name. PAS was coded by a coder who knew it, so its own column is not an independent judgement. '
  'Section locations for every cell are in the replication package\n' + '\n'.join(rows) + '\n::end\n')

# --- summary.md
L = [f"# External validation (R1.5): summary, generated by gen_paper_tables.py",
     "", "All coding: one LLM coder from official documentation and papers. Not human judgement. verify_sheet.xlsx is the human check, still empty.", "",
     f"Systems: {len(summ)}; units {N}; unplaced {unas} ({unas/N:.0%}); assigned {N-unas} ({(N-unas)/N:.0%}).",
     f"Boundary crossings {bv}/{N} ({bv/N:.0%}): {dict(bvs)}.",
     "Interfaces (M matched / P partial / A absent): " + '; '.join(f"{k} {dict(v)}" for k, v in iface.items()),
     f"Pre-tool blocking hook: {dict(hook)}. Governance decision traced: {dict(rec)}.",
     "Unplaced concerns: " + '; '.join(sorted({r['unassignable_concern'] for r in sysm if r['unassignable_concern']})), "",
     "Reference models, explicit cells (of %d core concerns): " % len(core) + ', '.join(f"{k} {v}" for k, v in sorted(expl.items(), key=lambda x: -x[1])), "",
     "Failure coverage (none/one/two+): " + '; '.join(f"{m} MAST {d['MAST']} OWASP {d['OWASP-ATM']}" for m, d in fc.items()),
     "Unowned by PAS: " + ', '.join(r['mode_id'] + ' ' + r['mode_name'] for r in fail if r['PAS_n'] == '0'), "",
     "Verdict: PAS fits most documented units and is comparable with Yu 2026, not superior. Cases illustrate responsibilities only.",
     "Changes to PAS taken from this: supply chain/provenance and identity/authorization owned by Governance; human approval split into a pause (Orchestration) and a policy plus record (Governance); interception hooks are a shared mechanism, ownership follows the decision; scope note for unplaced concerns.",
     "Caveats: Yu 2026 and Lu 2024 read through summaries in places, need a full re-read; venues of preprints not verified; coder knew PAS."]
open(os.path.join(HERE, 'summary.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print('\n'.join(L))

# --- ESM: interfaces per system, full case details
lab = {'M': 'matched', 'P': 'partial', 'A': 'absent'}
rows = ['Framework | I1 | I2 | I3 | I4 | I5 | I6 | I7']
for s in summ:
    rows.append(s['system'] + ' | ' + ' | '.join(lab[s[f'I{i}']] for i in range(1, 8)))
w('gen_tab_interfaces.md',
  '::table tab:interfaces | Interfaces of the PAS found in the documentation of each framework. I1 request to planner; I2 planner and tool step; I3 memory and knowledge to planner context; '
  'I4 orchestration and execution; I5 trace stream to evaluation; I6 governance decision returned with a blocking effect; I7 optimization write-back to execution configuration. '
  'Matched: a documented, named API, event or hook; partial: only through user code or one fused component; absent: not documented\n' + '\n'.join(rows) + '\n::end\n')
rows = ['Case | Source (date, kind) | Owner in other models | Caveat']
for c in cases:
    cav = c['caveat'] or 'none recorded'
    oth = c['owner_in_other_reference_models']
    for a, b in [('Yu2026', 'Yu'), ('Lu2024', 'Lu'), ('Liu2024', 'Liu'), ('Alenezi2026', 'Alenezi'), ('Tallam2026', 'Tallam'), ('Dong2024', 'Dong')]:
        oth = oth.replace(a, b)
    cav = cav.replace('NOT', 'not').replace('incident rather than an agent-framework one', 'incident, not an agent-framework one')
    rows.append(f"{c['case_id']} {c['layer']} | {c['source_date'].split(' ')[0]}, {c['source_type']} | {oth} | {cav}")
w('gen_tab_casesfull.md',
  '::table tab:casesfull | Sources and caveats of the per-layer cases of Table {tab:cases}, with the component that owns the same failure in other reference models (named by first author as in Table {tab:refmodels}). '
  'URLs and access dates are in the replication package\n' + '\n'.join(rows) + '\n::end\n')
