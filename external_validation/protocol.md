# External-validity protocol (R1 point 5), written 2026-12-01 BEFORE any coding

Reviewer ask: apply PAS to independently developed systems; check whether layer boundaries, interfaces and governance responsibilities stay consistent; show practical advantage over existing reference models.
Coder: one LLM coder (Claude) working from official documentation only. All coding is LLM coding, not human judgement. A human co-author verifies a sample (verify_sheet.xlsx). Reported numbers are LLM-coded until that sheet is filled.

## 1. Selection rules
### 1.1 Systems
Rule: an agent framework or platform that (a) is open source with a public repository or is a major-vendor product, (b) has public official architecture/concept documentation, (c) is described by its maintainers as a framework/platform for building LLM agents, (d) was not designed by the PAS authors. The ten candidates were fixed by the review team before any documentation was read (LangGraph, Microsoft AutoGen / Agent Framework, CrewAI, OpenAI Agents SDK, Google ADK, Amazon Bedrock AgentCore, Semantic Kernel, LlamaIndex agents, OpenHands, Dify). No system is swapped for being a poor fit. A system is replaced only if its documentation cannot be opened at all, and any replacement is logged in summary.md. Popularity is not measured (not verified), so "widely used" is a selection motive, not a result.
Evidence: only pages actually opened; each row carries URL, access date, paraphrase (any quote under 15 words).
### 1.2 Reference models
Search for reference architectures, design-pattern catalogues, taxonomies of architecture options, or operational taxonomies for LLM / foundation-model agents. Include if (a) an arXiv/DOI page opens and bibliographic data can be read, (b) its main contribution is an architecture-level model (layers, components, patterns, or lifecycle) of agent systems, (c) it is independent of PAS. Surveys of one topic only (RAG alone, memory alone) are excluded. The "2 strongest" for step 3 = the two with most concerns coded explicit in the matrix (ties: more partial cells).
### 1.3 Failure taxonomies
Independently developed, published taxonomy of failure modes or threats for LLM agents or multi-agent systems with a named, enumerable list. Include 2-3 whose list can be read in full from a primary source. The unit is the taxonomy's lowest-level named mode.

## 2. Coding unit (systems)
A component is a documented, named feature or module in the system's official docs that a developer can configure or invoke (e.g. "Checkpointer", "Guardrails", "Handoffs", "Memory Bank"). Granularity = one heading or one named API concept in the architecture/concepts docs. Not coded: tutorials, connector lists (count as one unit "integrations"), marketing text, deprecated features. Units come from concept/architecture/feature pages only, so unit counts depend on the pages read (listed in sources.tsv) and are not comparable across systems in absolute terms.

## 3. Layer-assignment decision rules
Use the PAS layer definitions in revision/content/c02_pas.md (Sec. 2.2 paragraphs, Table 2). Assign the primary layer by documented *function*, not name:
- Interaction: ingests user/upstream requests, sessions, UI, streaming output to the client.
- Planning: decomposes goals / chooses next action / reflection / re-planning (including the agent loop in which the model chooses actions).
- Memory: state persisted across turns or sessions about the agent's own interaction history (session, long-term, user memory). Within-run workflow state is Orchestration unless documented as conversation memory.
- Knowledge: external authoritative data retrieval (RAG, indexes, knowledge bases).
- Tools: discovery, schema binding, invocation of external capabilities, MCP/A2A clients and servers, agent-as-tool wiring, and code-execution or browser tools (PAS Table 2 lists code execution under Tools).
- Orchestration: control flow among steps/agents (graphs, handoffs, group chats, workflows, hierarchies), shared run state.
- Execution: running steps reliably: parallelism, retries, checkpoint/durability, timeouts, model routing/fallback, caching, and the runtime in which ALL agent actions are carried out.
- Evaluation: benchmarks, eval suites, online scoring, release gates.
- Observability: tracing, logging, metrics, replay.
- Governance: guardrails, permissions/authz, human approval, policy engines, audit, content filters, sandbox as a *security* control.
- Infrastructure: model serving/hosting, compute, scaling, managed storage, deployment runtimes, platform identity plumbing.
- UNASSIGNABLE: none of the eleven fits (function is a concern PAS does not name). Record the concern name. OPT_LOOP only if documented as automatic reconfiguration from telemetry.
Tie rules: (i) a security-restricting function is Governance even if implemented inside Tools/Execution ("function not location"); (ii) a sandbox attached to a code-execution/browser TOOL is Tools, with Governance as second layer where the docs also describe isolation as a security measure (BV); a sandbox that hosts all agent actions is Execution, with Governance as second layer where isolation is described as protection (BV); (iii) managed-platform infrastructure features are Infrastructure.
Secondary layer: recorded only when the docs for that unit state a second function explicitly.

## 4. Boundary violation
A unit is a boundary violation (BV) if its documented description requires two or more PAS layers to describe fully, i.e. the docs state two functions of different layers in the same unit and neither is incidental (incidental = merely consuming another layer's output). Each BV is recorded with its layer pair and classified:
- BV-adjacent: pair PAS itself treats as overlapping or adjacent in its text (Orchestration+Execution, Planning+Orchestration, Memory+Knowledge, Tools+Execution).
- BV-structural: any other pair (e.g. Memory+Governance, Tools+Governance).
The headline count is all BVs; the adjacent share is reported separately. The adjacent/structural split is a post-hoc analysis choice and is flagged as such.
When unsure between single layer and BV, code single layer with confidence=low.

## 5. Interface match
PAS defines four flows (request, context, control, optimization). Seven interfaces are checked: I1 request -> planner task (Interaction->Planning); I2 planner <-> tool step/observation; I3 memory/knowledge -> planner context; I4 orchestration <-> execution; I5 trace stream observability -> evaluation; I6 governance decision (allow/deny/modify/escalate) returned to orchestration/execution with a blocking effect; I7 optimization write-back to execution config.
Match = a documented, named API/event/hook implements the interface between components assigned to those two layers. Partial = achieved only by user code or by one fused component with no separable interface. Absent = not documented. N/A = a layer in the pair does not exist in the system (e.g. no planner).

## 6. Governance placement
Governance units are recorded with enforcement position (input admission / pre-tool-call / post-tool-call / output / platform policy / human approval). Tests: (a) PAS rule "enforcement point before every outward action": is there a documented pre-action hook on tool calls (yes/partial/no); (b) is the governance decision recorded in trace/audit (yes/partial/no); (c) cross-cutting (applies across layers) or local. Consistent with PAS = a separable governance unit able to stop an action before external effect, distinct from the tool implementation. Inconsistent = governance only in prompts/tool code, or absent.

## 7. Reference-model matrix
Rows: PAS concerns (11 layers, optimization loop, interfaces/data flows, cross-cutting ownership split) plus extra concerns found in other models and not in PAS. Cell = explicit (named component/section devoted to it), partial (inside another component, or one sentence/pattern), absent. Evidence = section/figure/table identifier of the page opened. If only the abstract was readable, cells are capped at partial and flagged abstract-only.

## 8. Failure-taxonomy mapping
Each mode maps to the PAS layer(s) responsible for preventing or detecting it. Primary owner = layer whose correct function would prevent the mode; add detectors only where the taxonomy text states detection. Report per model: share with exactly one owner, 2+, none. "None" = no layer/component of the model has responsibility for the mode. The same rules apply to the two strongest reference models using their own component lists. No ground truth exists. None-share is the main coverage metric; multi-owner share is a diagnostic of ambiguity. Limit: PAS authors design the mapping and PAS has 11 layers, so coverage may be inflated against coarser models.

## 9. Declared limits
LLM coder, single pass, no double coding; docs change and are marketing-adjacent; coder bias toward finding a fit; unit counts depend on pages read; no inter-rater agreement until humans fill verify_sheet.xlsx.

## 10. Amendment log
2026-12-01, before any row was written to systems_mapping.tsv but after reading documentation: (a) code-execution tools moved from Execution to Tools to match PAS Table 2 (protocol text had contradicted the PAS source); sandbox rule (ii) rewritten accordingly. (b) The adjacent-pair list in Sec. 4 was NOT widened; pairs such as Observability+Evaluation and Infrastructure+Execution are coded structural, and summary.md gives a sensitivity figure under a looser rule.
