# Unsupervised layer-blind structure (unsupervised)

299 studies, 1882 TF-IDF features (unigrams and bigrams, min_df 4, max_df 0.5, English stop words plus generic words: across, agent, agentic, agents, ai, approach, based, demonstrate, demonstrates, existing, introduce, introduces, language, large, llm, llms, method, methods, model, models, new, novel, paper, present, presents, propose, proposed, results, show, shows, study, task, tasks, using, work). No layer name or label enters the features or seeds; labels appear only in the comparison sections.

## Choice of k

Rule fixed in advance: highest mean pairwise cosine similarity of Hungarian-matched topic-term matrices over 10 NMF restarts (k = 6..16); ties go to the smaller k.

| k | stability | mean recon. error | min recon. error |
|---|---|---|---|
| 6 | 0.8909 | 16.2074 | 16.2023 |
| 7 | 0.9538 | 16.1237 | 16.1236 |
| 8 | 0.9403 | 16.0464 | 16.0449 |
| 9 | 0.9614 | 15.9736 | 15.9707 |
| 10 | 0.9207 | 15.9101 | 15.907 |
| 11 | 0.9078 | 15.8506 | 15.8483 |
| 12 | 0.8665 | 15.7953 | 15.7918 |
| 13 | 0.8552 | 15.7395 | 15.7339 |
| 14 | 0.8694 | 15.683 | 15.6787 |
| 15 | 0.8383 | 15.6326 | 15.6225 |
| 16 | 0.8791 | 15.5786 | 15.5737 |

Chosen k = 9.

## Topics (NMF, dominant-topic assignment)

**T0** (n=36): memory, long-term, management, memory management, long-term memory, context, long-horizon, updates, memories, information, interactions, operations
PAS layers of members: {'ME': 26, 'EV': 9, 'GV': 1}

**T1** (n=48): attacks, prompt, injection, prompt injection, attack, security, injection attacks, malicious, defenses, user, defense, indirect
PAS layers of members: {'GV': 48}

**T2** (n=24): mcp, tool, tools, servers, context protocol, protocol, mcp servers, context, protocol mcp, tool use, evaluation, use
PAS layers of members: {'TO': 15, 'GV': 6, 'EV': 2, 'EX': 1}

**T3** (n=55): safety, evaluation, benchmark, web, evaluating, human, environments, benchmarks, autonomous, real, evaluate, real-world
PAS layers of members: {'EV': 28, 'GV': 20, 'TO': 4, 'OR': 1, 'ME': 1, 'OB': 1}

**T4** (n=30): retrieval, rag, knowledge, retrieval-augmented, generation, question, passages, answering, question answering, documents, retriever, dense
PAS layers of members: {'KN': 21, 'ME': 2, 'GV': 2, 'PL': 2, 'OR': 1, 'TO': 1, 'EX': 1}

**T5** (n=40): reasoning, prompting, chain-of-thought, problems, gpt-, planning, problem, complex reasoning, performance, thought, thoughts, accuracy
PAS layers of members: {'PL': 21, 'TO': 6, 'EX': 5, 'OR': 3, 'EV': 2, 'OB': 1, 'IN': 1, 'KN': 1}

**T6** (n=20): software, swe-bench, engineering, software engineering, development, program, issues, issue, repair, code, software development, github issues
PAS layers of members: {'EV': 5, 'PL': 3, 'OB': 3, 'EX': 3, 'ME': 2, 'OR': 2, 'KN': 1, 'TO': 1}

**T7** (n=17): serving, cache, throughput, decoding, latency, gpu, requests, inference, prefill, compared, batch, vllm
PAS layers of members: {'IN': 15, 'TO': 1, 'EX': 1}

**T8** (n=29): multi-agent, multi-agent systems, systems, communication, collaboration, llm-based multi-agent, mas, textbf, multi-agent collaboration, framework, llm-based, collaborative
PAS layers of members: {'OR': 15, 'GV': 9, 'OB': 3, 'IN': 1, 'EV': 1}

## Comparison with PAS primary layers (done after clustering)

### NMF topics (k=9)

| metric | observed | null mean | null 95th pct | null max | permutation p |
|---|---|---|---|---|---|
| NMI | 0.539 | 0.0643 | 0.0809 | 0.0926 | 0.001 |
| ARI | 0.401 | 0.0001 | 0.01 | 0.0234 | 0.001 |
| purity | 0.6421 | 0.1888 | 0.2074 | 0.2274 | 0.001 |

Contingency (rows = PAS primary layer, columns = cluster), n = 299:

| layer | T0 | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | n |
|---|---|---|---|---|---|---|---|---|---|---|
| EV | 9 | 0 | 2 | 28 | 0 | 2 | 5 | 0 | 1 | 47 |
| EX | 0 | 0 | 1 | 0 | 1 | 5 | 3 | 1 | 0 | 11 |
| GV | 1 | 48 | 6 | 20 | 2 | 0 | 0 | 0 | 9 | 86 |
| IN | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 15 | 1 | 17 |
| KN | 0 | 0 | 0 | 0 | 21 | 1 | 1 | 0 | 0 | 23 |
| ME | 26 | 0 | 0 | 1 | 2 | 0 | 2 | 0 | 0 | 31 |
| OB | 0 | 0 | 0 | 1 | 0 | 1 | 3 | 0 | 3 | 8 |
| OR | 0 | 0 | 0 | 1 | 1 | 3 | 2 | 0 | 15 | 22 |
| PL | 0 | 0 | 0 | 0 | 2 | 21 | 3 | 0 | 0 | 26 |
| TO | 0 | 0 | 15 | 4 | 1 | 6 | 1 | 1 | 0 | 28 |

| layer | n | verdict | main cluster | share of layer in it | layer share of cluster | max lift |
|---|---|---|---|---|---|---|
| EV | 47 | recovered | T3 | 0.596 | 0.509 | 3.24 |
| EX | 11 | split | T5 | 0.455 | 0.125 | 4.08 |
| GV | 86 | recovered | T1 | 0.558 | 1.0 | 3.48 |
| IN | 17 | recovered | T7 | 0.882 | 0.882 | 15.52 |
| KN | 23 | recovered | T4 | 0.913 | 0.7 | 9.1 |
| ME | 31 | recovered | T0 | 0.839 | 0.722 | 6.97 |
| OB | 8 | split | T6 | 0.375 | 0.15 | 5.61 |
| OR | 22 | recovered | T8 | 0.682 | 0.517 | 7.03 |
| PL | 26 | recovered | T5 | 0.808 | 0.525 | 6.04 |
| TO | 28 | recovered | T2 | 0.536 | 0.625 | 6.67 |

Emergent clusters (no layer has >=50% of them and none has >=50% of its own members there): T6

### Agglomerative on LSA-100 (Ward, k=9)

| metric | observed | null mean | null 95th pct | null max | permutation p |
|---|---|---|---|---|---|
| NMI | 0.3849 | 0.0678 | 0.0842 | 0.1084 | 0.001 |
| ARI | 0.1472 | -0.0001 | 0.016 | 0.038 | 0.001 |
| purity | 0.4348 | 0.2097 | 0.2341 | 0.2609 | 0.001 |

Contingency (rows = PAS primary layer, columns = cluster), n = 299:

| layer | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | n |
|---|---|---|---|---|---|---|---|---|---|---|
| EV | 15 | 22 | 7 | 0 | 0 | 0 | 0 | 0 | 3 | 47 |
| EX | 8 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 11 |
| GV | 4 | 37 | 7 | 24 | 9 | 5 | 0 | 0 | 0 | 86 |
| IN | 5 | 1 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 17 |
| KN | 20 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 23 |
| ME | 8 | 3 | 19 | 0 | 0 | 0 | 0 | 0 | 1 | 31 |
| OB | 7 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 8 |
| OR | 5 | 1 | 1 | 0 | 14 | 0 | 0 | 0 | 1 | 22 |
| PL | 15 | 0 | 1 | 0 | 0 | 0 | 0 | 10 | 0 | 26 |
| TO | 10 | 9 | 0 | 0 | 0 | 8 | 0 | 0 | 1 | 28 |

| layer | n | verdict | main cluster | share of layer in it | layer share of cluster | max lift |
|---|---|---|---|---|---|---|
| EV | 47 | split | C1 | 0.468 | 0.297 | 2.12 |
| EX | 11 | merged | C0 | 0.727 | 0.082 | 6.04 |
| GV | 86 | split | C1 | 0.43 | 0.5 | 3.48 |
| IN | 17 | recovered | C6 | 0.647 | 1.0 | 17.59 |
| KN | 23 | merged | C0 | 0.87 | 0.206 | 2.68 |
| ME | 31 | recovered | C2 | 0.613 | 0.514 | 4.95 |
| OB | 8 | merged | C0 | 0.875 | 0.072 | 2.7 |
| OR | 22 | recovered | C4 | 0.636 | 0.609 | 8.27 |
| PL | 26 | merged | C0 | 0.577 | 0.155 | 10.45 |
| TO | 28 | split | C0 | 0.357 | 0.103 | 6.57 |

Emergent clusters (no layer has >=50% of them and none has >=50% of its own members there): C8

NMF vs agglomerative partition NMI = 0.4841 (method-independence check, no labels).
