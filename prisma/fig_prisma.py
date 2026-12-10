"""PRISMA 2020 flow diagram (two arms, three screening stages) drawn from counts.json; no number is typed by hand.
Springer artwork rules: Arial, no title inside the figure, 600 dpi."""
import json, os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'figs', 'fig19_prisma.png')
plt.rcParams.update({'font.family': 'Arial', 'font.size': 7.5})


def box(ax, x, y, w, h, text, fc='white', bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.04', fc=fc, ec='#333333', lw=0.7))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=7.1, fontweight='bold' if bold else 'normal', linespacing=1.25)


def arrow(ax, p, q):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', color='#333333', lw=0.7, mutation_scale=8, shrinkA=0, shrinkB=0))


def ex(c):
    return ', '.join(f'{k} {v}' for k, v in sorted(c.items())) or 'none'


def main():
    c = json.load(open(os.path.join(HERE, 'counts.json'), encoding='utf-8'))
    i, t, a = c['ident'], c['title'], c['abstract']
    fdb, fom = c['fulltext']['DB'], c['fulltext']['OM']
    title_ex = sum(v for k, v in t.items() if k != 'I')
    abs_ex = sum(v for k, v in a.items() if k != 'INC')
    om_ex = sum(c['om_excluded'].values())
    W, Hh = 6.3, 7.6
    fig = plt.figure(figsize=(W, Hh))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, Hh); ax.axis('off')
    L, LW, R, RW = 0.32, 1.45, 1.9, 1.45   # database arm
    O, OW, X, XW = 3.5, 1.35, 4.95, 1.33   # other-methods arm
    h = 0.62
    ys = dict(id=6.45, t=5.45, a=4.5, s=3.55, e=2.6, inc=1.65)
    for lab, y0, y1 in (('Identification', ys['id'], ys['id'] + 0.82), ('Screening', ys['e'], ys['t'] + h), ('Included', 0.05, ys['inc'] + h)):
        ax.add_patch(FancyBboxPatch((0.02, y0), 0.2, y1 - y0, boxstyle='round,pad=0,rounding_size=0.04', fc='#d9e1ec', ec='none'))
        ax.text(0.12, (y0 + y1) / 2, lab, rotation=90, ha='center', va='center', fontsize=7.5, fontweight='bold')
    box(ax, L, 7.35, R + RW - L, 0.24, 'Identification of studies via databases', fc='#e3eaf4', bold=True)
    box(ax, O, 7.35, X + XW - O, 0.24, 'Identification of studies via other methods', fc='#e7efe2', bold=True)
    box(ax, L, ys['id'], LW, 0.82, f'Records identified\n(6 Oct 2026):\nSemantic Scholar n = {i["records_s2"]:,}\narXiv n = {i["records_arxiv"]:,}')
    box(ax, R, ys['id'], RW, 0.82, f'Removed before screening:\nduplicates n = {i["duplicates_removed"]:,}\nbelow citation floor\n'
                                   f'(automation) n = {i["auto_below_floor"]:,}\nno citation count n = {i["auto_no_metadata"]}')
    box(ax, L, ys['t'], LW, h, f'Records screened\non title\nn = {i["to_screening"]}')
    box(ax, R, ys['t'], RW, h, f'Records excluded\nn = {title_ex}\nEC1 {t.get("E1", 0)}, EC2 {t.get("E2", 0)}, EC3 {t.get("E3", 0)},\n'
                               f'EC4 {t.get("E4", 0)}, EC6 {t.get("E7", 0)}')
    box(ax, L, ys['a'], LW, h, f'Records screened on\ntitle and abstract\nn = {t["I"]}')
    box(ax, R, ys['a'], RW, h, f'Records excluded\nn = {abs_ex}\nEC5 {a.get("E5", 0)}, EC3 {a.get("E3", 0)}, EC1 {a.get("E1", 0)}')
    box(ax, L, ys['s'], LW, h, f'Reports sought\nfor retrieval\nn = {fdb["sought"]}')
    box(ax, R, ys['s'], RW, h, f'Reports not retrieved\nn = {fdb["not_retrieved"]}')
    box(ax, L, ys['e'], LW, h, f'Reports assessed\nfor eligibility\nn = {fdb["assessed"]}')
    box(ax, R, ys['e'], RW, h, f'Reports excluded\nn = {sum(fdb["excluded"].values())}\n{ex(fdb["excluded"])}')
    box(ax, L, ys['inc'], LW, h, f'Studies included\nfrom databases\nn = {fdb["included"]}')
    box(ax, O, ys['id'], OW, 0.82, f'Records identified\nn = {c["om_assessed"]}\ncitation chasing,\ntargeted searches,\nspecifications')
    box(ax, O, ys['a'], OW, h, f'Records assessed\n(title and abstract)\nn = {c["om_assessed"]}')
    box(ax, X, ys['a'], XW, h, f'Excluded, cited as\nbackground n = {om_ex}\n{ex(c["om_excluded"])}')
    box(ax, O, ys['s'], OW, h, f'Reports sought\nfor retrieval\nn = {fom["sought"]}')
    box(ax, X, ys['s'], XW, h, f'Reports not retrieved\nn = {fom["not_retrieved"]}')
    box(ax, O, ys['e'], OW, h, f'Reports assessed\nfor eligibility\nn = {fom["assessed"]}')
    box(ax, X, ys['e'], XW, h, f'Reports excluded\nn = {sum(fom["excluded"].values())}\n{ex(fom["excluded"])}')
    box(ax, O, ys['inc'], OW, h, f'Studies included from\nother methods\nn = {fom["included"]}')
    box(ax, 1.4, 0.15, 3.6, 0.55, f'Studies included in the review: n = {c["total"]}\n'
                                 f'({c["total"] - c["specs"]} primary studies, {c["specs"]} specifications)', fc='#f1efe8', bold=True)
    lc, oc = L + LW / 2, O + OW / 2
    seq = ['id', 't', 'a', 's', 'e', 'inc']
    for a_, b_ in zip(seq, seq[1:]):
        arrow(ax, (lc, ys[a_]), (lc, ys[b_] + h))
    for k in ('t', 'a', 's', 'e'):
        arrow(ax, (L + LW, ys[k] + h / 2), (R, ys[k] + h / 2))
    arrow(ax, (L + LW, ys['id'] + 0.41), (R, ys['id'] + 0.41))
    for a_, b_ in (('id', 'a'), ('a', 's'), ('s', 'e'), ('e', 'inc')):
        arrow(ax, (oc, ys[a_]), (oc, ys[b_] + h))
    for k in ('a', 's', 'e'):
        arrow(ax, (O + OW, ys[k] + h / 2), (X, ys[k] + h / 2))
    arrow(ax, (lc, ys['inc']), (2.4, 0.7)); arrow(ax, (oc, ys['inc']), (4.0, 0.7))
    assert i['to_screening'] - title_ex == t['I'] and t['I'] - abs_ex == fdb['sought']
    for f in (fdb, fom):
        assert f['sought'] - f['not_retrieved'] == f['assessed'] and f['assessed'] - sum(f['excluded'].values()) == f['included']
    assert c['om_assessed'] - om_ex == fom['sought'] and fdb['included'] + fom['included'] == c['total']
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=600, bbox_inches='tight', pad_inches=0.03, facecolor='white')
    print('wrote', OUT)


if __name__ == '__main__':
    main()
