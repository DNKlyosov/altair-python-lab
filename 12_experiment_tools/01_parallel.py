"""Независимые эксперименты: последовательный запуск и ProcessPoolExecutor."""
from concurrent.futures import ProcessPoolExecutor
from random import Random
from time import perf_counter
from pathlib import Path
import csv
import statistics


def trial(args):
    seed,n=args
    rng=Random(seed)
    inside=sum(rng.random()**2+rng.random()**2<=1 for _ in range(n))
    return seed,inside,4*inside/n


def compare(n=100000,repeats=8,workers=2):
    jobs=[(42+i,n) for i in range(repeats)]
    t=perf_counter();serial=list(map(trial,jobs));serial_time=perf_counter()-t
    t=perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parallel=list(pool.map(trial,jobs))
    parallel_time=perf_counter()-t
    assert serial==parallel  # независимый seed на задачу, не на процесс
    return serial,serial_time,parallel_time


if __name__=='__main__':  # обязательно в Windows: защищаем запуск процессов
    rows,s,p=compare()
    out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
    with (out/'monte_carlo.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['seed','inside','pi_estimate']);w.writerows(rows)
    print('Оценка pi:',statistics.mean(r[2] for r in rows))
    print(f'Последовательно: {s:.4f} с; параллельно (включая запуск процессов): {p:.4f} с; отношение: {s/p:.2f}')
