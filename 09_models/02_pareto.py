"""Два конфликтующих критерия: стоимость минимизируем, полезность максимизируем."""
from itertools import product
from pathlib import Path
import csv
import matplotlib.pyplot as plt

# Стоимость, полезность. Синтетические данные, не рыночные показатели.
ITEMS = [(3, 5), (4, 8), (6, 10), (7, 13), (9, 14), (2, 2)]
BUDGET = 18


def candidates(budget=BUDGET):
    rows = []
    for bits in product((0, 1), repeat=len(ITEMS)):
        cost = sum(x*c for x, (c, v) in zip(bits, ITEMS))
        value = sum(x*v for x, (c, v) in zip(bits, ITEMS))
        if cost <= budget:
            rows.append((bits, cost, value))
    return rows


def dominates(a, b):
    return a[1] <= b[1] and a[2] >= b[2] and (a[1] < b[1] or a[2] > b[2])


def frontier(rows):
    return [r for r in rows if not any(dominates(s, r) for s in rows)]


if __name__ == '__main__':
    rows = candidates(); best = frontier(rows)
    out = Path(__file__).parent/'results'; out.mkdir(exist_ok=True)
    with (out/'pareto.csv').open('w', newline='', encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['bits','cost','value','pareto']); w.writerows((''.join(map(str,b)),c,v,(b,c,v) in best) for b,c,v in rows)
    print('Допустимых решений:', len(rows), 'Парето-решений:', len(best))
    for bits,c,v in sorted(best,key=lambda r:r[1]): print(bits,c,v)
    plt.scatter([r[1] for r in rows],[r[2] for r in rows],label='Допустимые решения')
    pairs=sorted(set((r[1],r[2]) for r in best))
    plt.plot(*zip(*pairs),'o-',label='Фронт Парето')
    plt.xlabel('Стоимость'); plt.ylabel('Полезность'); plt.legend(); plt.grid(); plt.tight_layout()
    plt.savefig(out/'pareto.png',dpi=150); plt.close()
