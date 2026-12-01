"""Чувствительность оптимального набора к изменению одного параметра."""
from itertools import product
from pathlib import Path
import csv
import matplotlib.pyplot as plt

WEIGHTS=(3,2,4,2,1)
VALUES=(9,6,10,4,3)


def solve(capacity, values=VALUES):
    valid = [bits for bits in product((0,1), repeat=len(WEIGHTS))
             if sum(w*x for w,x in zip(WEIGHTS,bits)) <= capacity]
    score = lambda bits: sum(v*x for v,x in zip(values,bits))
    # Сохраняем все равноценные оптимумы.
    best=max(map(score,valid))
    return best,[bits for bits in valid if score(bits)==best]


if __name__=='__main__':
    out=Path(__file__).parent/'results'; out.mkdir(exist_ok=True)
    rows=[]
    for cap in range(13):
        value,bits=solve(cap)
        rows.append((cap,value,len(bits),'|'.join(''.join(map(str,b)) for b in bits)))
    with (out/'capacity.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['capacity','value','optima_count','optimal_bits']);w.writerows(rows)
    for row in rows: print(*row)
    plt.step([r[0] for r in rows],[r[1] for r in rows],where='post');plt.scatter([r[0] for r in rows],[r[1] for r in rows])
    plt.xlabel('Вместимость');plt.ylabel('Максимальная полезность');plt.grid();plt.tight_layout();plt.savefig(out/'capacity.png',dpi=150);plt.close()
