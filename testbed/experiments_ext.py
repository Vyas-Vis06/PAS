"""Extended held-out scenarios for the optimization-loop study (reviewer round 7). Writes results/ext.json.

Nothing here is tuned: the static baselines and the loop hyperparameters are read from results/results.json
(the main study), and every scenario below is new. Same 20 held-out seeds as the main study (300-319).
The attribution filter uses only governance events a span would show (P.ORACLE_FLAGS = False); part 4
measures what the main study's oracle flags changed.
"""
import json, os, re, time, itertools
import numpy as np
from scipy import stats
import pas_sim as P

OUT = os.path.join(os.path.dirname(__file__), "results")
EVAL = range(300, 320)
MAIN = json.load(open(os.path.join(OUT, "results.json")))


def parse(name):  # "route=CSS r=1 fb=0 gate=1" -> config dict
    r, k, fb, g = re.match(r"route=(\w+) r=(\d) fb=(\d) gate=(\d)", name).groups()
    return dict(route=dict(zip(P.CLASSES, r)), retries=int(k), fallback=fb == "1", gate=g == "1")


TUNED, DEFENSIVE = parse(MAIN["tuned_static"]), parse(MAIN["defensive_static"])
W, THETA = MAIN["loop_hparams"]["W"], MAIN["loop_hparams"]["theta"]
SCEN = {"S4 silent regression of the strong model": "regress_S",
        "S5 transient tool outage": "tool_outage",
        "S6 poisoned retrieval": "poison",
        "S7 periodic storms": "periodic",
        "S8 slowly rising fault rate": "ramp",
        "S9 correlated model and tool faults": "correlated",
        "S10 shared quota with a noisy neighbor": "shared_quota"}
POL = {"Tuned static": lambda s: P.static(TUNED),
       "Defensive static": lambda s: P.static(DEFENSIVE),
       "Trace-only tuner": lambda s: P.TraceOnly(W=W),
       "Opt loop (per-layer)": lambda s: P.OptLoop(W=W, theta=THETA, seed=s),
       "Opt loop, no layer attribution": lambda s: P.OptLoop(W=W, theta=THETA, attribute=False, seed=s)}


class Watch:
    """Counts configuration switches and the time the policy spends deciding."""
    def __init__(self, pol):
        self.pol, self.last, self.switches, self.secs = pol, None, 0, 0.0

    def __call__(self, t, tel):
        t0 = time.perf_counter()
        cfg = self.pol(t, tel)
        self.secs += time.perf_counter() - t0
        name = P.cfg_name(cfg) + cfg.get("primary", "A")
        self.switches += self.last is not None and name != self.last
        self.last = name
        return cfg


def evaluate(mk, kind, seeds=EVAL, n=2000):
    out = []
    for s in seeds:
        w = Watch(mk(s))
        world = P.World(0.05, kind, n)
        res, _ = P.run(w, world, s)
        m = P.summarize(res)
        surge = [p for t, p in world.throttle if 0.35 * n <= t < 0.65 * n]
        m.update(switches_per_1k=1000 * w.switches / n, ms_per_window=1000 * w.secs / (n / W),
                 alerts=float(getattr(w.pol, "alerts", 0)),
                 throttle_surge=float(np.mean(surge)) if surge else 0.0)   # S10: share of both tenants' calls rejected
        out.append(m)
    return out


P.ORACLE_FLAGS = False
main, raw = {}, {}
for sname, kind in SCEN.items():
    for pname, mk in POL.items():
        ms = raw[(sname, pname)] = evaluate(mk, kind)
        main[f"{sname} | {pname}"] = {k: (float(np.mean([m[k] for m in ms])), float(np.std([m[k] for m in ms], ddof=1)))
                                      for k in ms[0]}
    print("done", sname, flush=True)

paired = {}
for sname, base, metric in itertools.product(SCEN, ("Tuned static", "Defensive static", "Trace-only tuner",
                                                    "Opt loop, no layer attribution"), ("success", "cost", "utility")):
    a = np.array([m[metric] for m in raw[(sname, "Opt loop (per-layer)")]])
    b = np.array([m[metric] for m in raw[(sname, base)]])
    d = a - b
    ci = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d)) if d.std() > 0 else (d.mean(), d.mean())
    paired[f"{sname} | vs {base} | {metric}"] = dict(mean_diff=float(d.mean()), ci95=[float(ci[0]), float(ci[1])])

# regret against the static configuration that is best in hindsight under the loop's own objective (Eq. opt): the
# cheapest of the 48 grid points whose mean success meets the SLO and whose p95 meets the latency budget on the eval
# seeds themselves. It is an oracle no deployed system has. Every grid point is kept in the output.
regret, grid = {}, {}
for sname, kind in SCEN.items():
    rows = []
    for cfg in P.GRID:
        ms = evaluate(lambda s: P.static(cfg), kind)
        rows.append(dict(cfg=P.cfg_name(cfg), **{k: float(np.mean([m[k] for m in ms])) for k in ("success", "cost", "p95")}))
    grid[sname] = rows
    gated = [r for r in rows if r["cfg"].endswith("gate=1")]   # the gate is a governance constraint, as for the loop
    feas = [r for r in gated if r["success"] >= P.RHO and r["p95"] <= P.LAT_BUDGET]
    best = min(feas, key=lambda r: r["cost"]) if feas else max(gated, key=lambda r: r["success"])
    loop, dfn = main[f"{sname} | Opt loop (per-layer)"], main[f"{sname} | Defensive static"]
    regret[sname] = dict(hindsight=best["cfg"], hindsight_feasible=bool(feas), hindsight_success=best["success"],
                         hindsight_cost=best["cost"], loop_success=loop["success"][0], loop_cost=loop["cost"][0],
                         loop_cost_regret=loop["cost"][0] - best["cost"], defensive_cost_regret=dfn["cost"][0] - best["cost"])
    print("regret", sname, json.dumps(regret[sname]), flush=True)

# 4. effect of the oracle attribution flags on the main study's loop numbers
legacy = {}
for sname, (lam, kind) in {"S1 stationary, lambda=0.1": (0.1, "stationary"), "S2 provider-A storm": (0.05, "storm_A"),
                           "S3 held-out drift": (0.05, "heldout")}.items():
    ms = [P.summarize(P.run(P.OptLoop(W=W, theta=THETA, seed=s), P.World(lam, kind, 2000), s)[0]) for s in EVAL]
    pub = MAIN["main"][f"{sname} | Opt loop (per-layer)"]
    legacy[sname] = dict(success=float(np.mean([m["success"] for m in ms])), cost=float(np.mean([m["cost"] for m in ms])),
                         published_success=pub["success"][0], published_cost=pub["cost"][0])
print(json.dumps(legacy, indent=1))

json.dump(dict(main=main, paired=paired, regret=regret, grid=grid, oracle_flag_check=legacy,
               frozen=dict(tuned=MAIN["tuned_static"], defensive=MAIN["defensive_static"], W=W, theta=THETA)),
          open(os.path.join(OUT, "ext.json"), "w"), indent=1)
print("written", os.path.join(OUT, "ext.json"))
