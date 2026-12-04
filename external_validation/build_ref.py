import csv
M = ["PAS","Lu2024_RA","Zhou2024_Tax","Liu2024_Patterns","Dong2024_AgentOps","Sumers2023_CoALA","Yu2026_EntRA","Alenezi2026_Layered","Tallam2026_FivePlane"]
# row -> list of (cell, evidence) in column order. E explicit / P partial / A absent
X = {
"Interaction":[("E","Sec.2.2 Interaction layer"),("E","3.1 interaction engineering, goal creators"),("P","IV-A input modality only"),("E","4.1-4.3 goal/interaction patterns"),("A",""),("P","4.2 dialogue environment as grounding"),("E","L1 Client & Experience, IV-B"),("E","Fig.3 agent interface"),("P","5.4.2 escalate to human only")],
"Planning":[("E","Sec.2.2 Planning layer"),("E","3.3 plan generators, reflection"),("E","IV-F planning"),("E","4.5-4.8 plan patterns"),("P","planning span (traced artifact), 4.2/Fig.3"),("E","4.6 decision cycle"),("P","L3 next-step selection, IV-C"),("E","Fig.3 control layer planner; Alg.1"),("P","MP1 plan-level evaluation, 5.2")],
"Memory":[("E","Sec.2.2 Memory layer"),("E","3.2 short/long-term memory"),("E","IV-C1 memory management"),("P","4.4 RAG/memory; reflections stored"),("P","history from long-term memory traced"),("E","4.1 working and long-term memory"),("E","L5 memory; L3 local state, I2"),("E","Fig.3 memory layer, tiers"),("P","session state feeds adjudication, Def.1")],
"Knowledge/retrieval":[("E","Sec.2.2 Knowledge layer"),("E","3.4 RAG; 3.5 RAI knowledge base"),("P","IV-C2 context"),("E","4.4 RAG pattern"),("P","retrieved knowledge in reasoning span"),("P","retrieval as internal action, 4.1"),("E","L5 Enterprise Context & Knowledge"),("P","semantic KB in memory; RAG in tooling, Fig.3"),("P","data plane retrieval gating, 4.3.4")],
"Tools":[("E","Sec.2.2 Tool layer"),("E","3.4 tool/agent registry, ranker"),("E","IV-C3, IV-G3"),("E","4.16-4.17 registry, adapter"),("P","tool span (traced artifact)"),("P","tools as digital environments, 4.2"),("E","L6 Tool & Action Runtime"),("E","Fig.3 tooling layer"),("P","MP3-MP4 tool selection/arguments mediated")],
"Orchestration":[("E","Sec.2.2 Orchestration layer"),("E","3.4 coordinator/worker, cooperation patterns"),("E","IV-D role-playing, IV-G1 coordination"),("E","4.12-4.14 cooperation patterns"),("P","workflow span"),("P","multi-agent only mentioned, 4.2 and 7"),("E","L3 Agent & Workflow Orchestration"),("E","Fig.3 state machines; Fig.5 topologies"),("P","delegation chains, Sec.6")],
"Execution":[("E","Sec.2.2 Execution layer"),("E","3.4 task executor and monitor"),("P","IV-G actions"),("A",""),("P","task span"),("E","4.6 execution stage"),("E","L3 runtime, L6 action execution"),("E","Fig.3 control layer retry/circuit breaker, sandbox"),("E","MP5 commit, pause, rollback 5.4")],
"Evaluation":[("E","Sec.2.2 Evaluation layer"),("P","3.5 continuous risk assessor"),("A","no dedicated section"),("E","4.18 agent evaluator"),("P","evaluation span"),("A","no framework proposed"),("E","L9 Evaluation, Observability & Improvement"),("P","Fig.3 tracing and evaluation, cross-cutting"),("P","Sec.10 metrics of the engine")],
"Observability":[("E","Sec.2.2 Observability layer"),("E","3.5 black box recorder"),("P","IV-H1 reflected artifacts"),("A","no dedicated pattern"),("E","Sec.4 taxonomy, Fig.3"),("A","not addressed"),("E","L9; evidence from L1-L8, I4/T7"),("E","Fig.3 cross-cutting"),("P","audit substrate, 4.5.2")],
"Governance":[("E","Sec.2.2 Governance layer"),("E","3.5 guardrails, AIBOM"),("P","IV-J3, brief"),("E","4.15 multimodal guardrails"),("P","guardrail span"),("P","Sec.6 safety remarks"),("E","L2 safety control; L6 approval gate"),("E","Fig.3 policy enforcement, RBAC, audit"),("E","5.4.2 escalate, policy store, Sec.7")],
"Infrastructure":[("E","Sec.2.2 Infrastructure layer"),("P","3.6 AI models, no deployment"),("A","covered only in background"),("A","design patterns only"),("A","no deployment artifacts"),("A","not discussed"),("E","L7 async/event, L8 platform"),("A","not a named layer"),("P","4.3 enforcement planes (network, endpoint), not serving")],
"Optimization loop":[("E","Sec.2.3.1 optimization loop"),("P","3.3 plan reflection; ranker feedback"),("P","IV-I learning"),("P","4.3, 4.9-4.11"),("A",""),("P","learning actions, 4.1"),("E","L9 improvement; T8 feedback to L0"),("A","not a named component"),("A","not visible in text read")],
"Typed inter-layer interfaces / data flows":[("E","Sec.2.3 four flows, Fig.flows"),("P","Figs.1-2 component links"),("A",""),("A",""),("P","Fig.2 artifact relationships"),("P","Fig.4B cycle"),("E","T1-T8 typed interactions, Table I"),("P","Alg.1"),("P","mediation points MP1-MP5")],
"Decide-vs-enforce ownership split across cross-cutting concerns":[("E","Table ownership, Sec.2.3.2"),("A",""),("A",""),("A",""),("A",""),("A",""),("E","boundary invariants I1-I4, IV-A"),("A",""),("E","reasoning plane decides; four planes enforce, 4.2-4.3")],
# extras
"EXTRA identity, access control, secrets":[("P","governance 'permissions' only"),("A",""),("A",""),("A",""),("A",""),("A",""),("E","L2 Access, Identity & Safety Control"),("E","Sec.4 RBAC/ABAC, secrets"),("E","identity plane 4.3.2")],
"EXTRA cost and budget control":[("P","opt. loop compute budgets; infra cost"),("A",""),("A",""),("A",""),("A",""),("A",""),("E","L9 cost analysis, IV-D"),("E","budgeted autonomy, Sec.3, Table 2"),("A","only latency budget 8.5")],
"EXTRA versioning, supply chain (AIBOM, co-versioning)":[("A",""),("E","3.5 AIBOM, co-versioning registry"),("A",""),("A",""),("P","LLM span name/version"),("A",""),("P","L8 release mgmt; Table VI"),("E","versioned prompts/tools, Sec.4, Table 2"),("P","versioned policy store, Fig.1")],
"EXTRA business/requirements design":[("A",""),("A",""),("A",""),("A",""),("A",""),("A",""),("E","L0 Business & Solution Design"),("A",""),("A","")],
"EXTRA model access, selection, composition":[("P","execution routing; infra serving"),("P","3.6 AI model choice, N-version"),("E","IV-B model types/composition"),("A",""),("P","LLM span"),("A",""),("E","L4 Model Access & Inference"),("P","agent core 'cognitive kernel'"),("A","")],
"EXTRA persona/role definition":[("A",""),("E","3.1 persona creator"),("P","IV-D role-playing"),("A",""),("P","agent span role/persona"),("A",""),("A",""),("A",""),("A","")],
"EXTRA reflection / self-critique":[("P","planning layer text, Reflexion"),("E","3.3 plan reflection"),("E","IV-H reflection"),("E","4.9-4.11"),("A",""),("P","reasoning/learning actions"),("A",""),("P","reflection-based plan revision, Sec.3"),("A","")],
"EXTRA explainability / contestability":[("A",""),("E","3.5 explainer"),("A",""),("P","4.11 human reflection, contestability"),("A",""),("A",""),("A",""),("A",""),("A","")],
"EXTRA privacy, compliance, data residency":[("P","governance 'compliance'"),("A",""),("A",""),("A",""),("A",""),("A",""),("P","L5 data governance"),("E","Sec.4, Table 2 residency, PII"),("E","data plane residency 4.3.4")],
"EXTRA async/event infrastructure":[("P","infra: queues"),("A",""),("A",""),("A",""),("A",""),("A",""),("E","L7 Async & Event Infrastructure"),("A",""),("A","")],
"EXTRA reliability patterns (circuit breaker, bounded loop, idempotency)":[("P","exec retries, txn; opt. loop circuit breakers"),("A",""),("A",""),("A",""),("A",""),("A",""),("A",""),("E","Sec.4, Table 1"),("P","fail-closed, rollback 4.4")],
}
with open("refmodels_matrix.tsv","w",newline="",encoding="utf8") as f:
    w=csv.writer(f,delimiter="\t"); w.writerow(["concern"]+M)
    for k,v in X.items():
        assert len(v)==9,k
        w.writerow([k]+[f"{c} [{e}]" if e else c for c,e in v])
core=[k for k in X if not k.startswith("EXTRA")][:12]
print("explicit/partial counts over 12 PAS concerns (11 layers + opt loop):")
for j,m in enumerate(M):
    e=sum(X[k][j][0]=="E" for k in core); p=sum(X[k][j][0]=="P" for k in core)
    ex=sum(X[k][j][0]=="E" for k in X if k.startswith("EXTRA")); exp=sum(X[k][j][0]=="P" for k in X if k.startswith("EXTRA"))
    print(m,e,p,"| extras E,P:",ex,exp)
