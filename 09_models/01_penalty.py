"""Как ограничение превращается в штраф. Перебор всех 16 решений."""
from itertools import product
import csv
from pathlib import Path
import matplotlib.pyplot as plt

VALUES = (9, 7, 5, 3)
K = 2  # требуется выбрать ровно два объекта


def energy(bits, penalty):
    # Минимизация: отрицательная полезность + штраф за отклонение от K.
    return -sum(v*x for v, x in zip(VALUES, bits)) + penalty*(sum(bits)-K)**2


def solve(penalty):
    states = list(product((0, 1), repeat=len(VALUES)))
    minimum = min(energy(x, penalty) for x in states)
    # При равенстве проверяем ВСЕ минимизаторы, а не случайный первый.
    return [x for x in states if abs(energy(x, penalty)-minimum) < 1e-10]


def experiment():
    rows = []
    for penalty in range(13):
        solutions = solve(penalty)
        rows.append((penalty, min(map(sum, solutions)), max(map(sum, solutions)),
                     all(sum(x)==K for x in solutions)))
    return rows


if __name__ == '__main__':
    rows = experiment()
    out = Path(__file__).parent/'results'; out.mkdir(exist_ok=True)
    with (out/'penalty.csv').open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['penalty','min_selected','max_selected','all_feasible']); w.writerows(rows)
    for row in rows: print(*row)
    p, lo, hi, _ = zip(*rows)
    plt.plot(p, lo, 'o-', label='Минимум числа объектов среди оптимумов')
    plt.plot(p, hi, 's--', label='Максимум числа объектов среди оптимумов')
    plt.axhline(K, linestyle=':', label='Ограничение')
    plt.xlabel('Коэффициент штрафа'); plt.ylabel('Количество объектов'); plt.legend(fontsize=8); plt.grid(); plt.tight_layout()
    plt.savefig(out/'penalty.png', dpi=150); plt.close()
