"""Profile of the reported loop (round 10, exact solver) on the 20 held-out seeds of every scenario: windows with the
breaker open, windows where the latency proxy excluded an option, and the configurations chosen. Reads W and theta from
results/results.json; writes results/loop_profile.json. No RNG is shared with the policy, so the runs are the reported ones."""
import collections, json, os
import pas_sim as P

OUT = os.path.join(os.path.dirname(__file__), "results")
MAIN = json.load(open(os.path.join(OUT, "results.json")))
W, THETA = MAIN["loop_hparams"]["W"], MAIN["loop_hparams"]["theta"]
SCEN = {"S0": (0.0, "stationary"), "S1": (0.1, "stationary"), "S2": (0.05, "storm_A"), "S3": (0.05, "heldout"),
        "S4": (0.05, "regress_S"), "S5": (0.05, "tool_outage"), "S6": (0.05, "poison"), "S7": (0.05, "periodic"),
        "S8": (0.05, "ramp"), "S9": (0.05, "correlated"), "S10": (0.05, "shared_quota")}


class Profiled(P.OptLoop):
    def update(self, t, tel):
        super().update(t, tel)
        primary = "B" if self.breaker else "A"
        models = ("C", "S") if primary == "A" else ("B",)
        self.lat_excl += any(any(self.predict(c, m, r)[1] > P.LAT_BUDGET for m in models for r in range(4)) for c in P.CLASSES)


P.ORACLE_FLAGS = False
prof = {}
for name, (lam, kind) in SCEN.items():
    br = excl = win = 0
    cfgs = collections.Counter()
    for s in range(300, 320):
        pol = Profiled(W=W, theta=THETA, seed=s)
        pol.lat_excl = 0
        P.run(pol, P.World(lam, kind, 2000), s)
        br += sum(b for _, _, b, _ in pol.log)
        excl += pol.lat_excl
        win += len(pol.log)
        cfgs.update(c for _, _, _, c in pol.log)
    prof[name] = dict(windows=win, breaker_open=br, latency_excluded=excl, configs=cfgs.most_common(6))
    print(name, prof[name], flush=True)
json.dump(prof, open(os.path.join(OUT, "loop_profile.json"), "w"), indent=1)
