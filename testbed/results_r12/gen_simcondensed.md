::table tab:simcondensed | Is per-layer telemetry what the loop needs? Simulation only; 20 held-out seeds, 2,000 tasks each, all settings frozen. Success / cost per task (model-price units) for the defensive static configuration, the reported loop with per-layer telemetry, and the same loop fed only end-to-end outcomes, cost and latency (no layer attribution). Last two columns: paired difference in utility (success minus 0.002 times cost), loop minus comparator, with the 95% interval; positive favors the loop. Against the aggregate-telemetry loop the per-layer loop has higher utility in 7 of 11 scenarios and lower in 0; against the defensive static configuration it has higher utility in 1 and lower in 9. Parameters in {app:appsim}
Scenario | Defensive static | Loop, per-layer | Loop, aggregate only | Δ utility, per-layer minus aggregate | Δ utility, per-layer minus defensive
S0 no faults | 0.948 / 35.1 | 0.936 / 29.1 | 0.934 / 28.1 | +0.0001 [-0.0010, +0.0011] | +0.0008 [-0.0013, +0.0030]
S1 stationary faults (λ = 0.1) | 0.931 / 36.6 | 0.923 / 40.3 | 0.920 / 44.3 | +0.0111 [+0.0078, +0.0145] | -0.0158 [-0.0178, -0.0137]
S2 provider-A rate-limit storm | 0.940 / 35.9 | 0.930 / 36.9 | 0.928 / 36.7 | +0.0022 [-0.0010, +0.0054] | -0.0114 [-0.0141, -0.0087]
S3 held-out drift | 0.826 / 35.6 | 0.842 / 42.0 | 0.829 / 38.0 | +0.0054 [+0.0033, +0.0075] | +0.0036 [+0.0013, +0.0060]
S4 silent regression of the strong model | 0.903 / 35.5 | 0.901 / 41.9 | 0.900 / 42.6 | +0.0024 [-0.0016, +0.0064] | -0.0150 [-0.0188, -0.0112]
S5 transient tool outage | 0.925 / 35.8 | 0.917 / 38.5 | 0.913 / 40.4 | +0.0076 [+0.0045, +0.0106] | -0.0133 [-0.0163, -0.0103]
S6 poisoned retrieval | 0.933 / 35.7 | 0.927 / 37.3 | 0.924 / 38.3 | +0.0044 [+0.0015, +0.0074] | -0.0095 [-0.0121, -0.0068]
S7 periodic storms | 0.938 / 36.0 | 0.929 / 37.0 | 0.928 / 38.1 | +0.0034 [+0.0001, +0.0068] | -0.0109 [-0.0140, -0.0079]
S8 slowly rising fault rate | 0.939 / 35.6 | 0.930 / 37.0 | 0.928 / 37.8 | +0.0038 [+0.0007, +0.0068] | -0.0118 [-0.0153, -0.0082]
S9 correlated model and tool faults | 0.938 / 35.9 | 0.927 / 35.5 | 0.923 / 39.8 | +0.0122 [+0.0076, +0.0168] | -0.0103 [-0.0126, -0.0080]
S10 shared quota with a noisy neighbor | 0.938 / 36.4 | 0.930 / 39.9 | 0.928 / 37.6 | -0.0030 [-0.0084, +0.0023] | -0.0157 [-0.0189, -0.0125]
::end
