"""floor_overrides.tsv: the human final decision (round 13) for the sampled below-floor records where it differs from
the automated pass (from human_validation/final_decisions.json). The automated pass coded layer, type and property only
for its own includes, so records the humans included get the same abstract-level coding here, by the LLM coder,
from the abstract (CODES); records they excluded keep the human reason. Usage: python -I make_overrides.py"""
import csv, json, os
import openpyxl
H = os.path.dirname(os.path.abspath(__file__))
HV = os.path.join(H, '..', 'human_validation')
CODES = {  # record: (layer, type, property), abstract-level, same vocabulary as out/batch_*.csv
    'F0226': ('Planning', 'System', 'Reliability'),        # verifier-backed PDDL planning, correctness of plans
    'F0554': ('Memory', 'Method', 'Memory integrity'),      # dual-track fact memory, consolidation and reuse of facts
    'F0793': ('Infrastructure', 'System', 'Throughput'),    # memory-system synthesizer for agentic inference NPUs
    'F1353': ('Knowledge', 'Method', 'Cost'),               # multi-agent RAG workflow against long-context cost
    'F2791': ('Knowledge', 'Method', 'Cost'),               # knowledge exchange with epistemic caching and resource allocation
    'F4510': ('Evaluation', 'Method', 'Evaluation validity'),  # multi-agent debate as faithfulness evaluator
    'F4561': ('Evaluation', 'Benchmark', 'Evaluation validity'),  # mobile-agent benchmark with automated task checking
}
fd = json.load(open(os.path.join(HV, 'final_decisions.json'), encoding='utf-8'))


def reasons(name):
    ws = openpyxl.load_workbook(os.path.join(HV, name), read_only=True)['Screening']
    rows = list(ws.iter_rows(values_only=True)); h = [str(c).strip() for c in rows[0]]
    return {r[h.index('record id')]: r[h.index('reason')] for r in rows[1:] if r[h.index('record id')]}


an = reasons('screening_AN.xlsx')   # consensus = AN on every disagreement; on agreed records both reasons are AN's or VV's
out = []
for c in fd['floor_changes']:
    lay, typ, prop = CODES[c['id']] if c['final'] == 'include' else ('', '', '')
    out.append(dict(record=c['id'], decision=c['final'], reason='IC' if c['final'] == 'include' else an[c['id']], layer=lay, type=typ,
                    property=prop, source=f'human {c["route"]} (round 13); automated pass: {c["auto"]}'))
assert {o['record'] for o in out if o['decision'] == 'include'} == set(CODES)
with open(os.path.join(H, 'floor_overrides.tsv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]), delimiter='\t'); w.writeheader(); w.writerows(out)
print(len(out), 'overrides written')
