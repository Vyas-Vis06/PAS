"""Compare a blind LLM open coding (open_codes.csv: id,category) with the PAS primary-layer labels, using the same metrics and
recovered/split/merged/not-recovered rule as unsupervised.py.
Usage: python compare_open.py [--codes open_codes.csv] [--categories categories.md] [--labels blind_map.tsv] [--out-prefix open_coding]
Default codes/categories location: the scratchpad blind folder. Run only after the coding is finished."""
import argparse, csv, json, os
from unsupervised import compare, md_compare, read_labels

HERE = os.path.dirname(os.path.abspath(__file__))
BLIND = r'scratch\blind'
ap = argparse.ArgumentParser()
ap.add_argument('--codes', default=os.path.join(BLIND, 'open_codes.csv'))
ap.add_argument('--categories', default=os.path.join(BLIND, 'categories.md'))
ap.add_argument('--labels', default=os.path.join(HERE, 'blind_map.tsv'))
ap.add_argument('--label-col', default='primary_layer')
ap.add_argument('--out-prefix', default='open_coding')
ap.add_argument('--outdir', default=HERE)
a = ap.parse_args()
lab = read_labels(a.labels, 'id', a.label_col)
codes = {r['id'].strip(): r['category'].strip() for r in csv.DictReader(open(a.codes, encoding='utf-8-sig'))}
ids = [i for i in lab if i in codes]
missing = sorted(set(lab) - set(codes)); extra = sorted(set(codes) - set(lab))
R = compare([lab[i] for i in ids], [codes[i] for i in ids])
R.update(n_categories=len(set(codes[i] for i in ids)), missing_ids=missing, unknown_ids=extra)
json.dump(R, open(os.path.join(a.outdir, a.out_prefix + '_results.json'), 'w', encoding='utf-8'), indent=1)
L = [f'# Blind LLM open coding vs PAS primary layers', '', f'{len(ids)} studies coded into {R["n_categories"]} categories; '
     f'ids without a code: {len(missing)}; codes with unknown id: {len(extra)}.', '']
L += md_compare('Open-coded categories', R)
if os.path.exists(a.categories):
    L += ['## Category definitions (as written by the coder)', '', open(a.categories, encoding='utf-8').read()]
open(os.path.join(a.outdir, a.out_prefix + '_report.md'), 'w', encoding='utf-8').write('\n'.join(L))
print({k: v['obs'] for k, v in R['metrics'].items()}, {l: v['verdict'] for l, v in R['verdicts'].items()})
