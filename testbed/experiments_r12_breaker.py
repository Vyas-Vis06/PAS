"""Round 12 follow-up to the telemetry ablation (sensitivity only, nothing is selected from these runs).
(a-nb) the reported loop with the circuit breaker switched off (theta = 1.01, as in variant (b)): (a-nb) vs (b) isolates
per-layer attribution and per-provider estimates from the breaker. W = 25 and W = 100: robustness of the loop-vs-defensive
result to the window. Same scenarios and held-out seeds 300-319 as experiments_r12_telemetry.py; results_r12/breaker.json.
"""
import json, os, time
import numpy as np
from multiprocessing import Pool
import pas_sim as P
import experiments_r12_telemetry as T

POL = {"Loop, per-layer, breaker off (a-nb)": lambda s: P.OptLoop(W=T.W, theta=1.01, seed=s),
       "Loop, per-layer, W=25": lambda s: P.OptLoop(W=25, theta=T.THETA, seed=s),
       "Loop, per-layer, W=100": lambda s: P.OptLoop(W=100, theta=T.THETA, seed=s)}


def one(args):
    sid, pname, s = args
    P.ORACLE_FLAGS = False
    _, lam, kind = T.SCEN[sid]
    res, _ = P.run(POL[pname](s), P.World(lam, kind, 2000), s)
    m = P.summarize(res)
    return sid, pname, s, {k: m[k] for k in T.KEYS}


if __name__ == "__main__":
    t0 = time.time()
    jobs = [(sid, p, s) for sid in T.SCEN for p in POL for s in T.EVAL]
    raw = {}
    with Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        for i, (sid, p, s, m) in enumerate(pool.imap_unordered(one, jobs, chunksize=4)):
            raw.setdefault(sid, {}).setdefault(p, {})[s] = m
            if i % 100 == 0:
                print(f"{i}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    res = {sid: {p: {k: [raw[sid][p][s][k] for s in T.EVAL] for k in T.KEYS} for p in POL} for sid in T.SCEN}
    base = json.load(open(os.path.join(T.OUT, "telemetry.json")))["raw"]
    cmp = {}
    for sid in T.SCEN:
        for a, b in [("Loop, per-layer, breaker off (a-nb)", "Loop, aggregate telemetry (b)"),
                     ("Loop, per-layer telemetry (a)", "Loop, per-layer, breaker off (a-nb)"),
                     ("Loop, per-layer, W=25", "Defensive static"), ("Loop, per-layer, W=100", "Defensive static")]:
            A = res[sid].get(a) or base[sid][a]; B = res[sid].get(b) or base[sid][b]
            cmp[f"{sid} | {a} - {b}"] = {k: T.paired(A[k], B[k]) for k in T.KEYS}
    json.dump(dict(raw=res, paired=cmp), open(os.path.join(T.OUT, "breaker.json"), "w"), indent=1)
    print("written", f"{time.time() - t0:.0f}s")
