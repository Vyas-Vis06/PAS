# Unsupervised layer-blind structure (unsupervised_noquery)

299 studies, 1679 TF-IDF features (unigrams and bigrams, min_df 4, max_df 0.5, English stop words plus generic words: above, abs, abstract, across, acting, after, agent, agentic, agents, ai, analysis, and, api, append, applied, approach, arxiv, attack, attacks, augmented, based, below, benchmark, benchmarking, block, bulk, cache, calling, calls, cat, checkpointing, citation, citationcount, collaboration, computer, context, cost-efficient, data, debugging, decomposition, demonstrate, demonstrates, deployment, dict, dumps, durable, each, efficient, else, engine, environments, episodic, evaluating, evaluation, every, execution, existing, export, ext, failure, failures, fault, field, fieldsofstudy, filter, filters, find, floor, for, framework, function, generation, get, given, governance, gpu, graph, group, guardrail, here, hits, human-agent, human-in-the-loop, inference, injection, interaction, interactive, interface, interruption, introduce, introduces, jailbreak, join, json, knowledge, language, large, last, layer, learning, likewise, llm, llms, long-term, lower, management, mechanism, memory, meta, method, methods, mincitationcount, model, models, monitoring, multi-agent, new, nlayer, none, norm, not, novel, now, observability, one, operator, orchestration, order, out, paper, parse, plan, planning, present, presents, production, prompt, propose, proposed, protocol, query, quote, rag, ran, reasoning, reflection, reliability, reliable, replace, results, retrieval, retrieval-augmented, retry, revised, round, rows, rsplit, run, runtime, safety, sandbox, sandboxing, scheduling, scholar, science, search, searchstrings, security, self-reflection, semantic, serving, session, sessions, set, show, shows, sorted, split, stands, startswith, streaming, strings, study, sub, submitteddate, tab, table, task, tasks, telemetry, term, text, that, the, title, tolerance, tool, tools, totalresults, tracing, tree, urllib, use, using, utc, window, work, workflow, works, write, written, year, years). No layer name or label enters the features or seeds; labels appear only in the comparison sections.

## Choice of k

Rule fixed in advance: highest mean pairwise cosine similarity of Hungarian-matched topic-term matrices over 10 NMF restarts (k = 6..16); ties go to the smaller k.

| k | stability | mean recon. error | min recon. error |
|---|---|---|---|
| 6 | 0.8359 | 16.4067 | 16.4021 |
| 7 | 0.8623 | 16.3358 | 16.3319 |
| 8 | 0.8492 | 16.2715 | 16.2642 |
| 9 | 0.8878 | 16.2031 | 16.1997 |
| 10 | 0.8961 | 16.1413 | 16.1371 |
| 11 | 0.8951 | 16.0834 | 16.0771 |
| 12 | 0.8807 | 16.0281 | 16.0226 |
| 13 | 0.9151 | 15.9717 | 15.9702 |
| 14 | 0.8908 | 15.921 | 15.9167 |
| 15 | 0.8633 | 15.8716 | 15.866 |
| 16 | 0.8967 | 15.8192 | 15.8152 |

Chosen k = 13.

## Topics (NMF, dominant-topic assignment)

**T0** (n=43): github com, https github, com, https, github, available https, available, code, code available, llm-based, different, publicly
PAS layers of members: {'GV': 16, 'OR': 7, 'KN': 5, 'EV': 4, 'TO': 3, 'PL': 3, 'ME': 3, 'EX': 1, 'IN': 1}

**T1** (n=18): communication, textbf, systems, token, topologies, textit, mas, high-performing, individual, llm-based systems, inter-agent, adversarial
PAS layers of members: {'OR': 8, 'GV': 5, 'EV': 1, 'TO': 1, 'PL': 1, 'OB': 1, 'IN': 1}

**T2** (n=27): answering, question answering, question, retriever, dense, passages, state-of-the-art, documents, document, corpus, retrieved, questions
PAS layers of members: {'KN': 15, 'PL': 5, 'EV': 3, 'TO': 2, 'GV': 1, 'EX': 1}

**T3** (n=15): decoding, latency, throughput, requests, batch, prefill, compared, request, vllm, tokens, high, parallel
PAS layers of members: {'IN': 12, 'EX': 2, 'EV': 1}

**T4** (n=13): software, swe-bench, software engineering, engineering, development, program, issue, issues, repair, github issues, code, program repair
PAS layers of members: {'EV': 5, 'ME': 2, 'EX': 2, 'OB': 1, 'KN': 1, 'TO': 1, 'OR': 1}

**T5** (n=25): memories, interactions, conversational, information, comprehensive, conversations, dialogue, dialogues, updates, contexts, capabilities, relevant
PAS layers of members: {'ME': 15, 'EV': 8, 'TO': 1, 'GV': 1}

**T6** (n=28): malicious, defenses, defense, indirect, external, ipi, attacker, user, success, instructions, vulnerabilities, prompts
PAS layers of members: {'GV': 28}

**T7** (n=20): long-horizon, computational, optimization, reinforcement, working, performance, training, policy, efficiency, observations, rely, baselines
PAS layers of members: {'ME': 9, 'TO': 4, 'EX': 3, 'OR': 1, 'IN': 1, 'KN': 1, 'GV': 1}

**T8** (n=34): web, human, autonomous, real, domains, environment, real-world, websites, benchmarks, research, world, gpt-
PAS layers of members: {'EV': 17, 'GV': 7, 'PL': 4, 'TO': 2, 'OR': 1, 'OB': 1, 'ME': 1, 'EX': 1}

**T9** (n=21): trajectories, workflows, feedback, step, attribution, final, systems, effects, harness, trajectory, error, outputs
PAS layers of members: {'EV': 7, 'OB': 5, 'PL': 2, 'IN': 2, 'TO': 2, 'OR': 1, 'EX': 1, 'GV': 1}

**T10** (n=16): prompting, chain-of-thought, thought, chain thought, problems, problem, chain-of-thought prompting, thoughts, chain, math, gpt-, thinking
PAS layers of members: {'PL': 11, 'OR': 3, 'TO': 1, 'KN': 1}

**T11** (n=22): privacy, privilege, control, leakage, user, privacy leakage, flow, privilege escalation, policies, escalation, systems, utility
PAS layers of members: {'GV': 21, 'ME': 1}

**T12** (n=17): mcp, servers, mcp servers, real-world mcp, standardized, ecosystem, sources, real-world, external mcp, standardizes, large-scale, reveals
PAS layers of members: {'TO': 11, 'GV': 5, 'EV': 1}

## Comparison with PAS primary layers (done after clustering)

### NMF topics (k=13)

| metric | observed | null mean | null 95th pct | null max | permutation p |
|---|---|---|---|---|---|
| NMI | 0.3975 | 0.0901 | 0.1086 | 0.1257 | 0.001 |
| ARI | 0.2034 | 0.0003 | 0.0097 | 0.0232 | 0.001 |
| purity | 0.4181 | 0.166 | 0.1839 | 0.2074 | 0.001 |

Contingency (rows = PAS primary layer, columns = cluster), n = 299:

| layer | T0 | T1 | T10 | T11 | T12 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EV | 4 | 1 | 0 | 0 | 1 | 3 | 1 | 5 | 8 | 0 | 0 | 17 | 7 | 47 |
| EX | 1 | 0 | 0 | 0 | 0 | 1 | 2 | 2 | 0 | 0 | 3 | 1 | 1 | 11 |
| GV | 16 | 5 | 0 | 21 | 5 | 1 | 0 | 0 | 1 | 28 | 1 | 7 | 1 | 86 |
| IN | 1 | 1 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 1 | 0 | 2 | 17 |
| KN | 5 | 0 | 1 | 0 | 0 | 15 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 23 |
| ME | 3 | 0 | 0 | 1 | 0 | 0 | 0 | 2 | 15 | 0 | 9 | 1 | 0 | 31 |
| OB | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 5 | 8 |
| OR | 7 | 8 | 3 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 22 |
| PL | 3 | 1 | 11 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 4 | 2 | 26 |
| TO | 3 | 1 | 1 | 0 | 11 | 2 | 0 | 1 | 1 | 0 | 4 | 2 | 2 | 28 |

| layer | n | verdict | main cluster | share of layer in it | layer share of cluster | max lift |
|---|---|---|---|---|---|---|
| EV | 47 | split | T8 | 0.362 | 0.5 | 3.18 |
| EX | 11 | split | T7 | 0.273 | 0.15 | 4.18 |
| GV | 86 | split | T6 | 0.326 | 1.0 | 3.48 |
| IN | 17 | recovered | T3 | 0.706 | 0.8 | 14.07 |
| KN | 23 | recovered | T2 | 0.652 | 0.556 | 7.22 |
| ME | 31 | split | T5 | 0.484 | 0.6 | 5.79 |
| OB | 8 | merged | T9 | 0.625 | 0.238 | 8.9 |
| OR | 22 | split | T1 | 0.364 | 0.444 | 6.04 |
| PL | 26 | split | T10 | 0.423 | 0.688 | 7.91 |
| TO | 28 | split | T12 | 0.393 | 0.647 | 6.91 |

Emergent clusters (no layer has >=50% of them and none has >=50% of its own members there): T0, T1, T4, T7

### Agglomerative on LSA-100 (Ward, k=13)

| metric | observed | null mean | null 95th pct | null max | permutation p |
|---|---|---|---|---|---|
| NMI | 0.3643 | 0.0909 | 0.1079 | 0.1347 | 0.001 |
| ARI | 0.1262 | -0.0001 | 0.0159 | 0.042 | 0.001 |
| purity | 0.3712 | 0.1941 | 0.2174 | 0.2441 | 0.001 |

Contingency (rows = PAS primary layer, columns = cluster), n = 299:

| layer | C0 | C1 | C10 | C11 | C12 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EV | 0 | 20 | 0 | 0 | 0 | 2 | 5 | 17 | 0 | 0 | 3 | 0 | 0 | 47 |
| EX | 1 | 2 | 1 | 0 | 0 | 0 | 3 | 1 | 2 | 0 | 1 | 0 | 0 | 11 |
| GV | 24 | 18 | 1 | 2 | 5 | 21 | 0 | 5 | 0 | 5 | 0 | 5 | 0 | 86 |
| IN | 0 | 2 | 0 | 0 | 0 | 0 | 6 | 1 | 8 | 0 | 0 | 0 | 0 | 17 |
| KN | 0 | 0 | 16 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 1 | 0 | 0 | 23 |
| ME | 0 | 2 | 0 | 1 | 0 | 1 | 12 | 14 | 0 | 0 | 1 | 0 | 0 | 31 |
| OB | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 8 |
| OR | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 16 | 0 | 4 | 1 | 0 | 0 | 22 |
| PL | 0 | 4 | 3 | 0 | 0 | 0 | 2 | 11 | 0 | 0 | 0 | 0 | 6 | 26 |
| TO | 0 | 9 | 2 | 2 | 8 | 0 | 3 | 3 | 0 | 0 | 1 | 0 | 0 | 28 |

| layer | n | verdict | main cluster | share of layer in it | layer share of cluster | max lift |
|---|---|---|---|---|---|---|
| EV | 47 | split | C1 | 0.426 | 0.323 | 2.39 |
| EX | 11 | split | C3 | 0.273 | 0.097 | 5.44 |
| GV | 86 | split | C0 | 0.279 | 0.96 | 3.48 |
| IN | 17 | split | C5 | 0.471 | 0.8 | 14.07 |
| KN | 23 | recovered | C10 | 0.696 | 0.696 | 9.04 |
| ME | 31 | split | C4 | 0.452 | 0.179 | 3.73 |
| OB | 8 | merged | C1 | 0.5 | 0.065 | 2.41 |
| OR | 22 | merged | C4 | 0.727 | 0.205 | 6.04 |
| PL | 26 | split | C4 | 0.423 | 0.141 | 11.5 |
| TO | 28 | split | C1 | 0.321 | 0.145 | 6.57 |

Emergent clusters (no layer has >=50% of them and none has >=50% of its own members there): C11, C3, C7

NMF vs agglomerative partition NMI = 0.4511 (method-independence check, no labels).
