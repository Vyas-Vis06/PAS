# Round 12: telemetry ablation, findings (simulation only)

Setup: scenarios S0-S10, held-out seeds 300-319 (20), 2,000 tasks each, every hyperparameter and baseline frozen at the reported values (W = 50, theta = 0.4; tuned static `CSS r=1 fb=0 gate=1`; defensive static `CSS r=3 fb=1 gate=1`). Nothing was tuned or changed when the loop lost. pas_sim.py is untouched. Code: sim/experiments_r12_telemetry.py (design of variant (b) in its docstring), sim/tables_r12_telemetry.py. Data: telemetry.json. Tables: gen_simtelemetry.md (full), gen_simcondensed.md (main text).

Reproduction (step 1): a fresh rerun of experiments.py and experiments_ext.py in a scratch copy reproduces the stored results.json and ext.json exactly (max abs difference 0.0 in success, cost and p95 for every row), and the loop, defensive and tuned rows recomputed by the new script match them exactly in all 11 scenarios. No mismatch.

Variants: (a) loop with per-layer spans (reported); (b) same optimiser fed only per-task success, latency, cost: one pooled fault-rate estimate, no attribution, no breaker; (b0) as (b) with fault rates fixed at the prior; (c) the loop's initial configuration never revised (`CSS r=2 fb=1 gate=1`).

## What the data show

1. Per-layer telemetry beats aggregate telemetry, but by small margins. Loop (a) minus (b), utility (success - 0.002 x cost): significantly higher in 7 of 11 scenarios (S1, S3, S5, S6, S7, S8, S9; 4 survive Bonferroni: S1, S3, S5, S9), significantly lower in none. Effects: success +0.1 to +1.3 points (significant in 10 of 11; S7 only is not), largest in S3 (+0.013). Utility gains +0.001 to +0.012. Cost is mixed: lower for (a) in S1 (-4.0), S5 (-1.9), S9 (-4.3), higher in S3 (+4.0, (a) buys success there) and not significant elsewhere. In S0, S2, S4, S10 the two are indistinguishable on utility.
2. The version of (b) that keeps fault rates at their prior (b0) is closer to (a): (a) wins utility in 3 of 11 (S1, S5, S9) and loses in 1 (S10, nominally). So the size of the telemetry effect depends on how the aggregate-only loop is built; (b) and (b0) bracket two simple choices, not all possible aggregate estimators. A latency-based estimator was not tried.
3. Loop (a) does not beat the defensive static configuration. Utility: higher in 1 of 11 (S3, +0.0036 [+0.0013, +0.0060]), lower in 9 (S1, S2, S4-S10), no difference in S0. Success is lower than defensive in 10 of 11 scenarios (by 0.2 to 1.1 points) and higher only in S3 (+1.6 points, at +6.4 cost units). The loop is cheaper than defensive only in S0 (-6.1 cost units) and about equal in S9; it is more expensive in S1, S3, S4, S5, S10. The loop meets the 0.92 success SLO in the same scenarios as defensive except S1 (0.923 vs 0.931, both pass), S4 (both fail) and S5 (0.917, fails; defensive 0.925 passes).
4. Telemetry-off (c) is as good as or better than the loop on most scenarios. (a) is significantly worse than (c) on utility in 9 of 11 and better in 1 (S3). (c) is nearly the same configuration as defensive (2 vs 3 retries), and defensive wins in almost the same scenarios. In this testbed the reported loop's gain over its own starting point is concentrated in S3 (silent drift plus a degraded backup provider and persistent schema drift), where a fixed configuration cannot adapt.
5. Against the tuned static configuration (cheapest gated, calibrated on calm data) the loop is better on utility in 8 of 11 scenarios and worse in none, at higher cost (10 of 11). That comparison is against a weak baseline by construction and should not be quoted as the loop's benefit over practice.
6. Where the loop does save cost (S0: 29.1 vs 35.1 per task) it does so at lower success (0.936 vs 0.948), a trade the utility metric rates as a tie (+0.0008 [-0.0013, +0.0030]).

## Negative results to state

- The loop does not show consistent improvement over a defensive static configuration; it wins 1 scenario and loses 9 on utility. Reviewer 1 point 6 is correct for this testbed.
- The telemetry contribution is real but small in absolute terms (0.1 to 1.3 points of success; at most about 0.012 utility) and depends on the aggregate baseline's construction.
- The loop does not beat its own no-telemetry starting configuration in 9 of 11 scenarios.

## Claims the paper may make (simulation-only, 20 seeds, assumed parameters)

- With the decision rule, solver and constants held fixed, removing per-layer attribution lowered utility in 7 of 11 synthetic scenarios and raised it in none; the success difference was 0.1 to 1.3 points.
- Per-layer attribution matters most where faults sit in a specific layer or provider (S1, S5, S9) or where drift needs separating from execution failure (S3); where the defensive baseline already absorbs faults it adds little.
- The loop has a measurable cost in the simulation: against a defensive static configuration it lost on utility in 9 of 11 scenarios and won in one, so the loop is an optional mechanism whose benefit is scenario-dependent.
- The ablation isolates information, not implementation: decision rule and constants identical.

## Claims the paper may not make

- That the loop improves reliability or cost in production, or that the magnitudes transfer to any deployment.
- That the loop is better than defensive static configurations in general, or "consistently" better than anything except the weak tuned baseline.
- That telemetry value generalises beyond the two aggregate constructions tried; that per-layer telemetry is necessary (a static defensive configuration matches or exceeds the loop in most scenarios without any telemetry).
- Any use of the (a)-vs-tuned-static result as evidence of benefit over practice.
- Real-workload or operational-reliability claims (Reviewer 1 point 7): nothing here addresses them.

## Caveats

- 11 scenarios x 6 variants on 20 shared seeds; intervals are uncorrected 95% t-intervals, with Bonferroni (p < 0.05/11) counts given alongside. The scenarios S4-S10 were not used for tuning; S3 was a failure pattern not used for tuning, but the loop was designed with S1-S3 in view.
- Variant (b)'s breaker is off (theta = 1.01, a value in the original tuning grid), since a breaker needs per-provider estimates. Part of the (a)-(b) gap is therefore the breaker's absence and part the lost attribution filter and per-provider fault rates; the two are not separated here.
- Utility uses MU = 0.002 from the paper; conclusions on success and cost are given separately in gen_simtelemetry.md.
