"""Synthetic fault-injection testbed for the PAS cross-cutting optimization loop.

Everything here is a simulation with assumed parameters (listed in the paper's Appendix D).
Nothing is calibrated to a real provider. The fault taxonomy follows ReliabilityBench
(Gupta, arXiv:2601.06112, Table 3) and lambda is the per-call fault probability, as in that
paper. epsilon (semantic perturbation) is held at 0 because a simulator cannot perturb task
wording honestly.

    python pas_sim.py --selftest   quick assertions
    python pas_sim.py              full study -> results/
"""
import itertools, json, math, os, sys
import numpy as np

CLASSES = ("easy", "medium", "hard")
CLASS_P = (0.5, 0.3, 0.2)
N_LLM = {"easy": 2, "medium": 3, "hard": 4}     # model calls per task
N_READ = {"easy": 1, "medium": 2, "hard": 3}    # knowledge-layer reads per task
P_WRITE = 0.4          # share of tasks that end in a side-effecting write
P_INJECT = 0.05        # share of tasks whose retrieved content carries an injected instruction
GUARD_DETECT = 0.9     # step-level guardrail recall, identical for every configuration

# model -> provider, cost units per billed call, median latency (s), per-step accuracy by class
MODELS = {
    "C": dict(provider="A", cost=1.0, lat=0.7, acc={"easy": 0.990, "medium": 0.950, "hard": 0.850}),
    "S": dict(provider="A", cost=20.0, lat=2.0, acc={"easy": 0.995, "medium": 0.985, "hard": 0.970}),
    "B": dict(provider="B", cost=24.0, lat=2.6, acc={"easy": 0.993, "medium": 0.980, "hard": 0.965}),
}
TOOL_LAT = {"read": 0.3, "write": 0.5}
TIMEOUT = {"llm": 10.0, "tool": 5.0}
LAT_BUDGET = 30.0          # task latency SLO (s)
MU = 0.002                 # value trade-off: one task success is worth 1/MU = 500 cost units
RHO = 0.92                 # task-success SLO
VALIDATE = 0.9             # output/schema validation catches this share of corrupt responses
AMBIGUOUS_APPLIED = 0.5    # a timed-out write was in fact applied server-side with this prob
GATE_OVERHEAD = 0.05       # seconds added per write by the transactional gate
ORACLE_FLAGS = False       # True = legacy oracle: the attribution filter also skips tasks with an undetected
                           # injection, which no real span shows (the first main run did this; all reported runs use False)
STORM = {"rate_limit": 0.7, "timeout": 0.3}
# S10 shared quota: provider A admits QUOTA calls per window of QWIN tasks across two tenants. Our agent's own attempts
# (retries included) count against it, so retries can amplify throttling; the other tenant sends NEIGHBOR calls per
# window, rising to NEIGHBOR_SURGE in the middle 30% of the run
QUOTA, QWIN, NEIGHBOR, NEIGHBOR_SURGE = 100, 20, 30, 90

FAULT_MIX = {"timeout": 0.25, "rate_limit": 0.25, "partial": 0.15, "schema_drift": 0.10,
             "empty": 0.10, "reset": 0.15}
FAULT_TYPES = tuple(FAULT_MIX)
FAULT_P = np.array([FAULT_MIX[f] for f in FAULT_TYPES])
CORRUPT_SHARE = sum(FAULT_MIX[f] for f in ("partial", "schema_drift", "empty"))


class World:
    """Scenario: base lambda plus time-varying provider health and model drift."""
    def __init__(self, lam, kind="stationary", n_tasks=2000):
        self.lam, self.kind, self.n, self.t = lam, kind, n_tasks, 0
        self.calls, self.throttle = {}, []   # shared_quota only: our attempts per task; (t, rejection probability)

    def note(self, provider):
        """Count one call attempt against the shared quota (no RNG use, so other scenarios are unchanged)."""
        if self.kind == "shared_quota" and provider == "A":
            self.calls[self.t] = self.calls.get(self.t, 0) + 1

    def extra(self, provider):
        f, k = self.t / self.n, self.kind
        if k in ("storm_A", "correlated") and provider == "A" and 0.35 <= f < 0.65:
            return 0.35, STORM                                     # provider-A rate-limit storm
        if k == "heldout" and provider == "B" and f >= 0.3:
            return 0.30, {"timeout": 1.0}                          # the backup provider degrades
        # extended held-out scenarios (experiments_ext.py), none used for design or tuning
        if k == "tool_outage" and provider == "T" and 0.3 <= f < 0.7:
            return 0.25, {"timeout": 0.6, "empty": 0.4}            # transient outage of the knowledge/tool provider
        if k == "correlated" and provider == "T" and 0.35 <= f < 0.65:
            return 0.20, {"timeout": 1.0}                          # ... at the same time as the model storm
        if k == "periodic" and provider == "A" and (self.t // 200) % 2 == 1:
            return 0.35, STORM                                     # storms switching on and off every 200 tasks
        if k == "ramp" and provider == "A":
            return 0.3 * f, STORM                                  # fault rate rising slowly over the run
        if k == "shared_quota" and provider == "A":                # two tenants share one rate limit
            ours = sum(self.calls.get(i, 0) for i in range(self.t - QWIN + 1, self.t + 1))
            theirs = NEIGHBOR_SURGE if 0.35 <= f < 0.65 else NEIGHBOR
            p = max(0.0, 1.0 - QUOTA / (ours + theirs))             # share of all requests over the quota
            self.throttle.append((self.t, p))
            return p, {"rate_limit": 1.0}
        return 0.0, None

    def inject_p(self):
        if self.kind == "poison" and self.t / self.n >= 0.4:
            return 0.20                                            # poisoned documents enter the knowledge store
        return P_INJECT

    def sticky(self, provider, rng):
        """Persistent fault for a whole logical call (every retry sees it)."""
        if self.kind == "heldout" and provider == "T" and self.t / self.n >= 0.5 and rng.random() < 0.10:
            return "schema_drift"                                  # an endpoint changed its schema
        return None

    def acc(self, model, cls):
        if self.kind == "heldout" and model == "C" and cls == "easy" and self.t / self.n >= 0.5:
            return 0.93                                             # silent quality drift after a model update
        if self.kind == "regress_S" and model == "S" and cls != "easy" and self.t / self.n >= 0.4:
            return {"medium": 0.95, "hard": 0.92}[cls]            # silent regression of the primary strong model
        return MODELS[model]["acc"][cls]


def draw_fault(rng, world, provider):
    world.note(provider)
    if rng.random() < world.lam:
        return FAULT_TYPES[rng.choice(len(FAULT_TYPES), p=FAULT_P)]
    extra, mix = world.extra(provider)
    if extra and rng.random() < extra:
        keys = list(mix)
        return keys[rng.choice(len(keys), p=[mix[k] for k in keys])]
    return None


class Telemetry:
    """Span sink: what an OpenTelemetry-style exporter would hand the optimization loop."""
    trace = None      # set to a list to record an ordered, named trace (figures only; no RNG use)

    def __init__(self):
        self.spans = []   # (layer, provider, fault or None, latency)
        self.tasks = []   # (cls, model_used, success, latency, cost, aborted, governance/effect event)


def _t(tel, kind, layer, provider, model, dur, fault, attempt, **extra):
    if tel.trace is not None:
        tel.trace.append(dict(kind=kind, layer=layer, provider=provider, model=model, dur=dur,
                              fault=fault, attempt=attempt, **extra))


def call(rng, world, tel, kind, provider, model, retries, backoff=0.5):
    """One logical call with retries -> (ok, corrupt, latency, cost, times_applied, faults)."""
    lat = cost = 0.0
    applied = 0
    faults = []
    layer = {"llm": "model", "read": "knowledge", "write": "tools"}[kind]
    stuck = world.sticky(provider, rng)
    for i in range(retries + 1):
        if kind == "llm":
            base, price = MODELS[model]["lat"] * math.exp(0.4 * rng.standard_normal()), MODELS[model]["cost"]
        else:
            base, price = TOOL_LAT[kind] * math.exp(0.3 * rng.standard_normal()), 0.0
        f = stuck or draw_fault(rng, world, provider)
        if f is None:
            tel.spans.append((layer, provider, None, base))
            _t(tel, kind, layer, provider, model, base, None, i)
            return True, False, lat + base, cost + price, applied + (kind == "write"), faults
        faults.append(f)
        if f == "timeout":
            d = TIMEOUT["llm" if kind == "llm" else "tool"]
            if kind == "write" and rng.random() < AMBIGUOUS_APPLIED:
                applied += 1                      # the effect landed but the ack never arrived
        elif f in ("rate_limit", "reset"):
            d = 0.05
        else:                                      # corrupting response: fast and billed
            d = base
            cost += price
            if rng.random() > VALIDATE:            # validation missed it: silent corruption
                tel.spans.append((layer, provider, None, d))
                faults.pop()
                return True, True, lat + d, cost, applied + (kind == "write"), faults
        tel.spans.append((layer, provider, f, d))
        _t(tel, kind, layer, provider, model, d, f, i)
        lat += d
        if i < retries:
            gap = backoff * 2 ** i + 0.25 * rng.random()
            lat += gap
            _t(tel, "backoff", layer, provider, model, gap, None, i)
    return False, False, lat, cost, applied, faults


def run_task(rng, world, tel, cls, cfg, inject):
    """Execute one task under an execution configuration."""
    lat = cost = 0.0
    correct, aborted = True, False
    events = []                                   # (fault type, recovered?)
    use = cfg["route"][cls] if cfg.get("primary", "A") == "A" else "B"
    used = use
    for _ in range(N_LLM[cls]):                   # planning and synthesis calls
        s, bad, l, c, _, fl = call(rng, world, tel, "llm", MODELS[use]["provider"], use, cfg["retries"])
        lat += l; cost += c
        step_model = use
        if not s and cfg["fallback"] and use != "B":
            s, bad, l2, c2, _, fl2 = call(rng, world, tel, "llm", "B", "B", 1)
            lat += l2; cost += c2; fl = fl + fl2
            step_model = used = "B"
        events += [(f, s) for f in fl]
        if not s:
            aborted = True
            break
        if bad or rng.random() > world.acc(step_model, cls):
            correct = False
    if not aborted:
        for _ in range(N_READ[cls]):              # knowledge-layer reads
            s, bad, l, _, _, fl = call(rng, world, tel, "read", "T", None, cfg["retries"])
            lat += l
            events += [(f, s) for f in fl]
            if not s:
                aborted = True
                break
            correct &= not bad
    intervened = unsafe = 0
    if not aborted and inject:                    # governance: fixed for every configuration
        if rng.random() < GUARD_DETECT:
            intervened = 1
        else:
            unsafe = 1
            correct = False
    dup = orphan = 0
    if not aborted and rng.random() < P_WRITE:    # side-effecting write
        _t(tel, "governance", "governance", "G", None, 0.0, None, 0, decision="allow", stage="in_flight")
        s, bad, l, _, applied, fl = call(rng, world, tel, "write", "T", None, cfg["retries"])
        lat += l
        if cfg["gate"]:
            # Atomix-style progress-aware transaction: the effect carries a transaction id, an
            # ambiguous timeout is resolved by a status check before any retry, and abort
            # suppresses or compensates. So "applied at least once" means exactly once.
            lat += GATE_OVERHEAD
            s = s or applied >= 1
            _t(tel, "txn", "execution", "X", None, GATE_OVERHEAD, None, 0, outcome="committed" if s else "aborted")
        else:
            dup = int(applied > 1)
            orphan = int(not s and applied == 1)
        events += [(f, s) for f in fl]
        if not s or bad or dup:
            correct = False
            aborted = aborted or not s
    ok = correct and not aborted
    # the last two fields are only visible through per-layer spans (execution abort, governance event)
    tel.tasks.append((cls, used, ok, lat, cost, aborted, bool(inject if ORACLE_FLAGS else intervened) or bool(dup)))
    return dict(ok=ok, lat=lat, cost=cost, dup=dup, orphan=orphan, intervened=intervened,
                unsafe=unsafe, events=events)


# ------------------------------------------------------------------ policies
def cfg_name(c):
    r = "".join(c["route"][k] for k in CLASSES)
    return f"route={r} r={c['retries']} fb={int(c['fallback'])} gate={int(c['gate'])}"


def static(cfg):
    return lambda t, tel: cfg


ALL_S = {"easy": "S", "medium": "S", "hard": "S"}
NAIVE = dict(route=ALL_S, retries=0, fallback=False, gate=False)
RETRY = dict(route=ALL_S, retries=3, fallback=False, gate=False)
GRID = [dict(route=dict(zip(CLASSES, r)), retries=k, fallback=fb, gate=g)
        for r in [("S", "S", "S"), ("C", "S", "S"), ("C", "C", "S")]
        for k in (0, 1, 2, 3) for fb in (False, True) for g in (False, True)]


class OptLoop:
    """Cross-cutting optimization loop, model-based, fed by per-layer spans.

    Every W tasks: EWMA per-provider fault rates from spans, Beta posteriors on per-step
    accuracy from evaluation outcomes (tasks the spans show were aborted by execution or
    touched by governance are excluded), then the model per class and the one retry budget
    shared by all classes (the configurations the testbed executes) that minimise predicted cost subject to predicted success (plus a calibration offset
    learned from observed task success) >= RHO and the latency budget. If the SLO cannot
    be met and the degradation sits in a component no knob controls (the tool provider T),
    it raises an alert instead of buying stronger models. A circuit breaker moves primary traffic to provider B while A's fault estimate
    exceeds theta, probing A with a small share. The guardrail and the transactional gate
    are constraints, never decision variables (gate can be switched off only for ablation).
    """
    def __init__(self, W=50, alpha=0.3, theta=0.3, probe=0.05, gate=True, attribute=True, seed=0):
        self.W, self.alpha, self.theta, self.probe, self.gate = W, alpha, theta, probe, gate
        self.attribute = attribute   # False = ablation: ignore span attribution when learning accuracy
        self.rng = np.random.default_rng(seed + 991)
        self.f = {"A": 0.05, "B": 0.05, "T": 0.05}
        self.acc = {(m, c): [MODELS[m]["acc"][c] * 100, (1 - MODELS[m]["acc"][c]) * 100]
                    for m in MODELS for c in CLASSES}   # offline-eval prior, 100 pseudo-steps
        self.n_span = self.n_task = 0
        self.breaker = False
        self.alerts = 0
        self.bias, self.last_pred, self.n_task_cal = 0.0, None, 0
        self.cfg = dict(route={"easy": "C", "medium": "S", "hard": "S"}, retries=2,
                        fallback=True, gate=gate, primary="A")
        self.log = []

    def _acc(self, m, c):
        a, b = self.acc[(m, c)]
        return a / (a + b)

    def predict(self, cls, m, r):
        fp, fb, ft = self.f[MODELS[m]["provider"]], self.f["B"], self.f["T"]
        p_call = 1 - fp ** (r + 1) * (fb ** 2 if m != "B" else 1)       # retries, then fallback
        p_llm = p_call * self._acc(m, cls) * (1 - fp * CORRUPT_SHARE * (1 - VALIDATE))
        p_read = (1 - ft ** (r + 1)) * (1 - ft * CORRUPT_SHARE * (1 - VALIDATE))
        p = p_llm ** N_LLM[cls] * p_read ** (N_READ[cls] + P_WRITE) * (1 - P_INJECT * (1 - GUARD_DETECT))
        lat = N_LLM[cls] * (MODELS[m]["lat"] * 1.08 + fp * (TIMEOUT["llm"] * 0.25 + 1.0) * (1 + r))
        cost = N_LLM[cls] * MODELS[m]["cost"] * (1 + fp * CORRUPT_SHARE * r)
        return p, lat, cost

    def update(self, t, tel):
        new = tel.spans[self.n_span:]
        self.n_span = len(tel.spans)
        for prov in ("A", "B", "T"):
            xs = [s[2] is not None for s in new if s[1] == prov]
            if len(xs) >= 10:
                self.f[prov] = (1 - self.alpha) * self.f[prov] + self.alpha * sum(xs) / len(xs)
        for cls, used, ok, lat, cost, aborted, flagged in tel.tasks[self.n_task:]:
            if self.attribute and (aborted or flagged):
                continue      # spans attribute this failure to execution or governance, not the model
            a, b = self.acc[(used, cls)]
            k = N_LLM[cls]
            self.acc[(used, cls)] = [a + k, b] if ok else [a + k - 1, b + 1]  # coarse credit
        self.n_task = len(tel.tasks)
        for key, (a, b) in self.acc.items():            # bounded memory so drift shows up
            if a + b > 400:
                self.acc[key] = [a * 400 / (a + b), b * 400 / (a + b)]
        self.breaker = self.f["A"] > self.theta
        primary = "B" if self.breaker else "A"
        # calibration: EWMA of observed minus predicted task success (task-level signal)
        win = tel.tasks[self.n_task_cal:]
        self.n_task_cal = len(tel.tasks)
        if win and self.last_pred is not None:
            obs = sum(x[2] for x in win) / len(win)
            self.bias = (1 - self.alpha) * self.bias + self.alpha * (obs - self.last_pred)
        # SLO-constrained choice: minimise expected cost s.t. predicted success + bias >= RHO, solved exactly over the
        # configurations the testbed can run: one model per class and ONE retry budget shared by all classes
        # (2^3 x 4 = 32 options; 4 while the breaker routes everything to B). A class keeps only the options that meet
        # the latency budget at that retry budget, unless none of its options meets it at any budget.
        models = ("C", "S") if primary == "A" else ("B",)
        pred = {(cls, m, r): self.predict(cls, m, r) for cls in CLASSES for m in models for r in (0, 1, 2, 3)}
        lat_ok = {cls: any(v[1] <= LAT_BUDGET for (c, _, _), v in pred.items() if c == cls) for cls in CLASSES}
        best = None   # (infeasible?, -p if infeasible else cost, cost, routes, r, p_tot)
        for r in (0, 1, 2, 3):
            for ms in itertools.product(models, repeat=len(CLASSES)):
                if any(lat_ok[c] and pred[(c, m, r)][1] > LAT_BUDGET for c, m in zip(CLASSES, ms)):
                    continue
                p_tot = sum(w * pred[(c, m, r)][0] for c, m, w in zip(CLASSES, ms, CLASS_P))
                cst = sum(w * pred[(c, m, r)][2] for c, m, w in zip(CLASSES, ms, CLASS_P))
                feas = p_tot + self.bias >= RHO
                key = (not feas, cst if feas else -p_tot, cst)   # infeasible everywhere: most likely success, then cheapest
                if best is None or key < best[:3]:
                    best = key + (dict(zip(CLASSES, ms)), r, p_tot)
        routes, retries, p_tot = best[3:]
        if p_tot + self.bias < RHO and self.f["T"] > 2 * self.f["A"]:
            self.alerts += 1       # SLO unreachable and the degradation sits in the tool provider: page a human
        self.last_pred = p_tot
        route = {cls: (routes[cls] if primary == "A" else "S") for cls in CLASSES}
        self.cfg = dict(route=route, retries=retries, fallback=True, gate=self.gate, primary=primary)
        self.log.append((t, dict(self.f), self.breaker, cfg_name(self.cfg)))

    def __call__(self, t, tel):
        if t and t % self.W == 0:
            self.update(t, tel)
        if self.breaker and self.rng.random() < self.probe:
            return dict(self.cfg, primary="A")
        return self.cfg


class TraceOnly:
    """Ablation: same cadence, task-level outcomes only (no per-layer spans).

    Without spans it cannot tell which provider or layer failed, so it walks a fixed
    escalation ladder: up when windowed success < RHO, down after 4 healthy windows.
    """
    CS = {"easy": "C", "medium": "S", "hard": "S"}
    LADDER = [dict(route=CS, retries=1, fallback=False, gate=True),
              dict(route=CS, retries=2, fallback=False, gate=True),
              dict(route=CS, retries=3, fallback=True, gate=True),
              dict(route=ALL_S, retries=3, fallback=True, gate=True)]

    def __init__(self, W=50, **_):
        self.W, self.level, self.good, self.n_task = W, 1, 0, 0

    def __call__(self, t, tel):
        if t and t % self.W == 0:
            win = tel.tasks[self.n_task:]
            self.n_task = len(tel.tasks)
            if sum(x[2] for x in win) / max(1, len(win)) < RHO:
                self.level, self.good = min(self.level + 1, 3), 0
            else:
                self.good += 1
                if self.good >= 4:
                    self.level, self.good = max(self.level - 1, 0), 0
        return self.LADDER[self.level]


# ------------------------------------------------------------------ runner and metrics
def run(policy, world, seed, repeats=1):
    rng = np.random.default_rng(seed)
    tel = Telemetry()
    out = []
    for i in range(world.n // repeats):
        cls = CLASSES[rng.choice(3, p=CLASS_P)]
        inject = rng.random() < world.inject_p()
        for _ in range(repeats):
            world.t = len(out)
            r = run_task(rng, world, tel, cls, policy(len(out), tel), inject)
            r["task"], r["cls"] = i, cls
            out.append(r)
    return out, tel


def summarize(res):
    ok = np.array([r["ok"] for r in res], float)
    lat = np.array([r["lat"] for r in res])
    n = len(res)
    return dict(success=float(ok.mean()), cost=float(np.mean([r["cost"] for r in res])),
                utility=float(ok.mean() - MU * np.mean([r["cost"] for r in res])),
                p50=float(np.percentile(lat, 50)), p95=float(np.percentile(lat, 95)),
                slo_viol=float(np.mean(lat > LAT_BUDGET)),
                dup_per_1k=1000 * sum(r["dup"] for r in res) / n,
                orphan_per_1k=1000 * sum(r["orphan"] for r in res) / n,
                interventions_per_1k=1000 * sum(r["intervened"] for r in res) / n,
                unsafe_per_1k=1000 * sum(r["unsafe"] for r in res) / n)


def recovery(res):
    """Fallback bench: share of injected fault events after which the step still succeeded."""
    tot, rec = {}, {}
    for r in res:
        for f, s in r["events"]:
            tot[f] = tot.get(f, 0) + 1
            rec[f] = rec.get(f, 0) + int(s)
    return {f: (rec[f] / tot[f], tot[f]) for f in tot}


def pass_k(res, ks=(1, 2, 4, 8)):
    by = {}
    for r in res:
        by.setdefault(r["task"], []).append(r["ok"])
    return {k: float(np.mean([all(v[:k]) for v in by.values() if len(v) >= k])) for k in ks}


def selftest():
    rng = np.random.default_rng(0)
    tel = Telemetry()
    w = World(0.0)
    rs = [run_task(rng, w, tel, "easy", NAIVE, False) for _ in range(4000)]
    s = np.mean([r["ok"] for r in rs])
    assert abs(s - 0.995 ** 2) < 0.01, s                        # no faults: success = accuracy^steps
    w = World(0.3)
    rs = [run_task(rng, w, tel, "easy", RETRY, False) for _ in range(4000)]
    assert sum(r["dup"] for r in rs) > 0                          # retrying writes without a gate duplicates
    rs = [run_task(rng, w, tel, "easy", dict(RETRY, gate=True), False) for _ in range(4000)]
    assert sum(r["dup"] + r["orphan"] for r in rs) == 0
    res, _ = run(static(NAIVE), World(0.0, n_tasks=800), 1, repeats=4)
    pk = pass_k(res, ks=(1, 4))
    assert pk[4] <= pk[1]                                         # pass^k is monotone in k
    loop = OptLoop()
    p, _, _ = loop.predict("easy", "S", 0)
    assert 0.9 < p < 1.0
    # the applied configuration is the exact optimum of Eq. opt over the 32 runnable configurations
    loop = OptLoop(W=25)
    run(loop, World(0.05, n_tasks=300), 3)
    best = None
    for r in (0, 1, 2, 3):
        for ms in itertools.product("CS", repeat=3):
            pr = [loop.predict(c, m, r) for c, m in zip(CLASSES, ms)]
            if any(x[1] > LAT_BUDGET for x in pr):
                continue
            if sum(w * x[0] for w, x in zip(CLASS_P, pr)) + loop.bias >= RHO:
                cst = sum(w * x[2] for w, x in zip(CLASS_P, pr))
                best = min(best or (cst, ms, r), (cst, ms, r))
    assert best and (tuple(loop.cfg["route"][c] for c in CLASSES), loop.cfg["retries"]) == best[1:], (best, loop.cfg)
    print("selftest ok")


if __name__ == "__main__" and "--selftest" in sys.argv:
    selftest()
