# Coding rules applied

Pass 1: read each title+abstract; wrote a short free-text code naming the engineering concern (what part of building or running the system it addresses). No pre-set labels.

Pass 2: clustered codes into categories by the part of the system addressed. Categories emerged from clusters; names in categories.md.

Pass 3 assignment rules (applied in order):
1. Assign by the MAIN contribution, not by topic mentioned. Ask: what artifact does the paper deliver?
2. Benchmark/environment/metric/judge papers go to Evaluation, whatever domain (memory, tools, web, SWE, MCP, retrieval), EXCEPT when the benchmark measures safety, security, privacy or misuse (Threats) or production reliability under faults (Reliability).
3. Attack papers and vulnerability demonstrations go to Threats, even if they propose a small defence. Papers whose headline is a defence, guardrail, detector, policy engine, access control or secure architecture go to Defenses.
4. Agent memory/context mechanisms (long-term, working, experience, compression, pruning) go to Memory; document or corpus retrieval and embedding models go to Retrieval; tool/skill retrieval goes to Tool use.
5. Pure model-serving/system-level efficiency (KV cache, scheduling, quantization, decoding) goes to Serving; deciding which model or how much compute (routing, cascade, distillation, test-time scaling) goes to Cost.
6. Single-model reasoning/planning/prompting techniques go to Reasoning; multi-agent structure, debate, orchestration, topology, workflow search go to Multi-agent.
7. Task-specific systems (SWE repair, GUI/mobile agents, SQL, RCA, code-gen flows) go to Domain applications; general SDKs/OS/platforms go to Frameworks.
8. Failure taxonomy, attribution, debugging, transactional execution, production surveys go to Reliability.
9. Papers with no abstract coded from the title only.
10. One category per study; ties resolved by rule order above.
