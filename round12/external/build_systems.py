import csv, collections
D = "2026-12-01"
U = {
 "LG_OV": "https://docs.langchain.com/oss/python/langgraph/overview",
 "LG_PE": "https://docs.langchain.com/oss/python/langgraph/persistence",
 "LG_IN": "https://docs.langchain.com/oss/python/langgraph/interrupts",
 "AG_AR": "https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/core-concepts/architecture.html",
 "MA_OV": "https://learn.microsoft.com/en-us/agent-framework/overview/agent-framework-overview",
 "MA_MW": "https://learn.microsoft.com/en-us/agent-framework/concepts/agents/middleware/",
 "MA_WF": "https://learn.microsoft.com/en-us/agent-framework/concepts/workflows/",
 "CR_IN": "https://docs.crewai.com/en/introduction",
 "CR_TA": "https://docs.crewai.com/en/concepts/tasks",
 "CR_ME": "https://docs.crewai.com/en/concepts/memory",
 "CR_KN": "https://docs.crewai.com/en/concepts/knowledge",
 "CR_OB": "https://docs.crewai.com/en/observability/overview",
 "OA_OV": "https://openai.github.io/openai-agents-python/",
 "OA_GR": "https://openai.github.io/openai-agents-python/guardrails/",
 "OA_TR": "https://openai.github.io/openai-agents-python/tracing/",
 "OA_HI": "https://openai.github.io/openai-agents-python/human_in_the_loop/",
 "AD_OV": "https://adk.dev/",
 "AD_SA": "https://adk.dev/safety/",
 "AD_SE": "https://adk.dev/sessions/",
 "AD_EV": "https://adk.dev/evaluate/",
 "AC_OV": "https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html",
 "AC_PO": "https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy.html",
 "AC_OP": "https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/optimization.html",
 "SK_OV": "https://learn.microsoft.com/en-us/semantic-kernel/overview/",
 "SK_FI": "https://learn.microsoft.com/en-us/semantic-kernel/concepts/enterprise-readiness/filters",
 "SK_OB": "https://learn.microsoft.com/en-us/semantic-kernel/concepts/enterprise-readiness/observability/",
 "SK_AA": "https://learn.microsoft.com/en-us/semantic-kernel/frameworks/agent/agent-architecture",
 "LI_AG": "https://developers.llamaindex.ai/python/framework/understanding/agent/",
 "LI_HI": "https://developers.llamaindex.ai/python/framework/understanding/agent/human_in_the_loop/",
 "OH_RT": "https://docs.openhands.dev/openhands/usage/architecture/runtime",
 "OH_SD": "https://docs.openhands.dev/sdk/arch/overview",
 "OH_SE": "https://docs.openhands.dev/sdk/guides/security",
 "DF_IN": "https://docs.dify.ai/en/use-dify/getting-started/introduction",
 "DF_LG": "https://docs.dify.ai/en/use-dify/monitor/logs",
 "DF_KB": "https://docs.dify.ai/en/use-dify/knowledge/readme",
 "DF_HI": "https://docs.dify.ai/en/cloud/use-dify/nodes/human-input",
 "DF_KC": "https://docs.dify.ai/en/learn/key-concepts",
}
# system, unit, layer, second layers ('+'), unassignable concern, confidence, src, paraphrase
R = [
# LangGraph
("LangGraph","Graph runtime (state, nodes, edges)","ORCH","","","med","LG_OV","Workflows are graphs of shared state, nodes and edges; deterministic and model-driven nodes mix"),
("LangGraph","Subgraphs","ORCH","","","med","LG_PE","Nested graphs with their own checkpoint namespace"),
("LangGraph","Checkpointers (thread state)","EXEC","MEM","","high","LG_PE","Same component gives thread-scoped short-term memory, fault tolerance, HITL resume and time travel"),
("LangGraph","Stores (long-term memory)","MEM","","","high","LG_PE","Cross-thread durable memory outside graph state"),
("LangGraph","Threads (thread_id)","INT","MEM","","low","LG_PE","Identifies separate conversations or runs"),
("LangGraph","Time travel","OBS","","","low","LG_PE","Inspect or return to earlier checkpointed states"),
("LangGraph","interrupt() human-in-the-loop","GOV","ORCH","","med","LG_IN","Runtime suspends and resumes; the application decides what counts as approval; can sit inside a tool before it acts"),
("LangGraph","Streaming","INT","","","med","LG_OV","Emits tokens, state updates and events during the run"),
("LangGraph","LangSmith observability (tracing, evaluation, monitoring)","OBS","EVAL","","med","LG_OV","One product traces requests, evaluates outputs and monitors deployments"),
("LangGraph","LangSmith Engine","OPT","","","low","LG_OV","Detects issues in traces and proposes fixes that can become pull requests"),
("LangGraph","LangSmith Agent Server","INFRA","","","med","LG_OV","Deploys and scales stateful agents; handles checkpoint storage"),
("LangGraph","Studio / Fleet (visual and no-code authoring)","UNASSIGNABLE","","development-time authoring tooling","med","LG_OV","Visual prototyping and no-code agent builder"),
("LangGraph","Deep Agents harness","PLAN","TOOL+MEM","","low","LG_OV","Built on LangGraph; adds planning, subagents, filesystem tools and context management"),
# AutoGen
("AutoGen","Agent runtime (standalone)","ORCH","GOV","","low","AG_AR","Handles agent messaging, identity and lifecycle and enforces security and privacy boundaries"),
("AutoGen","Distributed runtime (host servicer, workers, gateways)","INFRA","","","med","AG_AR","Multi-process runtime routing messages between workers on different machines"),
("AutoGen","Agents and messages","ORCH","","","med","AG_AR","Agents exchange messages through the runtime"),
("AutoGen","Agent identity and lifecycle","ORCH","","","low","AG_AR","Separate page (navigation only)"),
("AutoGen","Topics and subscriptions","ORCH","","","low","AG_AR","Topic-based messaging (navigation only)"),
("AutoGen","Model clients","INFRA","","","low","AG_AR","Clients for connecting to AI models"),
("AutoGen","Tools and Workbench (MCP)","TOOL","","","med","AG_AR","Functions the model can call; workbench with MCP support"),
("AutoGen","Code execution sandboxes","TOOL","GOV","","med","AG_AR","Isolated environments for running generated code"),
("AutoGen","Model context stores","MEM","","","low","AG_AR","Storage for model context"),
("AutoGen","Multi-agent design patterns (group chat, handoffs, sequential, concurrent)","ORCH","","","low","AG_AR","Pattern pages listed in navigation"),
("AutoGen","Reflection pattern","PLAN","","","low","AG_AR","Listed in design-pattern navigation"),
("AutoGen","Intervention handler (termination, user approval for tool execution)","GOV","ORCH","","low","AG_AR","Cookbook entries in navigation only; page not read"),
("AutoGen","Logging and OpenTelemetry","OBS","","","low","AG_AR","Navigation entries only"),
("AutoGen","Component config (declarative serialization)","UNASSIGNABLE","","declarative configuration/packaging","low","AG_AR","Navigation entry only"),
# Microsoft Agent Framework
("MS Agent Framework","Agents (LLM + tools + MCP)","PLAN","","","med","MA_OV","Agents use LLMs to process input, call tools and MCP servers and answer"),
("MS Agent Framework","Harness Agent","PLAN","MEM+GOV+OBS","","med","MA_OV","One opinionated agent bundles planning/todos, compaction, memory, tool approval and observability"),
("MS Agent Framework","Workflows (executors, edges, supersteps)","ORCH","EXEC","","high","MA_WF","Graph workflows with checkpoints at superstep boundaries"),
("MS Agent Framework","Workflow human-in-the-loop (request_info)","GOV","ORCH","","low","MA_WF","Human input requested through a workflow executor"),
("MS Agent Framework","Agent session (state)","MEM","","","med","MA_OV","Session for state management"),
("MS Agent Framework","Context providers (agent memory)","MEM","","","med","MA_OV","Providers supply agent memory"),
("MS Agent Framework","Agent middleware","GOV","OBS+EXEC","","high","MA_MW","Generic interceptor for logging, security validation and error handling around a run"),
("MS Agent Framework","Function middleware","GOV","OBS","","high","MA_MW","Intercepts each tool call for validation and execution control; can terminate"),
("MS Agent Framework","Chat middleware","GOV","OBS","","med","MA_MW","Intercepts every request to the model"),
("MS Agent Framework","Middleware termination","GOV","","","high","MA_MW","Raising MiddlewareTermination stops the chain, e.g. for security checks"),
("MS Agent Framework","Agent Hooks (fail-closed control boundary)","GOV","","","med","MA_MW","Described as a standardized fail-closed boundary spanning agent, chat and function middleware"),
("MS Agent Framework","Tool approval mode","GOV","","","med","MA_MW","Sample notes approval_mode should be always_require in production"),
("MS Agent Framework","Model clients","INFRA","","","low","MA_OV","Chat completion and responses clients"),
("MS Agent Framework","Declarative agents","UNASSIGNABLE","","declarative configuration/packaging","low","MA_OV","Mentioned as not implemented in Go"),
# CrewAI
("CrewAI","Flows (event-driven process, state, control logic)","ORCH","","","med","CR_IN","Backbone process definition with state, events, conditionals and loops"),
("CrewAI","Crews and task delegation","ORCH","","","med","CR_IN","Teams of agents; tasks assigned by capability"),
("CrewAI","Agents (role, goal, tools)","PLAN","","","med","CR_IN","Role-based specialists"),
("CrewAI","Tools","TOOL","","","med","CR_IN","Connect agents to APIs, databases, utilities"),
("CrewAI","Enterprise security","GOV","","","low","CR_IN","Named, but page gives no details"),
("CrewAI","Task guardrails","GOV","","","high","CR_TA","Validates task output before the next task, retries on failure"),
("CrewAI","Task human input","GOV","","","med","CR_TA","Person reviews the agent final answer"),
("CrewAI","Structured output (pydantic/json)","UNASSIGNABLE","","structured-output typing","med","CR_TA","Converts answer to a schema; non-blocking"),
("CrewAI","Task callbacks, context passing","ORCH","","","low","CR_TA","Function after task; outputs of earlier tasks passed as input"),
("CrewAI","Async task execution","EXEC","","","med","CR_TA","Task runs in background; later task waits on it"),
("CrewAI","Unified memory (scopes, slices, consolidation)","MEM","","","high","CR_ME","Hierarchical scopes, read-only slices, private flags, consolidation"),
("CrewAI","Knowledge (sources, vector store, query rewriting)","KNOW","","","high","CR_KN","Sources indexed in local vector DB; LLM rewrites query"),
("CrewAI","Observability via third-party tools","OBS","","","med","CR_OB","Page lists only external tracing platforms"),
("CrewAI","Evaluation via third-party service","EVAL","","","low","CR_OB","One external service named for QA"),
# OpenAI Agents SDK
("OpenAI Agents SDK","Agents (instructions, tools, built-in loop)","PLAN","","","med","OA_OV","LLM with instructions and tools run in a loop until done"),
("OpenAI Agents SDK","Runner and Results","EXEC","ORCH","","low","OA_OV","Runner executes agents; results carry interruptions and resume state"),
("OpenAI Agents SDK","Handoffs and Python-first orchestration","ORCH","","","med","OA_OV","Delegation between agents; coordination in ordinary code"),
("OpenAI Agents SDK","Agents as tools","TOOL","","","med","OA_OV","One agent delegates a subtask as a tool"),
("OpenAI Agents SDK","Function tools, MCP tools, hosted tools","TOOL","","","high","OA_OV","Schemas generated from functions; remote MCP; vendor-hosted tools"),
("OpenAI Agents SDK","Input and output guardrails","GOV","","","high","OA_GR","Input check only for first agent, output only for the final one; tripwire halts run"),
("OpenAI Agents SDK","Tool guardrails","GOV","","","high","OA_GR","Run before and after function tools; can skip call; handoffs and hosted tools excluded"),
("OpenAI Agents SDK","Human approval (needs_approval)","GOV","","","high","OA_HI","Runner pauses before the tool runs; approve or reject then resume"),
("OpenAI Agents SDK","Sessions","MEM","","","high","OA_OV","Persistent working context across turns"),
("OpenAI Agents SDK","Tracing (traces, spans, processors)","OBS","","","high","OA_TR","Spans include agent, generation, function, guardrail, handoff; external exporters"),
("OpenAI Agents SDK","Trace-linked evaluation/fine-tuning","EVAL","","","low","OA_OV","Tracing links to vendor evaluation and fine-tuning tools"),
("OpenAI Agents SDK","Sandbox agents","TOOL","GOV","","low","OA_OV","Agents work in isolated workspaces with manifests and resumable sessions"),
("OpenAI Agents SDK","Realtime and voice agents","INT","","","med","OA_OV","Low-latency voice with interruption handling"),
("OpenAI Agents SDK","Model providers","INFRA","","","low","OA_OV","OpenAI and other providers"),
# Google ADK
("Google ADK","LLM agents","PLAN","","","med","AD_OV","Agents from name, model, instruction"),
("Google ADK","Workflow agents (sequential, loop, parallel)","ORCH","","","high","AD_OV","Template patterns for execution order"),
("Google ADK","Graph workflows (ADK 2.0)","ORCH","EXEC","","med","AD_OV","Graph orchestration with routes, human input and retries"),
("Google ADK","Tools (function, MCP, OpenAPI, auth)","TOOL","","","high","AD_OV","Tool types and tool authentication"),
("Google ADK","Search grounding","KNOW","","","med","AD_OV","Google Search grounding"),
("Google ADK","Sessions, state, events","MEM","","","high","AD_SE","Session history and per-session state; services manage them"),
("Google ADK","Long-term memory (MemoryService)","MEM","","","high","AD_SE","Searchable store spanning past sessions"),
("Google ADK","Context management","MEM","EXEC","","med","AD_OV","Compresses older turns and caches model context"),
("Google ADK","Artifacts","MEM","","","low","AD_OV","Files produced or used during runs"),
("Google ADK","Skills","UNASSIGNABLE","","prompt/skill/template management","low","AD_OV","Reusable capabilities agents can use"),
("Google ADK","Callbacks and plugins","GOV","OBS","","med","AD_OV","Hooks at defined execution points; plugins add behavior"),
("Google ADK","Before Tool Callback","GOV","","","high","AD_SA","Per-agent hook before a tool call runs"),
("Google ADK","In-tool guardrails","GOV","TOOL","","high","AD_SA","Policy values in tool context checked inside the tool before the query"),
("Google ADK","Safety plugins (Gemini-as-judge, Model Armor, PII redaction)","GOV","","","high","AD_SA","Runner-level plugins on inputs, tool I/O and responses"),
("Google ADK","Agent-Auth and User Auth","GOV","","","med","AD_SA","Service identity or user OAuth token used when a tool acts"),
("Google ADK","Gemini content filters, output escaping","GOV","","","med","AD_SA","Model-output filters; escaping at UI rendering"),
("Google ADK","Sandboxed code execution","TOOL","GOV","","med","AD_SA","Hosted or custom executor listed as a safety mechanism"),
("Google ADK","VPC Service Controls","GOV","","","low","AD_SA","Network perimeter set by cloud administrator"),
("Google ADK","Evaluation (evalsets, criteria, user simulation)","EVAL","","","high","AD_EV","Trajectory and response scoring, LLM-judged metrics, simulation, CLI/pytest"),
("Google ADK","Observability (logging, metrics, tracing)","OBS","","","med","AD_OV","Listed feature"),
("Google ADK","Deployment (containers, Agent Runtime, Cloud Run, GKE)","INFRA","","","high","AD_OV","Managed and self-hosted options"),
("Google ADK","A2A protocol","TOOL","","","med","AD_OV","Standard for agent-to-agent communication"),
("Google ADK","Live and voice agents; web UI/API server","INT","","","med","AD_OV","Real-time speech; runtime interfaces"),
("Google ADK","Visual builder, Agents CLI","UNASSIGNABLE","","development-time authoring tooling","med","AD_OV","Scaffold, build, test, deploy"),
("Google ADK","Models and model routing","INFRA","","","low","AD_OV","Many providers plus routing"),
# AgentCore
("Bedrock AgentCore","Harness (managed agent loop)","PLAN","ORCH+TOOL+MEM+INFRA","","med","AC_OV","Single API call handles orchestration, tool execution, memory and response in isolated microVM"),
("Bedrock AgentCore","Runtime","INFRA","","","high","AC_OV","Serverless runtime with session isolation and built-in identity"),
("Bedrock AgentCore","Memory","MEM","","","high","AC_OV","Short-term and long-term memory, shareable across agents"),
("Bedrock AgentCore","Gateway","TOOL","","","high","AC_OV","Converts APIs and Lambda into MCP tools; connects MCP servers"),
("Bedrock AgentCore","Identity","GOV","INFRA","","low","AC_OV","Agent identity, access and authentication compatible with existing IdPs"),
("Bedrock AgentCore","Code Interpreter","TOOL","GOV","","med","AC_OV","Isolated sandbox for executing code"),
("Bedrock AgentCore","Browser","TOOL","","","high","AC_OV","Managed cloud browser runtime"),
("Bedrock AgentCore","Observability","OBS","","","high","AC_OV","Trace, debug and monitor via OTEL-compatible telemetry"),
("Bedrock AgentCore","Payments","TOOL","GOV","","med","AC_OV","Agent payments with spending limits and buyer approval"),
("Bedrock AgentCore","Evaluations","EVAL","","","high","AC_OV","Evaluates sessions, traces and spans before and after deployment"),
("Bedrock AgentCore","Optimization (recommendations, config bundles, A/B)","OPT","","","high","AC_OP","Uses traces and evaluators to change versioned prompt/tool-description config; A/B traffic split"),
("Bedrock AgentCore","Policy","GOV","","","high","AC_PO","Cedar policies intercept every tool call at Gateway before execution; decisions logged"),
("Bedrock AgentCore","Registry","TOOL","GOV","","med","AC_OV","Catalog of agents, MCP servers and tools with publish/review/approve workflow"),
# Semantic Kernel
("Semantic Kernel","Kernel (model-request to function-call middleware)","TOOL","","","low","SK_OV","Translates model requests into function calls and returns results"),
("Semantic Kernel","Plugins (existing code and OpenAPI)","TOOL","","","high","SK_OV","Existing APIs exposed to models"),
("Semantic Kernel","Function invocation filter","GOV","EXEC+OBS","","high","SK_FI","Can override results, retry, handle exceptions; without next() the call does not run"),
("Semantic Kernel","Prompt render filter","GOV","KNOW+EXEC","","med","SK_FI","Modify or block prompt; examples PII redaction, RAG, semantic caching"),
("Semantic Kernel","Auto function invocation filter","ORCH","","","med","SK_FI","Can terminate the automatic function-calling loop"),
("Semantic Kernel","Logs, metrics, traces (OpenTelemetry)","OBS","","","high","SK_OB","Spans per function, model call and auto-invocation loop"),
("Semantic Kernel","Agent types","PLAN","","","med","SK_AA","Abstract Agent with several concrete types"),
("Semantic Kernel","AgentThread","MEM","","","med","SK_AA","Conversation state abstraction"),
("Semantic Kernel","Agent orchestration (concurrent, sequential, handoff, group chat, Magentic)","ORCH","","","high","SK_AA","Prebuilt patterns, data transforms, optional human participation"),
("Semantic Kernel","Templating","UNASSIGNABLE","","prompt/skill/template management","med","SK_AA","Templated agent instructions"),
("Semantic Kernel","Declarative YAML spec","UNASSIGNABLE","","declarative configuration/packaging","low","SK_AA","Experimental spec to build agents"),
("Semantic Kernel","AI connectors","INFRA","","","low","SK_OV","Connectors to models"),
# LlamaIndex
("LlamaIndex agents","FunctionAgent, ReActAgent, CodeActAgent","PLAN","","","med","LI_AG","Agent types with different tool-calling strategies"),
("LlamaIndex agents","AgentWorkflow and multi-agent patterns","ORCH","","","med","LI_AG","Prebuilt multi-agent management"),
("LlamaIndex agents","Workflows (branches, loops, concurrency, errors) and state","ORCH","EXEC","","med","LI_AG","Custom agentic flows with state across steps"),
("LlamaIndex agents","Tools (functions or query engines)","TOOL","KNOW","","med","LI_AG","A tool may be a full query engine"),
("LlamaIndex agents","Streaming","INT","","","med","LI_AG","Streams output and events"),
("LlamaIndex agents","Human in the loop","GOV","ORCH","","med","LI_HI","Tool emits input-required event and waits; app decides; context can be saved and resumed"),
("LlamaIndex agents","Structured output","UNASSIGNABLE","","structured-output typing","low","LI_AG","Responses in a defined format"),
("LlamaIndex agents","Agent memory","MEM","","","low","LI_AG","Covered under deployment guides (navigation only)"),
("LlamaIndex agents","Observability callbacks","OBS","","","low","LI_AG","Callbacks and instrumentation"),
("LlamaIndex agents","Evaluation","EVAL","","","low","LI_AG","Measuring agent quality (listed)"),
("LlamaIndex agents","Deployment (servers, llamactl, LlamaCloud)","INFRA","","","med","LI_AG","Workflows as servers"),
# OpenHands
("OpenHands","Agent (reasoning-action loop)","PLAN","","","high","OH_SD","Calls LLM and executes tools"),
("OpenHands","Conversation","MEM","INT","","low","OH_SD","Tracks conversation state and lifecycle"),
("OpenHands","Tool system and MCP","TOOL","","","high","OH_SD","Typed action, observation and executor blocks"),
("OpenHands","Skills","UNASSIGNABLE","","prompt/skill/template management","med","OH_SD","Reusable prompts activated by triggers"),
("OpenHands","Condenser","MEM","","","high","OH_SD","Compresses history to control tokens"),
("OpenHands","Security analyzer","GOV","","","high","OH_SE","Rates each action LOW/MEDIUM/HIGH before it runs; classifies but does not block"),
("OpenHands","Confirmation policy","GOV","","","high","OH_SE","AlwaysConfirm, NeverConfirm, ConfirmRisky; conversation waits for approval"),
("OpenHands","Event stream","ORCH","","","med","OH_RT","Carries actions to runtime and observations back"),
("OpenHands","Docker sandbox and action execution server","EXEC","GOV","","high","OH_RT","Container where all actions run; protects host and isolates projects"),
("OpenHands","Runtime plugins (Jupyter, VS Code)","TOOL","","","med","OH_RT","Extensions loaded in the action server"),
("OpenHands","Workspace","INFRA","","","med","OH_SD","Local or remote place where the agent runs"),
("OpenHands","LLM interface","INFRA","EXEC+OBS","","low","OH_SD","Provider-agnostic with retry and telemetry"),
# Dify
("Dify","Workflow and Chatflow engine (If-Else, Iteration, Loop)","ORCH","","","med","DF_KC","Visual workflow; chatflow adds memory and streaming"),
("Dify","Agent app / Agent node","PLAN","","","med","DF_KC","Agent apps run on same engine"),
("Dify","Knowledge base and Knowledge Retrieval node","KNOW","","","high","DF_KB","Chunking, index methods, retrieval settings, external KB, pipelines"),
("Dify","Tool nodes, HTTP Request, Plugins","TOOL","","","med","DF_IN","Plugins add tools, models and integrations"),
("Dify","Conversation variables / memory","MEM","","","med","DF_KC","Chatflow-only values persisting across turns"),
("Dify","Environment variables (Secret type)","GOV","","","low","DF_KC","Secret type keeps API keys out of exports"),
("Dify","Human Input node","GOV","ORCH","","med","DF_HI","Pauses workflow, sends form by web or email, decision selects path"),
("Dify","Logs (runs, node traces, feedback)","OBS","EVAL","","med","DF_LG","Node-by-node traces, token and latency, ratings and feedback"),
("Dify","Annotations","KNOW","EVAL","","low","DF_LG","Improved replies paired with questions and reused as annotated reply"),
("Dify","Publishing (web app, REST API, MCP server)","INT","","","med","DF_IN","Apps exposed via web app or API"),
("Dify","Cloud and self-host","INFRA","","","med","DF_IN","Managed platform or Docker Compose"),
("Dify","DSL export, difyctl CLI","UNASSIGNABLE","","declarative configuration/packaging","low","DF_KC","YAML app description and command-line runner"),
]
ADJ = {frozenset(p) for p in [("ORCH","EXEC"),("PLAN","ORCH"),("MEM","KNOW"),("TOOL","EXEC")]}
rows = []
for i,(s,u,l,sec,un,c,k,p) in enumerate(R,1):
    secs = [x for x in sec.split("+") if x]
    bv = 1 if secs else 0
    typ = ""
    if bv:
        typ = "adjacent" if all(frozenset((l,x)) in ADJ for x in secs) else "structural"
    rows.append([f"S{i:03d}",s,u,l,sec,bv,typ,un,c,k,U[k],D,p])
hdr = ["row_id","system","unit","layer","second_layers","boundary_violation","bv_type","unassignable_concern","confidence","src_key","url","accessed","paraphrase"]
with open("systems_mapping.tsv","w",newline="",encoding="utf8") as f:
    w = csv.writer(f,delimiter="\t"); w.writerow(hdr); w.writerows(rows)
# sources
used = sorted({r[9] for r in rows})
with open("sources_systems.tsv","w",newline="",encoding="utf8") as f:
    w = csv.writer(f,delimiter="\t"); w.writerow(["key","url","accessed"]); [w.writerow([k,U[k],D]) for k in used]
# summary
GOVI = {  # system: (pre_tool_hook, decision_recorded, separable_gov_unit, note)
 "LangGraph":("partial","no","no","only interrupt(); no guardrail feature on pages read"),
 "AutoGen":("partial","no","unclear","intervention handler in navigation only"),
 "MS Agent Framework":("yes","partial","yes","middleware, termination, Agent Hooks, approval mode"),
 "CrewAI":("no","no","partial","task-output guardrail and human review after output; no pre-tool hook documented"),
 "OpenAI Agents SDK":("yes","yes","yes","guardrail spans traced; input/output guardrails limited to first/last agent; handoffs and hosted tools bypass tool guardrails"),
 "Google ADK":("yes","not_stated","partial","Before Tool Callback and plugins separable; in-tool guardrails live inside tool code"),
 "Bedrock AgentCore":("yes","yes","yes","Policy at Gateway outside agent code; decisions in CloudWatch"),
 "Semantic Kernel":("yes","not_stated","yes","filters; skipping next() blocks"),
 "LlamaIndex agents":("partial","no","no","HITL event inside a tool, app decides"),
 "OpenHands":("yes","not_stated","yes","analyzer + confirmation policy; execute_tool bypasses both"),
 "Dify":("no","no","no","Human Input node only; moderation not on pages read"),
}
IF = {  # I1..I7
 "LangGraph":"P P P P M P P","AutoGen":"P P P P P P A","MS Agent Framework":"M M M P P M A","CrewAI":"A P M P P P A",
 "OpenAI Agents SDK":"M M M P P M A","Google ADK":"M M M P P M A","Bedrock AgentCore":"M M M P M M P",
 "Semantic Kernel":"P M P P P M A","LlamaIndex agents":"P M P P P P A","OpenHands":"M M P M A M A","Dify":"M M M P P P A"}
systems = list(dict.fromkeys(r[1] for r in rows))
out=[["system","units","gov_units","unassignable_units","bv_total","bv_adjacent","bv_structural","low_conf_units","layers_present(of 11)","layers_absent","I1","I2","I3","I4","I5","I6","I7","gov_pre_tool_hook","gov_decision_recorded","gov_separable_unit","gov_note"]]
L11 = ["INT","PLAN","MEM","KNOW","TOOL","ORCH","EXEC","EVAL","OBS","GOV","INFRA"]
for s in systems:
    rs=[r for r in rows if r[1]==s]
    pres={r[3] for r in rs}|{x for r in rs for x in r[4].split("+") if x}
    prim={r[3] for r in rs}
    absent=[l for l in L11 if l not in prim]
    g=GOVI[s]; i=IF[s].split()
    out.append([s,len(rs),sum(r[3]=="GOV" for r in rs),sum(r[3]=="UNASSIGNABLE" for r in rs),sum(r[5] for r in rs),
      sum(r[6]=="adjacent" for r in rs),sum(r[6]=="structural" for r in rs),sum(r[8]=="low" for r in rs),
      len([l for l in L11 if l in prim]),",".join(absent),*i,*g])
with open("system_summary.tsv","w",newline="",encoding="utf8") as f:
    csv.writer(f,delimiter="\t").writerows(out)
tot=len(rows); print(tot, sum(r[5] for r in rows), collections.Counter(r[6] for r in rows), collections.Counter(r[3] for r in rows))
for o in out[1:]: print(o[:9], o[9])
