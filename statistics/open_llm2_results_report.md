# Blind LLM open coding vs PAS primary layers

299 studies coded into 14 categories; ids without a code: 0; codes with unknown id: 0.

### Open-coded categories

| metric | observed | null mean | null 95th pct | null max | permutation p |
|---|---|---|---|---|---|
| NMI | 0.6919 | 0.0948 | 0.1114 | 0.1294 | 0.001 |
| ARI | 0.4707 | -0.0 | 0.0085 | 0.0212 | 0.001 |
| purity | 0.5719 | 0.1629 | 0.1806 | 0.194 | 0.001 |

Contingency (rows = PAS primary layer, columns = cluster), n = 299:

| layer | Agent capability benchmarks and environments | Agent memory and context management | Attacks and red-teaming | Coding, GUI and operations agents | Defenses, guardrails and runtime enforcement | Failure diagnosis and evaluation methodology | Learning from feedback and experience | Memory evaluation benchmarks | Multi-agent collaboration | Reasoning and planning prompting | Retrieval and RAG components | Safety and security risk benchmarks | Serving, inference efficiency and routing | Tool use and tool protocols | n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EV | 21 | 0 | 0 | 2 | 0 | 15 | 0 | 8 | 0 | 0 | 0 | 1 | 0 | 0 | 47 |
| EX | 0 | 0 | 0 | 3 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 5 | 2 | 11 |
| GV | 0 | 0 | 30 | 0 | 35 | 1 | 0 | 0 | 0 | 0 | 0 | 20 | 0 | 0 | 86 |
| IN | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 0 | 17 |
| KN | 1 | 1 | 0 | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 17 | 0 | 0 | 0 | 23 |
| ME | 0 | 28 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 31 |
| OB | 0 | 0 | 0 | 2 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 |
| OR | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 22 |
| PL | 0 | 0 | 0 | 1 | 0 | 0 | 6 | 0 | 0 | 17 | 0 | 0 | 2 | 0 | 26 |
| TO | 12 | 0 | 0 | 4 | 0 | 0 | 1 | 0 | 1 | 2 | 0 | 0 | 0 | 8 | 28 |

| layer | n | verdict | main cluster | share of layer in it | layer share of cluster | max lift |
|---|---|---|---|---|---|---|
| EV | 47 | split | Agent capability benchmarks and environments | 0.447 | 0.6 | 6.36 |
| EX | 11 | split | Serving, inference efficiency and routing | 0.455 | 0.208 | 5.66 |
| GV | 86 | split | Defenses, guardrails and runtime enforcement | 0.407 | 1.0 | 3.48 |
| IN | 17 | recovered | Serving, inference efficiency and routing | 1.0 | 0.708 | 12.46 |
| KN | 23 | recovered | Retrieval and RAG components | 0.739 | 0.944 | 12.28 |
| ME | 31 | recovered | Agent memory and context management | 0.903 | 0.966 | 9.31 |
| OB | 8 | merged | Failure diagnosis and evaluation methodology | 0.75 | 0.25 | 9.34 |
| OR | 22 | recovered | Multi-agent collaboration | 0.864 | 0.905 | 12.3 |
| PL | 26 | recovered | Reasoning and planning prompting | 0.654 | 0.895 | 10.29 |
| TO | 28 | split | Agent capability benchmarks and environments | 0.429 | 0.343 | 8.54 |

Emergent clusters (no layer has >=50% of them and none has >=50% of its own members there): Coding, GUI and operations agents

## Category definitions (as written by the coder)

# Categories (blind open coding, replication 2)

## Agent capability benchmarks and environments (n=35)
Definition: Benchmarks and testbeds measuring task or tool-use capability.
Include: capability benchmarks. Exclude: safety benchmarks (S), memory benchmarks (N).

## Defenses, guardrails and runtime enforcement (n=35)
Definition: Papers whose contribution is a defense, guardrail, policy or isolation mechanism.
Include: defenses and guardrails. Exclude: evaluations (S).

## Attacks and red-teaming (n=30)
Definition: Papers whose contribution is an attack on agents, memory, tools or skills.
Include: any attack. Exclude: attack benchmarks (S).

## Agent memory and context management (n=29)
Definition: Mechanisms that store, organize, compress or manage agent memory and context.
Include: memory stores, summarization, context pruning. Exclude: memory-only benchmarks (N), memory poisoning (X).

## Serving, inference efficiency and routing (n=24)
Definition: LLM serving, KV cache, quantization, compute scaling, routing.
Include: model-level efficiency. Exclude: agent context compression (M).

## Failure diagnosis and evaluation methodology (n=24)
Definition: Failure attribution, judges, simulators, reliability and evaluation methodology.
Include: diagnosis, judges, user simulators, reliability studies.

## Safety and security risk benchmarks (n=21)
Definition: Benchmarks measuring safety, harm, privacy or security of agents.
Include: safety/security/privacy benchmarks and risk studies.

## Multi-agent collaboration (n=21)
Definition: Frameworks, topologies and efficiency work for several cooperating agents.
Include: collaboration frameworks, debate, orchestration. Exclude: multi-agent attacks (X) and defenses (D).

## Reasoning and planning prompting (n=19)
Definition: Prompting or search schemes for reasoning and planning.
Include: CoT-style and search prompting. Exclude: trained reasoners (L).

## Retrieval and RAG components (n=18)
Definition: Retrievers, embeddings and RAG methods.
Include: retrieval models, RAG. Exclude: agent memory (M).

## Coding, GUI and operations agents (n=16)
Definition: Domain agents for software repair, SQL, GUI control, AIOps.
Include: SWE, SQL, GUI, RCA agents. Exclude: their benchmarks (E).

## Tool use and tool protocols (n=10)
Definition: Methods and protocols for tool selection, calling and documentation.
Include: tool learning, selection, MCP retrieval. Exclude: tool benchmarks (E), tool attacks (X).

## Learning from feedback and experience (n=9)
Definition: Methods that improve agents via reflection, RL, distillation or verifiers.
Include: reflection, RL training, distillation. Exclude: memory architectures (M).

## Memory evaluation benchmarks (n=8)
Definition: Benchmarks measuring memory only.
Include: memory-only benchmarks. Exclude: general agent benchmarks (E).

