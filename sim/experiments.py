"""Full study for the optimization-loop section. Writes results/ (json + csv).

Protocol
  * tuned static baseline: cheapest GRID config meeting RHO and the p95 budget on a
    stationary lambda=0.05 calibration run, seeds 0-4 (best static policy in hindsight)
  * loop hyperparameters (W, theta): chosen on dev seeds 0-4 over S1 and S2 only
  * every reported number: held-out seeds 300-319; S3 is a failure pattern never used in tuning
  * attribution filter uses only what a span shows (P.ORACLE_FLAGS = False)
  * loop solves Eq. opt exactly over the 32 runnable configurations (model per class, one shared retry budget)
"""
import json, os, itertools
import numpy as np
from scipy import stats
import pas_sim as P

P.ORACLE_FLAGS = False

OUT = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(OUT, exist_ok=True)
DEV, EVAL = range(0, 5), range(300, 320)   # fresh eval seeds (100-119, 200-219 were used by superseded runs)
SCEN = {"S0 stationary, lambda=0": (0.0, "stationary"),
        "S1 stationary, lambda=0.1": (0.1, "stationary"),
        "S2 provider-A storm": (0.05, "storm_A"),
        "S3 held-out drift": (0.05, "heldout")}


def runs(make_policy, lam, kind, seeds, n=2000):
    out = []
    for s in seeds:
        res, tel = P.run(make_policy(s), P.World(lam, kind, n), s)
        out.append((res, tel))
    return out


# 1. tuned static baseline
calib = []
for cfg in P.GRID:
    ms = [P.summarize(r) for r, _ in runs(lambda s: P.static(cfg), 0.05, "stationary", DEV)]
    calib.append((cfg, np.mean([m["success"] for m in ms]), np.mean([m["cost"] for m in ms]),
                  np.mean([m["p95"] for m in ms])))
feas = [c for c in calib if c[1] >= P.RHO and c[3] <= P.LAT_BUDGET]
TUNED = min(feas, key=lambda c: (c[2], -c[1]))[0]
print("tuned static:", P.cfg_name(TUNED))
# hand-set defensive config a practitioner would likely pick: same routing, max retries, fallback, gate
DEFENSIVE = dict(route=TUNED["route"], retries=3, fallback=True, gate=True)
with open(os.path.join(OUT, "calibration_grid.csv"), "w") as f:
    f.write("config,success,cost,p95\n")
    for cfg, s, c, p in calib:
        f.write(f"{P.cfg_name(cfg)},{s:.4f},{c:.2f},{p:.2f}\n")

# 2. loop hyperparameters on dev seeds (S1 + S2 only); scalarised score used for tuning only
tune = []
for W, theta in itertools.product((25, 50, 100), (0.2, 0.3, 0.4, 1.01)):   # 1.01 = breaker off
    sc = []
    for name in ("S1 stationary, lambda=0.1", "S2 provider-A storm"):
        lam, kind = SCEN[name]
        for r, _ in runs(lambda s: P.OptLoop(W=W, theta=theta, seed=s), lam, kind, DEV):
            m = P.summarize(r)
            sc.append(-m["cost"] / 100 - 10 * max(0.0, P.RHO - m["success"]))   # min cost s.t. SLO
    tune.append(((W, theta), float(np.mean(sc))))
(W_BEST, THETA_BEST), _ = max(tune, key=lambda x: x[1])
print("loop hyperparameters:", W_BEST, THETA_BEST)

POL = {
    "Naive (no retry)": lambda s: P.static(P.NAIVE),
    "Static retries x3": lambda s: P.static(P.RETRY),
    "Tuned static": lambda s: P.static(TUNED),
    "Defensive static": lambda s: P.static(DEFENSIVE),
    "Trace-only tuner": lambda s: P.TraceOnly(W=W_BEST),
    "Opt loop (per-layer)": lambda s: P.OptLoop(W=W_BEST, theta=THETA_BEST, seed=s),
    "Opt loop, no gate": lambda s: P.OptLoop(W=W_BEST, theta=THETA_BEST, gate=False, seed=s),
    "Opt loop, no layer attribution": lambda s: P.OptLoop(W=W_BEST, theta=THETA_BEST, attribute=False, seed=s),
}

# 3. main table on held-out seeds
main, raw, timeline, recov, layers, looplog = {}, {}, {}, {}, {}, {}
for sname, (lam, kind) in SCEN.items():
    for pname, mk in POL.items():
        rs = runs(mk, lam, kind, EVAL)
        ms = [P.summarize(r) for r, _ in rs]
        raw[(sname, pname)] = ms
        main[f"{sname} | {pname}"] = {k: (float(np.mean([m[k] for m in ms])), float(np.std([m[k] for m in ms], ddof=1)))
                                      for k in ms[0]}
        if kind == "storm_A" or kind == "heldout":
            ok = np.array([[x["ok"] for x in r] for r, _ in rs], float).mean(0)
            cost = np.array([[x["cost"] for x in r] for r, _ in rs]).mean(0)
            k = 100
            timeline[f"{sname} | {pname}"] = {
                "success": np.convolve(ok, np.ones(k) / k, "valid")[::20].tolist(),
                "cost": np.convolve(cost, np.ones(k) / k, "valid")[::20].tolist()}
        if sname.startswith("S1"):
            agg = {}
            for r, _ in rs:
                for f, (v, n) in P.recovery(r).items():
                    a = agg.setdefault(f, [0, 0]); a[0] += v * n; a[1] += n
            recov[pname] = {f: (a[0] / a[1], a[1]) for f, a in agg.items()}
        if pname.startswith("Opt loop (") and kind != "stationary":
            cnt = {}
            for _, tel in rs:
                for layer, prov, f, _ in tel.spans:
                    if f is not None:
                        cnt[f"{layer}/{prov}"] = cnt.get(f"{layer}/{prov}", 0) + 1
            tot = sum(cnt.values())
            layers[sname] = {k: v / tot for k, v in sorted(cnt.items())}
            pol = POL[pname](EVAL[0])
            P.run(pol, P.World(lam, kind), EVAL[0])
            looplog[sname] = pol.log
        if pname.startswith("Opt loop ("):
            alerts = []
            for s in EVAL:
                pol = POL[pname](s)
                P.run(pol, P.World(lam, kind), s)
                alerts.append(pol.alerts)
            main[f"{sname} | {pname}"]["alert_windows"] = (float(np.mean(alerts)), float(np.std(alerts, ddof=1)))
    print("done", sname)

# paired comparison: opt loop vs tuned static, per scenario
paired = {}
for sname, base, metric in itertools.product(SCEN, ("Tuned static", "Defensive static", "Trace-only tuner", "Opt loop, no layer attribution"),
                                             ("success", "cost", "utility", "p95", "slo_viol")):
        a = np.array([m[metric] for m in raw[(sname, "Opt loop (per-layer)")]])
        b = np.array([m[metric] for m in raw[(sname, base)]])
        d = a - b
        ci = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d)) if d.std() > 0 else (d.mean(), d.mean())
        paired[f"{sname} | vs {base} | {metric}"] = dict(mean_diff=float(d.mean()), ci95=[float(ci[0]), float(ci[1])],
                                             p=float(stats.ttest_rel(a, b).pvalue) if d.std() > 0 else 1.0)

# 4. pass^k over lambda (stationary), 500 unique tasks x 8 repeats
passk = {}
for lam in (0.0, 0.05, 0.1, 0.2, 0.3):
    for pname in ("Naive (no retry)", "Static retries x3", "Tuned static", "Defensive static", "Opt loop (per-layer)"):
        vals = []
        for s in range(300, 310):
            res, _ = P.run(POL[pname](s), P.World(lam, "stationary", 4000), s, repeats=8)
            vals.append(P.pass_k(res))
        passk[f"{lam} | {pname}"] = {k: float(np.mean([v[k] for v in vals])) for k in (1, 2, 4, 8)}
    print("passk", lam)

json.dump(dict(tuned_static=P.cfg_name(TUNED), defensive_static=P.cfg_name(DEFENSIVE), loop_hparams=dict(W=W_BEST, theta=THETA_BEST),
               tuning=[[list(k), v] for k, v in tune], main=main, paired=paired, passk=passk,
               recovery=recov, layer_faults=layers, timeline=timeline,
               looplog={k: [[t, f, b, c] for t, f, b, c in v] for k, v in looplog.items()}),
          open(os.path.join(OUT, "results.json"), "w"), indent=1)
with open(os.path.join(OUT, "main_table.csv"), "w") as f:
    keys = list(next(iter(main.values())))
    f.write("scenario,policy," + ",".join(f"{k}_mean,{k}_sd" for k in keys) + "\n")
    for name, m in main.items():
        s, p = name.split(" | ")
        f.write(f"{s},{p}," + ",".join(f"{m[k][0]:.4f},{m[k][1]:.4f}" for k in keys) + "\n")
print("written", OUT)
