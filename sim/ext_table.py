"""results/ext.json -> content/gen_simext.md (table of the extended held-out scenarios)."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "results", "ext.json")))
POL = ("Tuned static", "Defensive static", "Trace-only tuner", "Opt loop (per-layer)")
rows = ["::table tab:simext | Extended held-out scenarios, never used for design or tuning (20 held-out seeds, 2,000 tasks each; "
        "mean ± standard deviation). Switches: configuration changes per 1,000 tasks. Alerts: decision windows in which the loop "
        f"paged a human (of {2000 // d['frozen']['W'] - 1}). Hindsight: the cheapest static configuration with the transactional gate that met the SLO on these same seeds, an oracle no deployment has; its route gives the model for easy, medium and hard tasks in that order (C = cheap, S = strong), so CSS sends easy tasks to the cheap model and the rest to the strong one. "
        "Synthetic data; parameters in {app:appsim}",
        "Scenario | Policy | Success | Cost / task | p95 latency (s) | Switches / 1k | Alerts"]
for sname, reg in d["regret"].items():
    for p in POL:
        m = d["main"][f"{sname} | {p}"]
        alerts = f"{m['alerts'][0]:.1f}" if p.startswith("Opt") else "n/a"
        rows.append(f"{sname} | {p} | {m['success'][0]:.3f} ± {m['success'][1]:.3f} | {m['cost'][0]:.1f} ± {m['cost'][1]:.1f} | "
                    f"{m['p95'][0]:.1f} | {m['switches_per_1k'][0]:.1f} | {alerts}")
    r, k, fb, g = (x.split("=")[1] for x in reg["hindsight"].split())
    name = f"Hindsight static: {r}, {k} {'retry' if k == '1' else 'retries'}{', fallback' if fb == '1' else ''}{', gate' if g == '1' else ''}"
    if not reg["hindsight_feasible"]:
        name += " (no configuration met the SLO; most successful shown)"
    rows.append(f"{sname} | {name} | {reg['hindsight_success']:.3f} | {reg['hindsight_cost']:.1f} | n/a | n/a | n/a")
rows.append("::end")
open(os.path.join(HERE, "..", "content", "gen_simext.md"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("\n".join(rows[:4]))
