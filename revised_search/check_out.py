"""python check_out.py NN  -> validates out/batch_NN.csv against batches/batch_NN.txt (prints OK or the problems)"""
import csv, re, sys, os
H = os.path.dirname(os.path.abspath(__file__)); n = sys.argv[1].zfill(2)
rc = sys.argv[1] == 'rc'  # blind re-screen: recheck/recheck_batch.txt -> recheck/out/recheck.csv
bt = os.path.join(H, 'recheck', 'recheck_batch.txt') if rc else os.path.join(H, 'batches', f'batch_{n}.txt')
ids = re.findall(r'^### (N\d{4})$', open(bt, encoding='utf-8').read(), re.M)
rows = list(csv.DictReader(open(os.path.join(H, 'recheck', 'out', 'recheck.csv') if rc else os.path.join(H, 'out', f'batch_{n}.csv'), encoding='utf-8')))
L = {'Interaction','Planning','Memory','Knowledge','Tools','Orchestration','Execution','Evaluation','Observability','Governance','Infrastructure'}
T = {'Method','System','Benchmark','Empirical','Specification'}
P = {'Cost','Latency','Throughput','Reliability','Security','Privacy','Safety','Observability','Interoperability','Memory integrity','Evaluation validity'}
err = []
if [r['record'] for r in rows] != ids: err.append(f'record ids/order differ: {len(rows)} rows vs {len(ids)} records')
for r in rows:
    d, why = r['decision'], r['reason']
    if d == 'include':
        if why != 'IC' or r['layer'] not in L or r['type'] not in T or r['property'] not in P: err.append(f"bad include row {r}")
    elif d == 'exclude':
        if why not in {'EC1','EC2','EC3','EC4','EC5','EC6'} or r['layer'] or r['type'] or r['property']: err.append(f"bad exclude row {r}")
    else: err.append(f'bad decision {r}')
print('OK', len(rows), 'rows,', sum(r['decision'] == 'include' for r in rows), 'includes') if not err else print('\n'.join(err[:20]))
