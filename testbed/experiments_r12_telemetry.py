"""Round 12: isolating the contribution of per-layer telemetry to the optimization loop. Writes results_r12/.

Frozen: nothing is tuned here. Loop hyperparameters (W, theta), the tuned and defensive static configurations, the
scenarios S0-S10 and the held-out seeds 300-319 are the reported ones (read from results/results.json). pas_sim.py is
not modified; every variant below is built from its classes. Policies, per scenario, on the same seeds:

  (a) Loop, per-layer telemetry   P.OptLoop(W, theta)                    the reported loop
  (b) Loop, aggregate telemetry   AggLoop (below)                        end-to-end outcome only
  (b0) Loop, aggregate, prior     AggLoop(prior_only=True)               sensitivity: fault rates never updated
  (c) Loop, no telemetry          static policy = the loop's initial configuration, never revised
  Defensive static, Tuned static  as in the paper (Tuned = cheapest gated configuration on the calibration run)

How (b) is implemented. AggLoop is the same optimiser as (a): same predict(), same exact solver over the 32 runnable
configurations, same window W, SLO RHO, latency budget, offline-evaluation accuracy prior, Beta memory bound, EWMA
alpha and calibration offset. It differs only in what it is allowed to read. After each window it receives, per task,
(task class, success, total latency, total cost) and nothing else: an empty span list, and every task's
"aborted" and "governance/effect" flags set to False. Hence
  * it cannot see which provider or layer a fault occurred in, so it cannot estimate per-provider fault rates; it
    estimates ONE pooled fault rate, applied to providers A, B and T alike, by inverting its own success model: the
    f in [0, 0.9] at which the predicted task success of the configuration in force equals the observed window success
    (bisection, monotone), smoothed with the same EWMA alpha as (a);
  * it cannot exclude tasks that failed through execution or governance, so every failure is credited to the model's
    accuracy posterior (the existing attribute=False ablation), under the model the loop had routed to (it does not
    see whether a fallback served the request);
  * the circuit breaker and the tool-provider alert need per-provider estimates, so they cannot operate: theta is set
    to 1.01, the value already in the original tuning grid for "breaker off";
  * the transactional gate stays on, as a constraint, like in (a).
Total latency and cost are visible to (b) but its estimator consumes only success; (b0) removes even the pooled
inversion and keeps fault rates at their prior 0.05, so only the success-calibration offset and accuracy posterior
learn. Why this is a fair ablation: the decision rule, the objective, the solver and every constant are byte-identical
to (a); the only change is the information channel, and each piece of information removed is one that a span carries and
an end-to-end record does not (provider, layer, fault type, abort/governance cause). (b) is given a sensible use of the
aggregate (a pooled estimate) so it is not a strawman, and nothing in it was tuned; if it wins or ties, that is reported.
Limits: a different aggregate estimator (e.g. one using latency excess) might do better; (b0) and (b) bracket two
simple choices, not all.

(c) is OptLoop's own initial configuration (route C/S/S, 2 retries, fallback, gate): what the loop applies before its
first update, i.e. the loop with telemetry switched off entirely.

Paired statistics: per scenario, differences over the 20 seeds, 95% t-interval. A comparison counts as significant
when that interval excludes 0; a stricter count uses p < 0.05/11 (Bonferroni over the 11 scenarios).
"Beats" is counted on three pre-declared criteria: utility (success - MU*cost, the loop's own objective), higher
success, lower cost. Utility is the primary one.
"""
import json, os, re, sys, time
import numpy as np
from scipy import stats
from multiprocessing import Pool
import pas_sim as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results_r12")
EVAL = range(300, 320)
MAIN = json.load(open(os.path.join(HERE, "results", "results.json")))


def parse(name):
    r, k, fb, g = re.match(r"route=(\w+) r=(\d) fb=(\d) gate=(\d)", name).groups()
    return dict(route=dict(zip(P.CLASSES, r)), retries=int(k), fallback=fb == "1", gate=g == "1")


TUNED, DEFENSIVE = parse(MAIN["tuned_static"]), parse(MAIN["defensive_static"])
W, THETA = MAIN["loop_hparams"]["W"], MAIN["loop_hparams"]["theta"]
SCEN = {"S0": ("S0 no faults", 0.0, "stationary"), "S1": ("S1 stationary faults (λ = 0.1)", 0.1, "stationary"),
        "S2": ("S2 provider-A rate-limit storm", 0.05, "storm_A"), "S3": ("S3 held-out drift", 0.05, "heldout"),
        "S4": ("S4 silent regression of the strong model", 0.05, "regress_S"),
        "S5": ("S5 transient tool outage", 0.05, "tool_outage"), "S6": ("S6 poisoned retrieval", 0.05, "poison"),
        "S7": ("S7 periodic storms", 0.05, "periodic"), "S8": ("S8 slowly rising fault rate", 0.05, "ramp"),
        "S9": ("S9 correlated model and tool faults", 0.05, "correlated"),
        "S10": ("S10 shared quota with a noisy neighbor", 0.05, "shared_quota")}


class AggLoop(P.OptLoop):
    """Same optimiser as OptLoop, fed only end-to-end task records (see module docstring)."""
    def __init__(self, W=50, seed=0, prior_only=False):
        super().__init__(W=W, theta=1.01, attribute=False, seed=seed)
        self.red, self.seen, self.fpool, self.prior_only = P.Telemetry(), 0, 0.05, prior_only

    def _pred_success(self, f):
        self.f = {"A": f, "B": f, "T": f}
        r, c = self.cfg["retries"], self.cfg["route"]
        return sum(w * self.predict(k, c[k], r)[0] for k, w in zip(P.CLASSES, P.CLASS_P))

    def update(self, t, tel):
        new = tel.tasks[self.seen:]
        self.seen = len(tel.tasks)
        for cls, _used, ok, lat, cost, _ab, _fl in new:      # keep class, outcome, latency, cost only
            self.red.tasks.append((cls, self.cfg["route"][cls], ok, lat, cost, False, False))
        if new and not self.prior_only:
            obs = float(np.mean([x[2] for x in new]))
            lo, hi = 0.0, 0.9
            if obs >= self._pred_success(lo):
                f_inv = 0.0
            elif obs <= self._pred_success(hi):
                f_inv = hi
            else:
                for _ in range(30):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if self._pred_success(mid) > obs else (lo, mid)
                f_inv = (lo + hi) / 2
            self.fpool = (1 - self.alpha) * self.fpool + self.alpha * f_inv
        self.f = {"A": self.fpool, "B": self.fpool, "T": self.fpool}
        super().update(t, self.red)                         # empty span list: per-provider estimates never move
        self.f = {"A": self.fpool, "B": self.fpool, "T": self.fpool}


INITIAL = P.OptLoop().cfg                                    # the loop's configuration before its first update
POL = {"Loop, per-layer telemetry (a)": lambda s: P.OptLoop(W=W, theta=THETA, seed=s),
       "Loop, aggregate telemetry (b)": lambda s: AggLoop(W=W, seed=s),
       "Loop, aggregate, prior fault rates (b0)": lambda s: AggLoop(W=W, seed=s, prior_only=True),
       "Loop, no telemetry (c)": lambda s: P.static(INITIAL),
       "Defensive static": lambda s: P.static(DEFENSIVE),
       "Tuned static": lambda s: P.static(TUNED)}
KEYS = ("success", "cost", "utility", "p95", "slo_viol")


def one(args):
    sid, pname, s = args
    P.ORACLE_FLAGS = False
    _, lam, kind = SCEN[sid]
    pol = POL[pname](s)
    res, _ = P.run(pol, P.World(lam, kind, 2000), s)
    m = P.summarize(res)
    return sid, pname, s, {k: m[k] for k in KEYS}, getattr(pol, "fpool", None)


def paired(a, b):
    d = np.array(a) - np.array(b)
    if d.std() == 0:
        return dict(mean=float(d.mean()), lo=float(d.mean()), hi=float(d.mean()), p=1.0)
    ci = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d))
    return dict(mean=float(d.mean()), lo=float(ci[0]), hi=float(ci[1]), p=float(stats.ttest_rel(a, b).pvalue))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    P.selftest() if "--selftest" in sys.argv else None
    jobs = [(sid, p, s) for sid in SCEN for p in POL for s in EVAL]
    raw = {}
    with Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        for i, (sid, p, s, m, fp) in enumerate(pool.imap_unordered(one, jobs, chunksize=4)):
            raw.setdefault(sid, {}).setdefault(p, {})[s] = m
            if i % 100 == 0:
                print(f"{i}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    res = {sid: {p: {k: [raw[sid][p][s][k] for s in EVAL] for k in KEYS} for p in POL} for sid in SCEN}
    summ = {sid: {p: {k: (float(np.mean(v)), float(np.std(v, ddof=1))) for k, v in d.items()} for p, d in sc.items()}
            for sid, sc in res.items()}
    A = "Loop, per-layer telemetry (a)"
    cmp = {}
    for sid in SCEN:
        for base in [p for p in POL if p != A]:
            cmp[f"{sid} | a - {base}"] = {k: paired(res[sid][A][k], res[sid][base][k]) for k in KEYS}
    # counts of scenarios where (a) beats / loses to a baseline: uncorrected (95% CI excludes 0) and Bonferroni (p < 0.05/11).
    # sign +1: higher is better (utility, success); -1: lower is better (cost)
    def better(r, sign, tag):                       # (a) better than baseline on this metric?
        return (r["lo"] * sign > 0 if sign > 0 else r["hi"] < 0) if tag == "ci" else (r["p"] < 0.05 / 11 and r["mean"] * sign > 0)

    def worse(r, sign, tag):
        return better(r, -sign, tag)

    counts = {}
    for base in [p for p in POL if p != A]:
        c = {}
        for crit, sign in (("utility", 1), ("success", 1), ("cost", -1)):
            for tag in ("ci", "bonf"):
                rs = {sid: cmp[f"{sid} | a - {base}"][crit] for sid in SCEN}
                c[f"{crit}_{tag}_wins"] = [sid for sid, r in rs.items() if better(r, sign, tag)]
                c[f"{crit}_{tag}_losses"] = [sid for sid, r in rs.items() if worse(r, sign, tag)]
        counts[base] = c
    json.dump(dict(frozen=dict(W=W, theta=THETA, tuned=MAIN["tuned_static"], defensive=MAIN["defensive_static"],
                               loop_initial=P.cfg_name(INITIAL), seeds="300-319"),
                   summary=summ, paired=cmp, counts=counts, raw=res),
              open(os.path.join(OUT, "telemetry.json"), "w"), indent=1)
    print("written", OUT, f"{time.time() - t0:.0f}s")
