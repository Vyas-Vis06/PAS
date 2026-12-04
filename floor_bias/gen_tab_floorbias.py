"""tab:floorbias from floor_bias.json -> content/gen_tab_floorbias.md. Shares side by side; arms are not summed (different assessment depth)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, 'floor_bias.json'), encoding='utf-8'))
rows = ['Category | Core: n (share) | Below the floor: n (share)']
for block, title in (('layer', 'Primary layer'), ('prop', 'Production property')):
    rows.append(f'*{title}* | |')
    c, b = d[block]['core'], d[block]['below']
    for k in sorted(c, key=lambda k: -c[k] / sum(c.values())):
        rows.append(f"{k} | {c[k]} ({c[k] / sum(c.values()):.1%}) | {b[k]} ({b[k] / sum(b.values()):.1%})")
cap = (f"::table tab:floorbias | The most-cited core beside the {d['eligible']:,} records below the citation floor that met the criteria on title and abstract "
       f"(of {d['screened']:,} screened). Core counts come from full-text coding, below-floor counts from one automated title-and-abstract pass, "
       "so the two columns are compared as shares and not added. Sorted by share in the core")
open(os.path.join(H, '..', '..', 'content', 'gen_tab_floorbias.md'), 'w', encoding='utf-8', newline='\n').write(cap + '\n' + '\n'.join(rows) + '\n::end\n')
print('\n'.join(rows))
