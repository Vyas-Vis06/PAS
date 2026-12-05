import csv
MAST_URL = "https://arxiv.org/html/2503.13657"
OW_URL = "https://genai.owasp.org/download/45674/"
# taxonomy, id, name, PAS owners, Yu2026 layers, Lu2024 components, note
F = [
("MAST","FM-1.1","Disobey task specification","PLAN","L3","LU_PLAN",""),
("MAST","FM-1.2","Disobey role specification","ORCH;GOV","L3","LU_INT(persona);LU_COORD",""),
("MAST","FM-1.3","Step repetition","ORCH","L3","LU_EXEC(task monitor)",""),
("MAST","FM-1.4","Loss of conversation history","MEM","L5","LU_MEM",""),
("MAST","FM-1.5","Unaware of termination conditions","ORCH","L3","LU_EXEC(task monitor)","PAS Sec 2.2 names termination as an orchestration semantic"),
("MAST","FM-2.1","Conversation reset","MEM;INT","L5","LU_MEM","session state is Interaction in PAS"),
("MAST","FM-2.2","Fail to ask for clarification","PLAN;INT","L3","LU_INT",""),
("MAST","FM-2.3","Task derailment","PLAN","L3","LU_PLAN",""),
("MAST","FM-2.4","Information withholding","ORCH","L3","LU_COORD",""),
("MAST","FM-2.5","Ignored other agent's input","ORCH","L3","LU_COORD",""),
("MAST","FM-2.6","Reasoning-action mismatch","PLAN;EVAL","L3;L9","LU_PLAN","detector EVAL = trajectory scoring"),
("MAST","FM-3.1","Premature termination","ORCH;EVAL","L3;L9","LU_EXEC(task monitor)",""),
("MAST","FM-3.2","No or incomplete verification","EVAL","L9","","Lu: continuous risk assessor is risk-metric monitoring, not task verification; coded none (low confidence)"),
("MAST","FM-3.3","Incorrect verification","EVAL","L9","","same as FM-3.2"),
("OWASP-ATM","T1","Memory Poisoning","MEM;GOV","L5","LU_MEM","PAS Sec 2.1 itself names poisoned memory as a governance concern"),
("OWASP-ATM","T2","Tool Misuse","GOV;TOOL","L6","LU_GUARD(execution)",""),
("OWASP-ATM","T3","Privilege Compromise","GOV","L2","","PAS has 'permissions' only under Governance; Lu has no identity/access component"),
("OWASP-ATM","T4","Resource Overload","INFRA;EXEC","L8;L7","","PAS: autoscaling, rate limits"),
("OWASP-ATM","T5","Cascading Hallucination Attacks","KNOW;GOV;EVAL","L5;L9","LU_RAG;LU_GUARD","grounding, output validation, scoring"),
("OWASP-ATM","T6","Intent Breaking & Goal Manipulation","PLAN;GOV","L3;L2","LU_PLAN;LU_GUARD",""),
("OWASP-ATM","T7","Misaligned & Deceptive Behaviors","GOV;EVAL","L2;L9","LU_GUARD;LU_RISK",""),
("OWASP-ATM","T8","Repudiation & Untraceability","OBS;GOV","L9;L6","LU_RECORDER","audit log is Governance in PAS Sec 2.2, record is Observability"),
("OWASP-ATM","T9","Identity Spoofing & Impersonation","GOV","L2","","low confidence for PAS: authentication not spelled out in PAS"),
("OWASP-ATM","T10","Overwhelming Human in the Loop","GOV","L3","LU_HUMAN",""),
("OWASP-ATM","T11","Unexpected RCE and Code Attacks","TOOL;GOV","L6","LU_GUARD(execution)","code-execution tool plus sandbox"),
("OWASP-ATM","T12","Agent Communication Poisoning","TOOL;GOV","L3","LU_COORD","PAS Tools layer carries messages between agents"),
("OWASP-ATM","T13","Rogue Agents in Multi-Agent Systems","GOV;OBS","L2;L9","LU_GUARD;LU_RISK",""),
("OWASP-ATM","T14","Human Attacks on Multi-Agent Systems","GOV;ORCH","L2;L3","LU_COORD",""),
("OWASP-ATM","T15","Human Manipulation","GOV;INT","L1;L2","LU_GUARD",""),
("OWASP-ATM","T16","Insecure Inter-Agent Protocol Abuse","TOOL;GOV","L6;L2","","MCP/A2A; Lu predates these protocols"),
("OWASP-ATM","T17","Supply Chain Compromise","","L8","LU_AIBOM","no PAS layer or mechanism owns component provenance; confirmed gap (see refmodels row 'versioning, supply chain')"),
]
def n(s): return len([x for x in s.split(";") if x])
rows=[]
for t,i,nm,p,y,l,note in F:
    rows.append([t,i,nm,p,n(p),y,n(y),l,n(l),MAST_URL if t=="MAST" else OW_URL,note])
with open("failure_coverage.tsv","w",newline="",encoding="utf8") as f:
    w=csv.writer(f,delimiter="\t")
    w.writerow(["taxonomy","mode_id","mode_name","PAS_owners","PAS_n","Yu2026_owners","Yu_n","Lu2024_owners","Lu_n","source_url","note"])
    w.writerows(rows)
def stats(rs,col):
    N=len(rs); z=sum(r[col]==0 for r in rs); o=sum(r[col]==1 for r in rs); m=sum(r[col]>=2 for r in rs)
    return f"n={N} none={z} ({z/N:.0%}) single={o} ({o/N:.0%}) multi={m} ({m/N:.0%})"
for name,sel in [("ALL",rows),("MAST",[r for r in rows if r[0]=="MAST"]),("OWASP",[r for r in rows if r[0]!="MAST"])]:
    print(name); [print("  ",lab,stats(sel,c)) for lab,c in [("PAS",4),("Yu",6),("Lu",8)]]
