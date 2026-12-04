"""Cohen's kappa between the first-pass screening decisions and the second author's sample sheet.
Usage: fill the 'decision (include/exclude)' column of kappa_sample.csv, then run this script."""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    labels = set(a) | set(b)
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


if __name__ == '__main__':
    assert abs(kappa(['i', 'e', 'i', 'e'], ['i', 'e', 'e', 'e']) - 0.5) < 1e-9
    key = {r['record']: r['first_pass'] for r in csv.DictReader(open(os.path.join(HERE, 'kappa_key.csv'), encoding='utf-8'))}
    xl = os.path.join(HERE, 'kappa_sample.xlsx')
    if os.path.exists(xl):  # the Excel sheet with drop-downs takes precedence over the CSV
        from openpyxl import load_workbook
        it = load_workbook(xl, read_only=True)['screening'].iter_rows(values_only=True)
        head = next(it)
        allrows = [dict(zip(head, ['' if v is None else str(v) for v in r])) for r in it]
    else:
        allrows = list(csv.DictReader(open(os.path.join(HERE, 'kappa_sample.csv'), encoding='utf-8')))
    rows = [r for r in allrows if r['decision (include/exclude)'].strip()]
    if not rows:
        raise SystemExit('kappa_sample.csv has no decisions yet')
    a = [key[r['record']] for r in rows]
    b = [r['decision (include/exclude)'].strip().lower() for r in rows]
    print(f'n = {len(rows)}, agreement = {sum(x == y for x, y in zip(a, b)) / len(rows):.3f}, kappa = {kappa(a, b):.3f}')
    import json
    json.dump(dict(n=len(rows), agreement=sum(x == y for x, y in zip(a, b)) / len(rows), kappa=kappa(a, b),
                   n_disagree=sum(x != y for x, y in zip(a, b))), open(os.path.join(HERE, 'kappa_result.json'), 'w'))
    print('disagreements:', [r['record'] for r, x, y in zip(rows, a, b) if x != y])
