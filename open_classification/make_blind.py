"""Build the blind open-coding input (299 primary studies, shuffled, neutral ids) + id map. Usage: python make_blind.py"""
import csv, json, random, re, os
P = r'..\prisma'
OUT = r'scratch\blind'
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [r for r in csv.DictReader(open(P + r'\included.csv', encoding='utf-8')) if r['type'] != 'P']
assert len(rows) == json.load(open(P + r'\counts.json'))['n_primary'] == 299
full = {x['key']: x for x in json.load(open(P + r'\included_full.json', encoding='utf-8'))}
random.Random(20261204).shuffle(rows)
blind, tsv = [], ['id\tkey\tprimary_layer\tany_layers\tarm\tyear']
for i, r in enumerate(rows, 1):
    f = full[r['key']]
    title = re.search(r'["\u201c](.+?)[,.]?["\u201d]', f['reftext']).group(1).strip()  # title = quoted part of the reference text
    ab = re.sub(r'\s+', ' ', f['abstract'] or '').strip() or '(no abstract)'
    bid = f'B{i:03d}'
    blind.append(f'### {bid}\nTitle: {title}\nAbstract: {ab}\n\n')
    L = r['layers'].split(',')
    tsv.append(f"{bid}\t{r['key']}\t{L[0]}\t{','.join(L)}\t{r['arm']}\t{r['year']}")
open(OUT + r'\studies.txt', 'w', encoding='utf-8', newline='\n').write(''.join(blind))
open(HERE + r'\blind_map.tsv', 'w', encoding='utf-8', newline='\n').write('\n'.join(tsv) + '\n')
print(len(blind), sum('(no abstract)' in b for b in blind))
