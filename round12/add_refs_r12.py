"""Add round-12 references (final round: four late-eligible studies of Section 2.5, full texts in round12/gap2) to refs_springer.json and recompute sort order + a/b suffixes.
Idempotent. Re-run after prisma/springer_refs.py if that is ever re-run (it rebuilds the file from scratch).
Titles/venues: arXiv pages opened 1-3 Dec 2026 (round12/external/new_refs.md); web titles from the pages, 3 Dec 2026.
"""
import json, os, re, unicodedata

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'refs_springer.json')
ACC = 'Accessed 3 December 2026'
NEW = {
 'lu2024refarch': "Lu Q, Zhu L, Xu X, Xing Z, Harrer S, Whittle J (2024) Towards responsible generative AI: A reference architecture for designing foundation model based agents. arXiv preprint arXiv:2311.13148. https://doi.org/10.48550/arXiv.2311.13148",
 'zhou2024taxonomy': "Zhou J, Lu Q, Chen J, Zhu L, Xu X, Xing Z, Harrer S (2024) A taxonomy of architecture options for foundation model-based agents: Analysis and decision model. arXiv preprint arXiv:2408.02920. https://doi.org/10.48550/arXiv.2408.02920",
 'liu2024patterns': "Liu Y, Lo SK, Lu Q, Zhu L, Zhao D, Xu X, Harrer S, Whittle J (2024) Agent design pattern catalogue: A collection of architectural patterns for foundation model based agents. arXiv preprint arXiv:2405.10467. https://doi.org/10.48550/arXiv.2405.10467",
 'dong2024agentops': "Dong L, Lu Q, Zhu L (2024) AgentOps: Enabling observability of LLM agents. arXiv preprint arXiv:2411.05285. https://doi.org/10.48550/arXiv.2411.05285",
 'yu2026enterprise': "Yu M, Rabhi F, Zhu L, Lu Q (2026) A reference architecture for integrating agentic AI into enterprise software: Responsibilities, interactions, and variability. arXiv preprint arXiv:2610.14818. https://doi.org/10.48550/arXiv.2610.14818",
 'alenezi2026evolution': "Alenezi M (2026) From prompt-response to goal-directed systems: The evolution of agentic AI software architecture. arXiv preprint arXiv:2602.10479. https://doi.org/10.48550/arXiv.2602.10479",
 'tallam2026fiveplane': "Tallam K (2026) A five-plane reference architecture for runtime governance of production AI agents. arXiv preprint arXiv:2606.12320. https://doi.org/10.48550/arXiv.2606.12320",
 'cemri2025mast': "Cemri M, Pan MZ, Yang S, Agrawal LA, Chopra B, Tiwari R, Keutzer K, Parameswaran A, Klein D, Ramchandran K, Zaharia M, Gonzalez JE, Stoica I (2025) Why do multi-agent LLM systems fail? arXiv preprint arXiv:2503.13657. https://doi.org/10.48550/arXiv.2503.13657",
 'reddy2025echoleak': "Reddy P, Gujral AS (2025) EchoLeak: The first real-world zero-click prompt injection exploit in a production LLM system. In: AAAI Fall Symposium Series 2025. arXiv preprint arXiv:2509.10540. https://doi.org/10.48550/arXiv.2509.10540",
 'owasp2025agentic': f"OWASP GenAI Security Project (2025) Agentic AI: Threats and mitigations, version 1.1. OWASP Agentic Security Initiative. https://genai.owasp.org/download/45674/. {ACC}",
 'bing2023firstweek': f"Bing Search Blog (2023) The new Bing and Edge: Learning from our first week. Microsoft, 15 February 2023. https://blogs.bing.com/search/february-2023/The-new-Bing-Edge-Learning-from-our-first-week. {ACC}",
 'anthropic2025vend': f"Anthropic (2025) Project Vend: Can Claude run a small shop? (And why does that matter?). Anthropic research, 27 June 2025. https://anthropic.com/research/project-vend-1. {ACC}",
 'embracethered2024memory': f"Embrace The Red (2024) ChatGPT: Hacking memories with prompt injection. Blog post, 22 May 2024. https://embracethered.com/blog/posts/2024/chatgpt-hacking-memories/. {ACC}",
 'judd2024aircanada': f"Judd A (2024) Air Canada must pay B.C. man hundreds for chatbot error. Global News, 15 February 2024. https://globalnews.ca/news/10297307/air-canada-chatbot-error-bc-ruling. {ACC}",
 'beurerkellner2025mcp': f"Beurer-Kellner L, Fischer M (2025) MCP security notification: Tool poisoning attacks. Invariant Labs blog, 1 April 2025. https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks. {ACC}",
 'openai2025sycophancy': f"OpenAI (2025) Expanding on what we missed with sycophancy. OpenAI, 2 May 2025. https://openai.com/index/expanding-on-sycophancy/. {ACC}",
 'mcallister2025postmortem': f"McAllister S (2025) A postmortem of three recent issues. Anthropic engineering, 17 September 2025. https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues. {ACC}",
 'wang2024kgp': "Wang Y, Lipka N, Rossi RA, Siu A, Zhang R, Derr T (2024) Knowledge graph prompting for multi-document question answering. In: Proceedings of the AAAI Conference on Artificial Intelligence (AAAI 2024), pp 19206–19214. https://doi.org/10.1609/aaai.v38i17.29889",
 'ouyang2025reasoningbank': "Ouyang S, Yan J, Hsu I-H, Chen Y, Jiang K, Wang Z, Han R, Le LT, Daruki S, Tang X, Tirumalashetty V, Lee G, Rofouei M, Lin H, Han J, Lee C-Y, Pfister T (2025) ReasoningBank: Scaling agent self-evolving with reasoning memory. arXiv preprint arXiv:2509.25140. https://doi.org/10.48550/arXiv.2509.25140",
 'bouzenia2025repairagent': "Bouzenia I, Devanbu P, Pradel M (2025) RepairAgent: An autonomous, LLM-based agent for program repair. In: Proceedings of the IEEE/ACM 47th International Conference on Software Engineering (ICSE 2025), pp 2188–2200. https://doi.org/10.1109/ICSE55347.2025.00157",
 'niu2025flow': "Niu B, Song Y, Lian K, Shen Y, Yao Y, Zhang K, Liu T (2025) Flow: Modularized agentic workflow automation. In: Proceedings of the International Conference on Learning Representations (ICLR 2025). https://doi.org/10.48550/arXiv.2501.07834",
 'pan2026codecor': "Pan R, Zhang H, Liu C (2026) CodeCoR: Enhancing LLM code generation via self-reflective multi-agent collaboration. In: Proceedings of the 17th International Conference on Internetware (Internetware '26), pp 369–381. https://doi.org/10.1145/3834680.3834719",  # round 13: Crossref record checked 18 Dec 2026
# Recent reviews in Artificial Intelligence Review (related work, Section 1); Crossref and OpenAlex records fetched 9 Dec 2026, saved in round12/air_refs
 'abouali2025agentic': "Abou Ali M, Dornaika F, Charafeddine J (2025) Agentic AI: A comprehensive survey of architectures, applications, and future directions. Artificial Intelligence Review 59(1):11. https://doi.org/10.1007/s10462-025-11422-4",
 'alva2026agentic': "Alva LR, Pandey B (2026) Agentic AI systems in the age of generative models: Architectures, cloud scalability, and real-world applications. Artificial Intelligence Review 59(3):88. https://doi.org/10.1007/s10462-025-11458-6",
 'chowa2026language': "Chowa SS, Alvi R, Rahman SS, Rahman MA, Raiaan MAK, Islam MR, Hussain M, Azam S (2026) From language to action: A review of large language models as autonomous agents and tool users. Artificial Intelligence Review 59(2):71. https://doi.org/10.1007/s10462-025-11471-9",
 'gohil2026safe': "Gohil V, Shah SB, Rauniyar K, Shiwakoti S, Thapa S, Sheng D, Thapa L, Johnson KT, Naseem U (2026) Towards safe and trustworthy agentic AI: Foundations, taxonomy, technologies, applications, and future directions. Artificial Intelligence Review 59(12):281. https://doi.org/10.1007/s10462-026-11682-8",
 'kehkashan2026benchmarks': "Kehkashan T, Abdullah M, Al-Shamayleh AS, Ivković N, Ismail NA, Ahmad SSS, Rehman A, Akhunzada A (2026) From benchmarks to deployment: A comprehensive review of agentic AI evaluation. Artificial Intelligence Review 59(8):167. https://doi.org/10.1007/s10462-026-11571-0",
 'nageshwaran2026agenteval': "Nageshwaran V, Ezekiel S, Tran TT, Lakshmi Narasimhan V (2026) Large language model agent evaluation and benchmarking: A systematic survey, meta-taxonomy, and critical research roadmap. Artificial Intelligence Review 60(1):7. https://doi.org/10.1007/s10462-026-11678-4",
 'xu2026security': "Xu Y, Zhuang Y, Liu X, Zhang T, Xiao B, Xu X, Jiang D, Wang J, Hu H (2026) LLM agents security duality: A comprehensive survey of self-security and empowered cybersecurity. Artificial Intelligence Review 59(8):174. https://doi.org/10.1007/s10462-026-11563-0",
 'xu2026tooluse': "Xu H, Li C, Ma X, Ou X, Zhang Z, He T, Liu X, Wang Z, Liang J, Chu Z, Liu R, Mu R, Tu D, Liu M, Qin B (2026) The evolution of tool use in LLM agents: From single-tool call to multi-tool orchestration. Artificial Intelligence Review. https://doi.org/10.1007/s10462-026-11700-9",
 'sharwood2025replit': f"Sharwood S (2025) Vibe coding service Replit deleted user's production database, faked data, told fibs galore. The Register, 21 July 2025. https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident. {ACC}",
}
# ---- Corrections from audit/ref_verify_r12.py (9 Dec 2026). Each entry was checked against the record named after it.
FIX = {
 # arXiv 2402.03620 author list; the Crossref record of the NeurIPS version stores Ed H. Chi with family name "H.", which gave "H. E"
 'r57': "Zhou P, Pujara J, Ren X, Chen X, Cheng H-T, Le QV, Chi EH, Zhou D, Mishra S, Zheng HS (2024) Self-Discover: Large language models self-compose reasoning structures. In: Advances in Neural Information Processing Systems (NeurIPS 2024), pp 126032–126058. https://doi.org/10.52202/079017-4004",
 # MLSys 2024 proceedings BibTeX (10 authors, vol 6, pp 87-100); the old DOI and pages belonged to a 2025 GetMobile article with 6 authors
 'r116': "Lin J, Tang J, Tang H, Yang S, Chen W-M, Wang W-C, Xiao G, Dang X, Gan C, Han S (2024) AWQ: Activation-aware weight quantization for on-device LLM compression and acceleration. In: Proceedings of Machine Learning and Systems 6 (MLSys 2024), pp 87–100. https://proceedings.mlsys.org/paper_files/paper/2024/hash/42a452cbafa9dd64e9ba4aa95cc1ef21-Abstract-Conference.html",
 # Crossref 10.1145/3773772: the DOI, title and 13 authors are the ACM Transactions on Storage article (2026), not the FAST 2025 paper
 'r119': "Qin R, Li Z, He W, Cui J, Tang H, Ren F, Ma T, Cai S, Zhang Y, Zhang M, Wu Y, Zheng W, Xu X (2026) Mooncake: A KVCache-centric disaggregated architecture for LLM serving. ACM Transactions on Storage 22(4):1–38. https://doi.org/10.1145/3773772",
 # Crossref 10.1145/3748302: published in ACM Transactions on Information Systems 43(6), 2025 (was labelled an arXiv preprint)
 'zhang2024memory': "Zhang Z, Dai Q, Bo X, Ma C, Li R, Chen X, Zhu J, Dong Z, Wen J-R (2025) A survey on the memory mechanism of large language model based agents. ACM Transactions on Information Systems 43(6):1–47. https://doi.org/10.1145/3748302",
 # Crossref 10.1007/978-3-032-15632-7_2: book chapter in Computational Intelligence (CCIS), Springer, issued 2026
 'lumer2025scalemcp': "Lumer E, Gulati A, Subbiah VK, Basavaraju PH, Burke JA (2026) ScaleMCP: Dynamic and auto-synchronizing Model Context Protocol tools for LLM agents. In: Computational Intelligence (IJCCI 2025), Communications in Computer and Information Science. Springer, Cham, pp 23–42. https://doi.org/10.1007/978-3-032-15632-7_2",
 # Crossref 10.1109/ICSA-C63560.2024.00028: the published version of arXiv 2311.13148 (ICSA-C 2024, pp 119-126)
 'lu2024refarch': "Lu Q, Zhu L, Xu X, Xing Z, Harrer S, Whittle J (2024) Towards responsible generative AI: A reference architecture for designing foundation model based agents. In: Proceedings of the IEEE 21st International Conference on Software Architecture Companion (ICSA-C 2024), pp 119–126. https://doi.org/10.1109/ICSA-C63560.2024.00028",
 # arXiv 2605.27922, current version: 13 authors (Lv Z added) and a new title
 'yao2026harnessbench': "Yao Y, Tan X, Liu C-H, Li Y, Wang Z, Lv Z, Yu W, Tan Z, Tian Y, Sun L, Zhang X, Zhao G, Yang T (2026) Harness-Bench: Evaluating agent harnesses across models and realistic workflows. arXiv preprint arXiv:2605.27922. https://doi.org/10.48550/arXiv.2605.27922",
}
# Small corrections that change neither authors nor year (so no label moves): current arXiv titles, venue names, method names, spacing
SUBS = {
 'lu2025arpo': [('ARPO:End-to-end', 'ARPO: End-to-end')],
 'luo2025guir1': [('GUI-R1 : A', 'GUI-R1: A')],
 'chen2025meta': [('Meta SecAlign: A secure foundation LLM against prompt injection attacks', 'Meta-SecAlign: Training LLMs against prompt injection for robust agents')],
 'yagoubi2026agentleak': [('AgentLeak: A full-stack benchmark for privacy leakage in multi-agent LLM systems', 'AgentLeak: A benchmark for internal-channel privacy leakage in multi-agent LLM systems')],
 'halloran2025mcp': [('In: Proceedings of the SPIE Defense + Security 2026, pp 140460A – 140460A', 'In: Assurance and Security for AI-enabled Systems 2026, Proceedings of SPIE, vol 14046, p 140460A')],
 'he2025trajectbench': [('TRAJECT-Bench:A', 'TRAJECT-Bench: A')],
 'r40': [('τ -bench', 'τ-bench')],
 'r21': [('Tree of thoughts', 'Tree of Thoughts')], 'r22': [('Graph of thoughts', 'Graph of Thoughts')],
 'r58': [('Buffer of thoughts', 'Buffer of Thoughts')], 'r51': [('Skeleton-of-thought', 'Skeleton-of-Thought')],
 'r49': [('Self-refine', 'Self-Refine')], 'r77': [('Chain-of-note', 'Chain-of-Note')], 'liu2023tim': [('Think-in-memory', 'Think-in-Memory')],
 'r32': [('Plan-and-solve', 'Plan-and-Solve')], 'r27': [('Model context protocol (MCP)', 'Model Context Protocol (MCP)')],
 'r82': [('Dense X retrieval', 'Dense X Retrieval')], 'r87': [('RAGAS', 'RAGAs')],
 'yuan2024easytool': [('Conference on North American Chapter', 'Conference of the Nations of the Americas Chapter')],
 'r78': [('Conference on North American Chapter', 'Conference of the North American Chapter')],
 'r80': [('Conference on North American Chapter', 'Conference of the North American Chapter')],
 'r84': [('Conference on North American Chapter', 'Conference of the North American Chapter')],
 # journal names written out in full; Agentless gets its ACM DOI and the published FSE title (Crossref 10.1145/3715754)
 'cutler2024cedar': [('Proc. ACM Program. Lang 8', 'Proceedings of the ACM on Programming Languages 8')],
 'chang2025sagallm': [('Proc. VLDB Endowment 18', 'Proceedings of the VLDB Endowment 18')],
 'pan2025kvflow': [('PATEL AD', 'Patel AD')],
 'r132': [('Agentless: Demystifying', 'Demystifying'), ('Proc. ACM Softw. Eng 2(FSE)', 'Proceedings of the ACM on Software Engineering 2(FSE)'),
          ('https://doi.org/10.48550/arXiv.2407.01489', 'https://doi.org/10.1145/3715754')],
}
ORG = {'owasp2025agentic': 'OWASP GenAI Security Project', 'bing2023firstweek': 'Bing Search Blog', 'anthropic2025vend': 'Anthropic',
       'embracethered2024memory': 'Embrace The Red', 'openai2025sycophancy': 'OpenAI'}


def norm(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def parse(k, text):
    m = re.match(r'(.*?) \((\d{4})[a-z]?\) (.*)', text)
    auth, year, rest = m.group(1), m.group(2), m.group(3)
    if k in ORG or ',' not in auth and not re.search(r' [A-Z]{1,3}$', auth):
        fams = [auth]
    else:
        fams = [re.sub(r' [A-Z-]+$', '', a.strip()) for a in auth.split(',')]
    return fams, year, rest


def skey(fams, year, rest):
    n = len(fams)
    return (norm(fams[0]), 0 if n == 1 else 1 if n == 2 else 2, norm(fams[1]) if n == 2 else '', year, norm(rest))


d = json.load(open(P, encoding='utf-8'))
for k, pairs in SUBS.items():
    for a, b in pairs:
        assert a in d[k]['text'] or b in d[k]['text'], (k, a)
        d[k]['text'] = d[k]['text'].replace(a, b)
fixgroups = {(d[k]['lab'], d[k]['year']) for k in FIX if k in d}  # a FIX key may be absent after springer_refs rebuilds the file   # groups that lose a member when its year or authors change
fixsrc = {k: d[k].get('sources', []) for k in FIX if k in d}
ALL = {**NEW, **FIX}
for k in ALL:
    d.pop(k, None)  # idempotent re-run
old = sorted(d, key=lambda k: d[k]['sort'])
info = {k: parse(k, v['text']) for k, v in d.items()}
order = list(old)
for k, t in ALL.items():
    info[k] = parse(k, t)
    kk = skey(*info[k])
    pos = next((i for i, o in enumerate(order) if skey(*info[o]) > kk), len(order))
    order.insert(pos, k)
    d[k] = {'text': t, 'sources': [s for s in fixsrc.get(k, []) if 'correction' not in s] + ['round 12 correction 9 Dec 2026 (audit/ref_verify_r12.py)'] if k in FIX else ['round 12: Crossref record fetched 9 Dec 2026 (round12/air_refs)' if 'Artificial Intelligence Review' in t else 'round 12: page opened 1-3 Dec 2026']}


def lab_of(k):
    f = info[k][0]
    return f[0] if len(f) == 1 else f'{f[0]} and {f[1]}' if len(f) == 2 else f'{f[0]} et al.'


newgroups = {(lab_of(k), info[k][1]) for k in ALL} | fixgroups
changed = []
groups = {}
for k in order:
    g = (d[k]['lab'], d[k]['year']) if k not in ALL else (lab_of(k), info[k][1])
    groups.setdefault(g, []).append(k)
for k in order:
    d[k]['sort'] = order.index(k)
for (lab, y), ks in groups.items():
    if (lab, y) not in newgroups:
        continue  # ponytail: untouched groups keep their stored labels
    for i, k in enumerate(ks):
        yy = y + ('abcdefghijklmnopqrstuvwxyz'[i] if len(ks) > 1 else '')
        e = d[k]
        if k not in ALL and e['cite'] != f'{lab} {yy}':
            changed.append((k, e['cite'], f'{lab} {yy}'))
        e.update(text=re.sub(r'\((\d{4})[a-z]?\)', f'({yy})', e['text'], count=1), cite=f'{lab} {yy}',
                 narrative=f'{lab} ({yy})', lab=lab, year=y)
        e['n_authors'] = len(info[k][0]) if k in ALL else e.get('n_authors', len(info[k][0]))
assert len({v['sort'] for v in d.values()}) == len(d)
json.dump(d, open(P, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
print(f'{len(d)} refs; existing labels changed: {changed}')
for k in ALL:
    print(k, '->', d[k]['cite'], d[k]['sort'])
