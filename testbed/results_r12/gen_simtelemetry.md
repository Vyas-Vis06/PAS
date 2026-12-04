::table tab:simtelemetry | Telemetry ablation of the optimization loop on the 20 held-out seeds (300-319; 2,000 tasks each; mean ± standard deviation across seeds), scenarios S0-S10, all parameters and hyperparameters frozen at the reported values. (a) is the reported loop. (b) is the same optimiser fed only end-to-end task records (success, total latency, total cost; no span, provider, layer or fault-type attribution; one pooled fault-rate estimate; no circuit breaker). (b0) is (b) with fault rates held at their prior. (c) is the loop's own initial configuration (cheap model for easy tasks, strong for the rest, 2 retries, fallback, gate), never revised. Tuned static is the cheapest gated configuration of the calibration run. Cost is in model-price units. Synthetic data; parameters in {app:appsim}
Scenario | Policy | Success | Cost / task | p95 latency (s)
S0 no faults | Defensive static | 0.948 ± 0.004 | 35.1 ± 0.8 | 11.1
S0 no faults | Tuned static | 0.948 ± 0.004 | 35.1 ± 0.8 | 11.1
S0 no faults | Loop, no telemetry (c) | 0.948 ± 0.004 | 35.1 ± 0.8 | 11.1
S0 no faults | Loop, aggregate, prior fault rates (b0) | 0.935 ± 0.002 | 28.3 ± 2.9 | 11.0
S0 no faults | Loop, aggregate telemetry (b) | 0.934 ± 0.002 | 28.1 ± 3.1 | 11.0
S0 no faults | Loop, per-layer telemetry (a) | 0.936 ± 0.002 | 29.1 ± 3.6 | 11.0
S1 stationary faults (λ = 0.1) | Defensive static | 0.931 ± 0.006 | 36.6 ± 1.0 | 17.2
S1 stationary faults (λ = 0.1) | Tuned static | 0.892 ± 0.007 | 35.9 ± 0.8 | 16.1
S1 stationary faults (λ = 0.1) | Loop, no telemetry (c) | 0.929 ± 0.006 | 36.7 ± 1.0 | 17.2
S1 stationary faults (λ = 0.1) | Loop, aggregate, prior fault rates (b0) | 0.920 ± 0.004 | 42.4 ± 3.5 | 17.1
S1 stationary faults (λ = 0.1) | Loop, aggregate telemetry (b) | 0.920 ± 0.005 | 44.3 ± 2.6 | 17.2
S1 stationary faults (λ = 0.1) | Loop, per-layer telemetry (a) | 0.923 ± 0.004 | 40.3 ± 3.2 | 17.1
S2 provider-A rate-limit storm | Defensive static | 0.940 ± 0.004 | 35.9 ± 1.0 | 21.6
S2 provider-A rate-limit storm | Tuned static | 0.837 ± 0.008 | 32.4 ± 0.6 | 17.1
S2 provider-A rate-limit storm | Loop, no telemetry (c) | 0.939 ± 0.005 | 36.1 ± 0.9 | 21.2
S2 provider-A rate-limit storm | Loop, aggregate, prior fault rates (b0) | 0.929 ± 0.003 | 35.6 ± 2.2 | 20.6
S2 provider-A rate-limit storm | Loop, aggregate telemetry (b) | 0.928 ± 0.003 | 36.7 ± 2.7 | 20.7
S2 provider-A rate-limit storm | Loop, per-layer telemetry (a) | 0.930 ± 0.003 | 36.9 ± 2.5 | 20.8
S3 held-out drift | Defensive static | 0.826 ± 0.009 | 35.6 ± 0.7 | 14.6
S3 held-out drift | Tuned static | 0.817 ± 0.009 | 35.4 ± 0.8 | 13.3
S3 held-out drift | Loop, no telemetry (c) | 0.825 ± 0.009 | 35.6 ± 0.8 | 13.8
S3 held-out drift | Loop, aggregate, prior fault rates (b0) | 0.837 ± 0.008 | 39.9 ± 3.5 | 14.6
S3 held-out drift | Loop, aggregate telemetry (b) | 0.829 ± 0.012 | 38.0 ± 3.1 | 14.3
S3 held-out drift | Loop, per-layer telemetry (a) | 0.842 ± 0.008 | 42.0 ± 2.6 | 14.7
S4 silent regression of the strong model | Defensive static | 0.903 ± 0.007 | 35.5 ± 0.7 | 13.5
S4 silent regression of the strong model | Tuned static | 0.892 ± 0.008 | 35.4 ± 0.6 | 13.3
S4 silent regression of the strong model | Loop, no telemetry (c) | 0.903 ± 0.007 | 35.5 ± 0.7 | 13.5
S4 silent regression of the strong model | Loop, aggregate, prior fault rates (b0) | 0.901 ± 0.007 | 43.4 ± 3.1 | 13.8
S4 silent regression of the strong model | Loop, aggregate telemetry (b) | 0.900 ± 0.006 | 42.6 ± 4.5 | 13.8
S4 silent regression of the strong model | Loop, per-layer telemetry (a) | 0.901 ± 0.007 | 41.9 ± 4.5 | 13.8
S5 transient tool outage | Defensive static | 0.925 ± 0.006 | 35.8 ± 0.8 | 18.2
S5 transient tool outage | Tuned static | 0.872 ± 0.007 | 35.4 ± 0.6 | 16.8
S5 transient tool outage | Loop, no telemetry (c) | 0.916 ± 0.006 | 35.7 ± 0.7 | 17.9
S5 transient tool outage | Loop, aggregate, prior fault rates (b0) | 0.915 ± 0.004 | 39.6 ± 3.4 | 18.3
S5 transient tool outage | Loop, aggregate telemetry (b) | 0.913 ± 0.004 | 40.4 ± 3.8 | 18.2
S5 transient tool outage | Loop, per-layer telemetry (a) | 0.917 ± 0.004 | 38.5 ± 3.5 | 18.3
S6 poisoned retrieval | Defensive static | 0.933 ± 0.004 | 35.7 ± 0.8 | 13.5
S6 poisoned retrieval | Tuned static | 0.923 ± 0.005 | 35.5 ± 0.9 | 13.3
S6 poisoned retrieval | Loop, no telemetry (c) | 0.933 ± 0.004 | 35.7 ± 0.8 | 13.5
S6 poisoned retrieval | Loop, aggregate, prior fault rates (b0) | 0.926 ± 0.003 | 37.3 ± 2.9 | 13.5
S6 poisoned retrieval | Loop, aggregate telemetry (b) | 0.924 ± 0.003 | 38.3 ± 2.9 | 13.6
S6 poisoned retrieval | Loop, per-layer telemetry (a) | 0.927 ± 0.003 | 37.3 ± 3.6 | 13.5
S7 periodic storms | Defensive static | 0.938 ± 0.005 | 36.0 ± 0.8 | 25.7
S7 periodic storms | Tuned static | 0.775 ± 0.007 | 30.3 ± 0.8 | 19.1
S7 periodic storms | Loop, no telemetry (c) | 0.939 ± 0.005 | 36.5 ± 0.9 | 24.4
S7 periodic storms | Loop, aggregate, prior fault rates (b0) | 0.928 ± 0.003 | 37.1 ± 3.9 | 23.7
S7 periodic storms | Loop, aggregate telemetry (b) | 0.928 ± 0.003 | 38.1 ± 3.2 | 23.7
S7 periodic storms | Loop, per-layer telemetry (a) | 0.929 ± 0.004 | 37.0 ± 2.5 | 23.5
S8 slowly rising fault rate | Defensive static | 0.939 ± 0.006 | 35.6 ± 0.6 | 21.6
S8 slowly rising fault rate | Tuned static | 0.834 ± 0.008 | 32.3 ± 0.7 | 19.0
S8 slowly rising fault rate | Loop, no telemetry (c) | 0.939 ± 0.006 | 35.8 ± 0.6 | 21.3
S8 slowly rising fault rate | Loop, aggregate, prior fault rates (b0) | 0.930 ± 0.003 | 36.7 ± 3.3 | 20.9
S8 slowly rising fault rate | Loop, aggregate telemetry (b) | 0.928 ± 0.004 | 37.8 ± 3.2 | 21.0
S8 slowly rising fault rate | Loop, per-layer telemetry (a) | 0.930 ± 0.004 | 37.0 ± 3.2 | 20.9
S9 correlated model and tool faults | Defensive static | 0.938 ± 0.004 | 35.9 ± 0.7 | 26.0
S9 correlated model and tool faults | Tuned static | 0.820 ± 0.005 | 32.5 ± 0.6 | 18.9
S9 correlated model and tool faults | Loop, no telemetry (c) | 0.933 ± 0.004 | 36.1 ± 0.7 | 24.8
S9 correlated model and tool faults | Loop, aggregate, prior fault rates (b0) | 0.925 ± 0.003 | 40.4 ± 2.7 | 25.6
S9 correlated model and tool faults | Loop, aggregate telemetry (b) | 0.923 ± 0.004 | 39.8 ± 2.9 | 25.6
S9 correlated model and tool faults | Loop, per-layer telemetry (a) | 0.927 ± 0.004 | 35.5 ± 3.2 | 26.1
S10 shared quota with a noisy neighbor | Defensive static | 0.938 ± 0.006 | 36.4 ± 0.8 | 16.5
S10 shared quota with a noisy neighbor | Tuned static | 0.837 ± 0.007 | 32.4 ± 0.7 | 13.1
S10 shared quota with a noisy neighbor | Loop, no telemetry (c) | 0.938 ± 0.005 | 36.7 ± 0.7 | 15.5
S10 shared quota with a noisy neighbor | Loop, aggregate, prior fault rates (b0) | 0.929 ± 0.002 | 36.2 ± 2.8 | 14.8
S10 shared quota with a noisy neighbor | Loop, aggregate telemetry (b) | 0.928 ± 0.003 | 37.6 ± 3.7 | 15.1
S10 shared quota with a noisy neighbor | Loop, per-layer telemetry (a) | 0.930 ± 0.004 | 39.9 ± 2.9 | 15.2
::end
::table tab:simtelpaired | Paired differences over the 20 held-out seeds (95% confidence interval from a paired t-test): reported loop (a) minus the baseline. Utility is success minus 0.002 times cost, the loop's own objective. Positive success and utility differences and negative cost differences favor the loop. Synthetic data
Scenario | Baseline | Δ success [95% CI] | Δ cost / task [95% CI] | Δ utility [95% CI]
S0 no faults | Loop, aggregate telemetry (b) | +0.002 [+0.001, +0.003] | +0.9 [+0.1, +1.7] | +0.0001 [-0.0010, +0.0011]
S0 no faults | Loop, aggregate, prior fault rates (b0) | +0.001 [+0.001, +0.002] | +0.8 [+0.1, +1.4] | -0.0001 [-0.0011, +0.0008]
S0 no faults | Loop, no telemetry (c) | -0.011 [-0.013, -0.010] | -6.1 [-7.6, -4.5] | +0.0008 [-0.0013, +0.0030]
S0 no faults | Defensive static | -0.011 [-0.013, -0.010] | -6.1 [-7.6, -4.5] | +0.0008 [-0.0013, +0.0030]
S0 no faults | Tuned static | -0.011 [-0.013, -0.010] | -6.1 [-7.6, -4.5] | +0.0008 [-0.0013, +0.0030]
S1 stationary faults (λ = 0.1) | Loop, aggregate telemetry (b) | +0.003 [+0.002, +0.004] | -4.0 [-5.5, -2.5] | +0.0111 [+0.0078, +0.0145]
S1 stationary faults (λ = 0.1) | Loop, aggregate, prior fault rates (b0) | +0.002 [+0.002, +0.003] | -2.1 [-3.2, -1.0] | +0.0066 [+0.0042, +0.0091]
S1 stationary faults (λ = 0.1) | Loop, no telemetry (c) | -0.006 [-0.008, -0.004] | +3.6 [+2.2, +5.0] | -0.0134 [-0.0155, -0.0114]
S1 stationary faults (λ = 0.1) | Defensive static | -0.008 [-0.010, -0.006] | +3.7 [+2.3, +5.1] | -0.0158 [-0.0178, -0.0137]
S1 stationary faults (λ = 0.1) | Tuned static | +0.031 [+0.028, +0.033] | +4.4 [+3.0, +5.8] | +0.0221 [+0.0192, +0.0250]
S2 provider-A rate-limit storm | Loop, aggregate telemetry (b) | +0.002 [+0.001, +0.004] | +0.1 [-1.4, +1.7] | +0.0022 [-0.0010, +0.0054]
S2 provider-A rate-limit storm | Loop, aggregate, prior fault rates (b0) | +0.001 [-0.000, +0.002] | +1.3 [+0.2, +2.4] | -0.0019 [-0.0039, +0.0001]
S2 provider-A rate-limit storm | Loop, no telemetry (c) | -0.009 [-0.012, -0.007] | +0.8 [-0.6, +2.2] | -0.0109 [-0.0137, -0.0081]
S2 provider-A rate-limit storm | Defensive static | -0.010 [-0.012, -0.007] | +0.9 [-0.4, +2.3] | -0.0114 [-0.0141, -0.0087]
S2 provider-A rate-limit storm | Tuned static | +0.093 [+0.089, +0.097] | +4.4 [+3.2, +5.7] | +0.0840 [+0.0797, +0.0883]
S3 held-out drift | Loop, aggregate telemetry (b) | +0.013 [+0.011, +0.016] | +4.0 [+2.9, +5.1] | +0.0054 [+0.0033, +0.0075]
S3 held-out drift | Loop, aggregate, prior fault rates (b0) | +0.005 [+0.004, +0.007] | +2.1 [+1.0, +3.2] | +0.0012 [-0.0005, +0.0030]
S3 held-out drift | Loop, no telemetry (c) | +0.017 [+0.014, +0.021] | +6.4 [+5.3, +7.5] | +0.0044 [+0.0004, +0.0084]
S3 held-out drift | Defensive static | +0.016 [+0.015, +0.018] | +6.4 [+5.4, +7.4] | +0.0036 [+0.0013, +0.0060]
S3 held-out drift | Tuned static | +0.025 [+0.021, +0.029] | +6.6 [+5.5, +7.8] | +0.0117 [+0.0076, +0.0158]
S4 silent regression of the strong model | Loop, aggregate telemetry (b) | +0.001 [+0.000, +0.002] | -0.6 [-2.7, +1.4] | +0.0024 [-0.0016, +0.0064]
S4 silent regression of the strong model | Loop, aggregate, prior fault rates (b0) | +0.000 [-0.000, +0.001] | -1.4 [-3.2, +0.4] | +0.0031 [-0.0001, +0.0063]
S4 silent regression of the strong model | Loop, no telemetry (c) | -0.002 [-0.003, -0.001] | +6.4 [+4.2, +8.6] | -0.0148 [-0.0185, -0.0111]
S4 silent regression of the strong model | Defensive static | -0.002 [-0.003, -0.001] | +6.4 [+4.3, +8.6] | -0.0150 [-0.0188, -0.0112]
S4 silent regression of the strong model | Tuned static | +0.009 [+0.007, +0.011] | +6.5 [+4.3, +8.7] | -0.0037 [-0.0083, +0.0008]
S5 transient tool outage | Loop, aggregate telemetry (b) | +0.004 [+0.002, +0.005] | -1.9 [-3.4, -0.4] | +0.0076 [+0.0045, +0.0106]
S5 transient tool outage | Loop, aggregate, prior fault rates (b0) | +0.002 [+0.001, +0.003] | -1.1 [-2.6, +0.5] | +0.0040 [+0.0010, +0.0071]
S5 transient tool outage | Loop, no telemetry (c) | +0.001 [-0.001, +0.003] | +2.8 [+1.1, +4.4] | -0.0047 [-0.0077, -0.0017]
S5 transient tool outage | Defensive static | -0.008 [-0.010, -0.006] | +2.7 [+1.0, +4.4] | -0.0133 [-0.0163, -0.0103]
S5 transient tool outage | Tuned static | +0.045 [+0.042, +0.048] | +3.1 [+1.4, +4.8] | +0.0385 [+0.0344, +0.0426]
S6 poisoned retrieval | Loop, aggregate telemetry (b) | +0.003 [+0.001, +0.004] | -1.0 [-2.4, +0.5] | +0.0044 [+0.0015, +0.0074]
S6 poisoned retrieval | Loop, aggregate, prior fault rates (b0) | +0.000 [-0.000, +0.001] | +0.0 [-0.7, +0.8] | +0.0004 [-0.0008, +0.0016]
S6 poisoned retrieval | Loop, no telemetry (c) | -0.006 [-0.007, -0.005] | +1.6 [-0.1, +3.3] | -0.0092 [-0.0118, -0.0067]
S6 poisoned retrieval | Defensive static | -0.006 [-0.008, -0.005] | +1.6 [-0.1, +3.4] | -0.0095 [-0.0121, -0.0068]
S6 poisoned retrieval | Tuned static | +0.004 [+0.002, +0.006] | +1.8 [+0.1, +3.5] | +0.0003 [-0.0027, +0.0033]
S7 periodic storms | Loop, aggregate telemetry (b) | +0.001 [-0.000, +0.003] | -1.1 [-2.4, +0.3] | +0.0034 [+0.0001, +0.0068]
S7 periodic storms | Loop, aggregate, prior fault rates (b0) | +0.001 [-0.001, +0.002] | -0.1 [-1.4, +1.3] | +0.0010 [-0.0023, +0.0042]
S7 periodic storms | Loop, no telemetry (c) | -0.010 [-0.012, -0.008] | +0.5 [-0.6, +1.5] | -0.0112 [-0.0133, -0.0090]
S7 periodic storms | Defensive static | -0.009 [-0.011, -0.007] | +1.0 [-0.1, +2.0] | -0.0109 [-0.0140, -0.0079]
S7 periodic storms | Tuned static | +0.154 [+0.151, +0.157] | +6.7 [+5.5, +7.9] | +0.1403 [+0.1365, +0.1441]
S8 slowly rising fault rate | Loop, aggregate telemetry (b) | +0.002 [+0.001, +0.004] | -0.7 [-2.0, +0.5] | +0.0038 [+0.0007, +0.0068]
S8 slowly rising fault rate | Loop, aggregate, prior fault rates (b0) | +0.001 [-0.000, +0.002] | +0.3 [-0.9, +1.5] | +0.0001 [-0.0023, +0.0026]
S8 slowly rising fault rate | Loop, no telemetry (c) | -0.009 [-0.011, -0.006] | +1.3 [-0.2, +2.8] | -0.0111 [-0.0144, -0.0077]
S8 slowly rising fault rate | Defensive static | -0.009 [-0.012, -0.006] | +1.4 [-0.1, +2.9] | -0.0118 [-0.0153, -0.0082]
S8 slowly rising fault rate | Tuned static | +0.097 [+0.093, +0.100] | +4.7 [+3.2, +6.1] | +0.0873 [+0.0826, +0.0920]
S9 correlated model and tool faults | Loop, aggregate telemetry (b) | +0.004 [+0.002, +0.006] | -4.3 [-6.0, -2.6] | +0.0122 [+0.0076, +0.0168]
S9 correlated model and tool faults | Loop, aggregate, prior fault rates (b0) | +0.002 [+0.001, +0.004] | -4.9 [-6.0, -3.8] | +0.0119 [+0.0088, +0.0149]
S9 correlated model and tool faults | Loop, no telemetry (c) | -0.006 [-0.008, -0.004] | -0.5 [-2.1, +1.0] | -0.0051 [-0.0078, -0.0023]
S9 correlated model and tool faults | Defensive static | -0.011 [-0.013, -0.009] | -0.3 [-1.9, +1.2] | -0.0103 [-0.0126, -0.0080]
S9 correlated model and tool faults | Tuned static | +0.107 [+0.104, +0.110] | +3.0 [+1.6, +4.5] | +0.1008 [+0.0970, +0.1046]
S10 shared quota with a noisy neighbor | Loop, aggregate telemetry (b) | +0.002 [+0.000, +0.003] | +2.3 [-0.2, +4.8] | -0.0030 [-0.0084, +0.0023]
S10 shared quota with a noisy neighbor | Loop, aggregate, prior fault rates (b0) | +0.000 [-0.001, +0.002] | +3.7 [+1.8, +5.6] | -0.0072 [-0.0113, -0.0030]
S10 shared quota with a noisy neighbor | Loop, no telemetry (c) | -0.008 [-0.010, -0.006] | +3.2 [+1.8, +4.6] | -0.0145 [-0.0182, -0.0108]
S10 shared quota with a noisy neighbor | Defensive static | -0.009 [-0.011, -0.006] | +3.5 [+2.2, +4.8] | -0.0157 [-0.0189, -0.0125]
S10 shared quota with a noisy neighbor | Tuned static | +0.093 [+0.089, +0.096] | +7.5 [+6.0, +9.0] | +0.0777 [+0.0720, +0.0834]
::end
::table tab:simtelcount | Number of the 11 scenarios in which the reported loop (a) is significantly better than the baseline (95% interval of the paired difference excludes zero; in brackets, the count at p < 0.05/11) and in which it is significantly worse. Synthetic data
Baseline | Utility better | Utility worse | Success higher | Success lower | Cost lower | Cost higher
Loop, aggregate telemetry (b) | 7 (4) | 0 (0) | 10 (8) | 0 (0) | 3 (2) | 2 (1)
Loop, aggregate, prior fault rates (b0) | 3 (2) | 1 (1) | 5 (4) | 0 (0) | 2 (2) | 4 (2)
Loop, no telemetry (c) | 1 (0) | 9 (9) | 1 (1) | 9 (9) | 1 (1) | 5 (5)
Defensive static | 1 (1) | 9 (9) | 1 (1) | 10 (10) | 1 (1) | 5 (5)
Tuned static | 8 (8) | 0 (0) | 10 (10) | 1 (1) | 1 (1) | 10 (9)
::end
