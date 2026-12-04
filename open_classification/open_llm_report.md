# Blind LLM open coding vs PAS primary layers

299 studies coded into 13 categories; ids without a code: 0; codes with unknown id: 0.

### Open-coded categories

| metric | observed | null mean | null 95th pct | null max | permutation p |
|---|---|---|---|---|---|
| NMI | 0.7681 | 0.0901 | 0.1076 | 0.1219 | 0.001 |
| ARI | 0.6374 | -0.0003 | 0.0121 | 0.031 | 0.001 |
| purity | 0.7258 | 0.1801 | 0.2007 | 0.2207 | 0.001 |

Contingency (rows = PAS primary layer, columns = cluster), n = 299:

| layer | Agent frameworks, platforms and runtimes | Cost-aware model selection and compute allocation | Defenses, guardrails and governance | Domain-specific agent applications | Evaluation: benchmarks, environments and judges | Memory and context management | Multi-agent design and coordination | Reasoning and planning methods | Reliability, debugging and production practice | Retrieval and knowledge grounding | Serving and inference systems | Threats and safety benchmarks | Tool use and tool ecosystems | n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EV | 0 | 0 | 0 | 1 | 44 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 47 |
| EX | 2 | 5 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 11 |
| GV | 1 | 0 | 35 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 49 | 0 | 86 |
| IN | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 | 0 | 0 | 17 |
| KN | 0 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 17 | 0 | 0 | 0 | 23 |
| ME | 0 | 0 | 0 | 0 | 0 | 30 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 31 |
| OB | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 8 |
| OR | 2 | 1 | 0 | 1 | 0 | 0 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| PL | 0 | 2 | 0 | 1 | 0 | 1 | 0 | 21 | 0 | 0 | 0 | 0 | 1 | 26 |
| TO | 0 | 0 | 0 | 4 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 28 |

| layer | n | verdict | main cluster | share of layer in it | layer share of cluster | max lift |
|---|---|---|---|---|---|---|
| EV | 47 | recovered | Evaluation: benchmarks, environments and judges | 0.936 | 0.733 | 4.67 |
| EX | 11 | split | Cost-aware model selection and compute allocation | 0.455 | 0.556 | 15.1 |
| GV | 86 | recovered | Threats and safety benchmarks | 0.57 | 1.0 | 3.48 |
| IN | 17 | recovered | Serving and inference systems | 0.882 | 0.938 | 16.49 |
| KN | 23 | recovered | Retrieval and knowledge grounding | 0.739 | 0.944 | 12.28 |
| ME | 31 | recovered | Memory and context management | 0.968 | 0.968 | 9.33 |
| OB | 8 | recovered | Reliability, debugging and production practice | 0.75 | 0.667 | 24.92 |
| OR | 22 | recovered | Multi-agent design and coordination | 0.818 | 1.0 | 13.59 |
| PL | 26 | recovered | Reasoning and planning methods | 0.808 | 1.0 | 11.5 |
| TO | 28 | split | Evaluation: benchmarks, environments and judges | 0.429 | 0.2 | 9.15 |

Emergent clusters (no layer has >=50% of them and none has >=50% of its own members there): Agent frameworks, platforms and runtimes, Domain-specific agent applications

## Category definitions (as written by the coder)

# Category scheme (13 categories, emergent from pass-1 codes)

Sizes: Evaluation 60; Threats 49; Defenses 35; Memory 31; Reasoning 21; Multi-agent 18; Retrieval 18; Serving 16; Tool use 14; Domain apps 13; Cost 9; Reliability 9; Frameworks 6 (total 299).

## 1. Evaluation: benchmarks, environments and judges (60)
Definition: Work whose main contribution is a way to measure LLM/agent systems: capability benchmarks, simulated or real environments, metrics, LLM-as-judge, evaluation-validity critiques. Include: any benchmark of capability, memory, tool use, MCP use, web/OS/GUI use, SWE, retrieval/embeddings; judge reliability; user-simulator fidelity; contamination/test-validity studies. Exclude: benchmarks whose purpose is safety, security, privacy or misuse (Threats); reliability/fault-injection benchmarks for production (Reliability). Examples: B077, B154, B222.

## 2. Threats and safety benchmarks (49)
Definition: Attacks, vulnerability demonstrations, risk measurements and safety/security/privacy benchmarks for LLM systems (prompt injection, memory/RAG poisoning, MCP and skill attacks, jailbreak spread, misuse, misalignment). Include attack papers even when they sketch a defence, and benchmarks measuring harm or leakage. Exclude: papers whose main contribution is a defence (Defenses). Examples: B003, B116, B209.

## 3. Defenses, guardrails and governance (35)
Definition: Mechanisms that constrain or protect running systems: injection defences, guardrail agents, access control/privilege, information-flow control, runtime policy enforcement, secure architectures, multi-agent anomaly detection, fine-tuning against injection. Exclude: attack-focused work (Threats); pure reliability recovery (Reliability). Examples: B170, B263, B194.

## 4. Memory and context management (31)
Definition: How an agent stores, organizes, retrieves, updates or compresses history/experience: long-term memory, working memory, context pruning/folding/compression, experience reuse, procedural memory. Exclude: memory benchmarks (Evaluation), memory attacks (Threats), document RAG (Retrieval). Examples: B005, B054, B272.

## 5. Retrieval and knowledge grounding (18)
Definition: Retrieval-augmented generation and retriever/embedding models over external corpora: dense retrieval, graph/tree RAG, adaptive or active retrieval, retrieval-pretraining. Exclude: agent memory (Memory), tool retrieval (Tool use), RAG evaluation (Evaluation), RAG poisoning (Threats). Examples: B063, B200, B241.

## 6. Serving and inference systems (16)
Definition: Systems-level efficiency of running models: KV cache management, scheduling, disaggregation, quantization, speculative decoding, attention kernels, agent-aware serving. Exclude: choosing among models or budgeting compute (Cost). Examples: B023, B053, B174.

## 7. Cost-aware model selection and compute allocation (9)
Definition: Spending decisions across models or samples: routing, cascades, small/large collaboration, distillation to cheap models, test-time compute scaling, infrastructure cost analysis. Examples: B131, B060, B292.

## 8. Reasoning and planning methods (21)
Definition: Prompting, search, training or verification techniques that improve single-model reasoning or planning outputs (CoT, ToT, ReAct, reflection, self-consistency, world-model planning). Exclude: tool-specific work (Tool use), multi-agent debate (Multi-agent). Examples: B108, B109, B078.

## 9. Tool use and tool ecosystems (14)
Definition: Making models call tools/APIs/MCP servers/skills effectively: tool training, selection/retrieval, documentation, parallel calling, action spaces, tool-call efficiency. Exclude: tool-use benchmarks (Evaluation), tool attacks (Threats). Examples: B061, B162, B177.

## 10. Multi-agent design and coordination (18)
Definition: Structuring several LLM agents: roles, topologies, orchestration, debate, ensembling, workflow/architecture search, communication efficiency, resilience. Exclude: multi-agent security (Threats/Defenses), multi-agent failure attribution (Reliability). Examples: B001, B135, B218.

## 11. Agent frameworks, platforms and runtimes (6)
Definition: General infrastructure/SDKs/OSes for building and running agents. Examples: B087, B142, B269.

## 12. Domain-specific agent applications (13)
Definition: A system built for a concrete task domain: software engineering/program repair, GUI/mobile agents, text-to-SQL, root-cause analysis, code generation flows. Examples: B032, B057, B178.

## 13. Reliability, debugging and production practice (9)
Definition: Making deployed agents dependable and diagnosable: failure taxonomies and attribution, tracing/debugging tools, transactional execution, production practice surveys, reliability under faults. Examples: B024, B076, B197.

## Hard-to-place studies
- B016, B085, B295: attack plus defence in one paper (assigned by headline contribution; B295 to Multi-agent).
- B081, B137: reliability/robustness benchmarks (Reliability vs Evaluation); B081 Reliability, B137 Evaluation.
- B158, B267: memory with access control (Memory vs Defenses); B158 Memory, B267 Defenses.
- B169, B242, B090: safety judging/evaluators (Threats vs Evaluation); B169/B090 Threats, B242 Evaluation.
- B185 generative agents (memory vs simulation framework), B244 benchmark plus memory design, B291 dataset plus method, B259 HuggingGPT (tool vs multi-agent), B114 ChatDev (domain vs multi-agent), B167 ReWOO (tool vs cost), B059 distillation (cost), B266 web world model (reasoning vs domain), B224 ChatEval (multi-agent vs evaluation), B230 planning study (reasoning vs evaluation), B092 and B180 and B214 and B297 have no abstract (title only).
