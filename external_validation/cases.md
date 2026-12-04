# Per-layer cases (step 4): what was found

Twelve cases, every layer has at least one entry, but evidence quality differs. Details, URLs, dates and the PAS mechanism per case are in cases.tsv.

| Layer | Case | Kind | Strength |
|---|---|---|---|
| Interaction | C01 Bing long-session degradation (15 Feb 2023) | vendor blog | weak: mixed with Memory; session-limit follow-up post returned 404 |
| Planning | C02 Project Vend (27 Jun 2025) | vendor research | weak: Anthropic blames both scaffolding and model judgment |
| Memory | C03 ChatGPT memory injection (22 May 2024) | researcher disclosure | good |
| Knowledge | C04 Air Canada chatbot ruling (Feb 2024) | tribunal decision via news | medium: tribunal text not readable, only press reports |
| Tools | C05 MCP tool poisoning (1 Apr 2025) | researcher disclosure | good |
| Orchestration | C06 MAST prevalence data | empirical study, NOT an incident | no incident with a primary source found |
| Execution | C07 ReliabilityBench rate-limit finding | benchmark study, NOT an incident | no incident found; abstract only |
| Evaluation | C08 GPT-4o sycophancy rollback (2 May 2025) | vendor postmortem | good |
| Observability | C09 Anthropic postmortem, detection lag (Sep 2025) | vendor postmortem | good |
| Governance | C10 EchoLeak CVE-2025-32711; C11 Replit database deletion (Jul 2025) | paper + CVE; news | C10 good, C11 single-party account |
| Infrastructure | C12 Anthropic postmortem, routing and TPU bugs (Sep 2025) | vendor postmortem | good, but model serving not agent framework |

Not found, not invented: a primary-source incident for Orchestration (runaway-loop cost stories exist only as secondary blog posts with conflicting numbers) and for Execution (retry or duplicate-action incident).
Other models' owners: the CSIRO models (Lu 2024, Liu 2024) have no owner for Infrastructure (C12) or for Interaction session limits (C01); Yu 2026 has an owner for all twelve.
Use in the paper: cite these as illustrations of layer responsibilities, not as evidence that PAS prevents the failures; no experiment applied the PAS mechanism to any case.
