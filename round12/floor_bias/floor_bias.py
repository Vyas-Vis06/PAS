"""Selection-bias analysis (Ed1, R1.3, R1.12): the cited core (counts.json, 299 primary) against all eligible
below-floor records (round12/floor_screen/out, abstract-level coding). Writes floor_bias.json."""
import csv, glob, json, os, collections
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
C = json.load(open(os.path.join(R, 'prisma', 'counts.json'), encoding='utf-8'))
import sys; sys.path.insert(0, os.path.join(H, '..', 'floor_screen'))
import floor_final  # noqa: E402  automated pass with the human decisions of round 13 applied
rows = floor_final.rows()
assert len(rows) == 5588 and len({r['record'] for r in rows}) == 5588
inc = [r for r in rows if r['decision'] == 'include']
LAY = ['Governance', 'Evaluation', 'Memory', 'Tools', 'Planning', 'Knowledge', 'Orchestration', 'Infrastructure',
       'Execution', 'Observability', 'Interaction']
PROPS = ['Cost', 'Security', 'Evaluation validity', 'Memory integrity', 'Safety', 'Latency', 'Interoperability',
         'Reliability', 'Throughput', 'Observability', 'Privacy']
core_l = {k: C['primary_layer'].get(k, 0) for k in LAY}
core_p = {k: C['props'].get(k, 0) for k in PROPS}            # 'Foundational' (citation route) has no below-floor analogue
core_t = C['type']
fl_l = collections.Counter(r['layer'] for r in inc); fl_p = collections.Counter(r['property'] for r in inc)
fl_t = collections.Counter(r['type'] for r in inc)
def share(d): n = sum(d.values()); return {k: round(v / n, 4) for k, v in d.items()}
comb_l = {k: core_l[k] + fl_l.get(k, 0) for k in LAY}; comb_p = {k: core_p[k] + fl_p.get(k, 0) for k in PROPS}
rank = lambda d: [k for k, _ in sorted(d.items(), key=lambda x: -x[1])]
out = dict(screened=len(rows), eligible=len(inc), eligible_share=round(len(inc) / len(rows), 4),
           reasons=collections.Counter(r['reason'] for r in rows),
           layer=dict(core=core_l, below=dict(fl_l), combined=comb_l, core_share=share(core_l), below_share=share(dict(fl_l))),
           prop=dict(core=core_p, below=dict(fl_p), combined=comb_p, core_share=share(core_p), below_share=share(dict(fl_p))),
           type=dict(core=core_t, below=dict(fl_t)),
           rank=dict(layer_core=rank(core_l), layer_below=rank(dict(fl_l)), layer_comb=rank(comb_l),
                     prop_core=rank(core_p), prop_below=rank(dict(fl_p)), prop_comb=rank(comb_p)))
# principal findings re-tested on core + below-floor
cl, cp = comb_l, comb_p
out['findings'] = {
 'F11 governance largest layer': rank(cl)[0] == 'Governance',
 'F03 observability least-studied populated layer': min((v, k) for k, v in cl.items() if v)[1] == 'Observability',
 'F02 interaction has no primary studies': cl['Interaction'] == 0,
 'F05 cost most targeted property': rank(cp)[0] == 'Cost',
 'F04 methods outnumber systems': core_t['Method'] + fl_t['Method'] > core_t['System'] + fl_t['System'],
 'F14 memory largest functional layer': max(['Planning', 'Memory', 'Knowledge', 'Tools', 'Orchestration', 'Execution'], key=cl.get) == 'Memory'}
json.dump(out, open(os.path.join(H, 'floor_bias.json'), 'w'), indent=1)
for k in ('screened', 'eligible', 'eligible_share'): print(k, out[k])
print('layers core/below:', {k: (core_l[k], fl_l.get(k, 0)) for k in LAY})
print('props core/below:', {k: (core_p[k], fl_p.get(k, 0)) for k in PROPS})
print('types below:', dict(fl_t)); print(out['findings'])
