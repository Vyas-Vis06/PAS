"""results_r12/telemetry.json -> results_r12/gen_simtelemetry.md (full, Online Resource) and gen_simcondensed.md (main text)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results_r12")
d = json.load(open(os.path.join(R, "telemetry.json")))
S, PR, C = d["summary"], d["paired"], d["counts"]
NAME = {"S0": "S0 no faults", "S1": "S1 stationary faults (λ = 0.1)", "S2": "S2 provider-A rate-limit storm", "S3": "S3 held-out drift",
        "S4": "S4 silent regression of the strong model", "S5": "S5 transient tool outage", "S6": "S6 poisoned retrieval",
        "S7": "S7 periodic storms", "S8": "S8 slowly rising fault rate", "S9": "S9 correlated model and tool faults",
        "S10": "S10 shared quota with a noisy neighbor"}
A, B, B0, CN = ("Loop, per-layer telemetry (a)", "Loop, aggregate telemetry (b)", "Loop, aggregate, prior fault rates (b0)", "Loop, no telemetry (c)")
DEF, TUN = "Defensive static", "Tuned static"
sg = lambda x: f"{x:+.3f}"
def ci(r, k, f="{:+.3f}"): return f"{f.format(r[k]['mean'])} [{f.format(r[k]['lo'])}, {f.format(r[k]['hi'])}]"
def cnt(base, crit): return f"{len(C[base][crit + '_ci_wins'])} of 11 (Bonferroni {len(C[base][crit + '_bonf_wins'])})"

rows = ["::table tab:simtelemetry | Telemetry ablation of the optimization loop on the 20 held-out seeds (300-319; 2,000 tasks each; mean ± standard deviation across seeds), "
        "scenarios S0-S10, all parameters and hyperparameters frozen at the reported values. (a) is the reported loop. (b) is the same optimiser fed only end-to-end task records "
        "(success, total latency, total cost; no span, provider, layer or fault-type attribution; one pooled fault-rate estimate; no circuit breaker). (b0) is (b) with fault rates held at their prior. "
        "(c) is the loop's own initial configuration (cheap model for easy tasks, strong for the rest, 2 retries, fallback, gate), never revised. "
        "Tuned static is the cheapest gated configuration of the calibration run. Cost is in model-price units. Synthetic data; parameters in {app:appsim}",
        "Scenario | Policy | Success | Cost / task | p95 latency (s)"]
for sid in S:
    for p in (DEF, TUN, CN, B0, B, A):
        m = S[sid][p]
        rows.append(f"{NAME[sid]} | {p} | {m['success'][0]:.3f} ± {m['success'][1]:.3f} | {m['cost'][0]:.1f} ± {m['cost'][1]:.1f} | {m['p95'][0]:.1f}")
rows.append("::end")
rows += ["::table tab:simtelpaired | Paired differences over the 20 held-out seeds (95% confidence interval from a paired t-test): reported loop (a) minus the baseline. "
         "Utility is success minus 0.002 times cost, the loop's own objective. Positive success and utility differences and negative cost differences favor the loop. Synthetic data",
         "Scenario | Baseline | Δ success [95% CI] | Δ cost / task [95% CI] | Δ utility [95% CI]"]
for sid in S:
    for base in (B, B0, CN, DEF, TUN):
        r = PR[f"{sid} | a - {base}"]
        rows.append(f"{NAME[sid]} | {base} | {ci(r, 'success')} | {ci(r, 'cost', '{:+.1f}')} | {ci(r, 'utility', '{:+.4f}')}")
rows.append("::end")
rows += ["::table tab:simtelcount | Number of the 11 scenarios in which the reported loop (a) is significantly better than the baseline (95% interval of the paired difference excludes zero; in brackets, the count at p < 0.05/11) and in which it is significantly worse. Synthetic data",
         "Baseline | Utility better | Utility worse | Success higher | Success lower | Cost lower | Cost higher"]
for base in (B, B0, CN, DEF, TUN):
    c = C[base]
    f = lambda k: f"{len(c[k + '_ci_wins'])} ({len(c[k + '_bonf_wins'])})"
    g = lambda k: f"{len(c[k + '_ci_losses'])} ({len(c[k + '_bonf_losses'])})"
    rows.append(f"{base} | {f('utility')} | {g('utility')} | {f('success')} | {g('success')} | {f('cost')} | {g('cost')}")
rows.append("::end")
open(os.path.join(R, "gen_simtelemetry.md"), "w", encoding="utf-8").write("\n".join(rows) + "\n")

c = ["::table tab:simcondensed | Is per-layer telemetry what the loop needs? Simulation only; 20 held-out seeds, 2,000 tasks each, all settings frozen. "
     "Success / cost per task (model-price units) for the defensive static configuration, the reported loop with per-layer telemetry, and the same loop fed only end-to-end outcomes, cost and latency (no layer attribution). "
     "Last two columns: paired difference in utility (success minus 0.002 times cost), loop minus comparator, with the 95% interval; positive favors the loop. "
     f"Against the aggregate-telemetry loop the per-layer loop has higher utility in {len(C[B]['utility_ci_wins'])} of 11 scenarios and lower in {len(C[B]['utility_ci_losses'])}; "
     f"against the defensive static configuration it has higher utility in {len(C[DEF]['utility_ci_wins'])} and lower in {len(C[DEF]['utility_ci_losses'])}. Parameters in {{app:appsim}}",
     "Scenario | Defensive static | Loop, per-layer | Loop, aggregate only | Δ utility, per-layer minus aggregate | Δ utility, per-layer minus defensive"]
for sid in S:
    f = lambda p: f"{S[sid][p]['success'][0]:.3f} / {S[sid][p]['cost'][0]:.1f}"
    c.append(f"{NAME[sid]} | {f(DEF)} | {f(A)} | {f(B)} | {ci(PR[f'{sid} | a - {B}'], 'utility', '{:+.4f}')} | {ci(PR[f'{sid} | a - {DEF}'], 'utility', '{:+.4f}')}")
c.append("::end")
open(os.path.join(R, "gen_simcondensed.md"), "w", encoding="utf-8").write("\n".join(c) + "\n")
print("\n".join(c)); print("\n".join(rows[-8:]))
