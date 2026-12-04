# Quality sensitivity (R1.8): which principal findings survive restriction

Subsets: (a) all 304 (299 primary + 5 specs; reproduces counts.json, asserted on 22 keys); (b) peer-reviewed Q1=1, 200;
(c) QA >= 4 of 5, 183; (d) both, 154. Mean QA 3.82 / 4.12 / 4.36 / 4.43.

Holds in all four subsets: F02 ten of eleven layers populated, interaction none; F03 observability smallest layer
(9/4/2/1); F04 methods > systems; F05 cost the most targeted property; F08 text then code; F09 benchmarks rarely
report cost (3/69, 1/41, 1/37, 1/31); F11 governance largest (88/51/57/45); F12 security > safety > privacy in
governance; F13 most governance studies from 2025-26 (60/88, 32/51, 35/57, 27/45); F16 Q4 (code/data release) lowest.

Changes: F01 full layer rank order holds only in (a); governance and evaluation stay top two everywhere, but planning
moves above tools in (b)-(d) and orchestration above knowledge in (c)-(d). F07 in (b) success rate (29) passes attack
success rate (25). F14 memory as largest functional layer holds only in (a) (31 vs tools 30); planning leads in (b),(d),
ties in (c).

Wording errors in the current manuscript (fail even on the full set):
- F06 c13b: "cost ... followed by memory integrity (37), latency (25), throughput (10)". Actual: cost 66, security 64,
  evaluation validity 42, memory integrity 37, latency 25, throughput 10.
- F15 c13b l.13 and c14 l.105: reliability (11) called "the thinnest part of the evidence". Actual: privacy 7,
  observability 9, throughput 10, reliability 11.
- F10 "pass^k in 8 studies": the 8 is the pass-type label (pass@1, pass@k, pass rate, pass^k). Only 1 included
  study literally reports pass^k.
