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
 'sharwood2025replit': f"Sharwood S (2025) Vibe coding service Replit deleted user's production database, faked data, told fibs galore. The Register, 21 July 2025. https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident. {ACC}",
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
for k in NEW:
    d.pop(k, None)  # idempotent re-run
old = sorted(d, key=lambda k: d[k]['sort'])
info = {k: parse(k, v['text']) for k, v in d.items()}
order = list(old)
for k, t in NEW.items():
    info[k] = parse(k, t)
    kk = skey(*info[k])
    pos = next((i for i, o in enumerate(order) if o not in NEW and skey(*info[o]) > kk), len(order))
    order.insert(pos, k)
    d[k] = {'text': t, 'sources': ['round 12: page opened 1-3 Dec 2026']}


def lab_of(k):
    f = info[k][0]
    return f[0] if len(f) == 1 else f'{f[0]} and {f[1]}' if len(f) == 2 else f'{f[0]} et al.'


newgroups = {(lab_of(k), info[k][1]) for k in NEW}
changed = []
groups = {}
for k in order:
    g = (d[k]['lab'], d[k]['year']) if k not in NEW else (lab_of(k), info[k][1])
    groups.setdefault(g, []).append(k)
for k in order:
    d[k]['sort'] = order.index(k)
for (lab, y), ks in groups.items():
    if (lab, y) not in newgroups:
        continue  # ponytail: untouched groups keep their stored labels
    for i, k in enumerate(ks):
        yy = y + ('abcdefghijklmnopqrstuvwxyz'[i] if len(ks) > 1 else '')
        e = d[k]
        if k not in NEW and e['cite'] != f'{lab} {yy}':
            changed.append((k, e['cite'], f'{lab} {yy}'))
        e.update(text=re.sub(r'\((\d{4})[a-z]?\)', f'({yy})', e['text'], count=1), cite=f'{lab} {yy}',
                 narrative=f'{lab} ({yy})', lab=lab, year=y)
        e.setdefault('n_authors', len(info[k][0]))
assert len({v['sort'] for v in d.values()}) == len(d)
json.dump(d, open(P, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
print(f'{len(d)} refs; existing labels changed: {changed}')
for k in NEW:
    print(k, '->', d[k]['cite'], d[k]['sort'])
