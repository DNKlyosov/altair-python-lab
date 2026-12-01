"""Сравнение маршрутов на одинаковых случайных задачах и экспорт сырых данных."""
import argparse
import csv
import statistics
from pathlib import Path
from time import perf_counter
from routes import points, distances, length, exact, nearest, two_opt, anneal


def run(sizes, repeats, seed, steps, out):
    if repeats < 1 or steps < 1 or any(n < 3 or n > 100 for n in sizes):
        raise ValueError('Размер 3–100, положительные repeats и steps')
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    example = None
    for n in sizes:
        for trial in range(repeats):
            instance_seed = seed + n*100000 + trial
            coords = points(n, instance_seed)
            d = distances(coords)
            algorithms = [('nearest', lambda: nearest(d)), ('2-opt', lambda: two_opt(d)),
                          ('anneal', lambda: anneal(d, instance_seed+1, steps))]
            if n <= 9:
                algorithms.insert(0, ('exact', lambda: exact(d)))
            results = {}
            for name, solve in algorithms:
                t = perf_counter(); route = solve(); elapsed = perf_counter()-t
                assert sorted(route) == list(range(n)) and route[0] == 0
                results[name] = (route, length(route,d), elapsed)
            optimum = results['exact'][1] if 'exact' in results else None
            for name, (route, val, elapsed) in results.items():
                gap = 100*(val-optimum)/optimum if optimum else None
                rows.append(dict(n=n, trial=trial, seed=instance_seed, anneal_seed=instance_seed+1,
                                 anneal_steps=steps, method=name, length=val, seconds=elapsed,
                                 exact_optimum=optimum, gap_percent=gap))
            if example is None:
                example = coords, results
    with (out/'trials.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    summary=[]
    for n in sizes:
        for method in dict.fromkeys(r['method'] for r in rows if r['n']==n):
            group=[r for r in rows if r['n']==n and r['method']==method]
            gaps=[r['gap_percent'] for r in group if r['gap_percent'] is not None]
            summary.append(dict(n=n,method=method,repeats=len(group),
              median_seconds=statistics.median(r['seconds'] for r in group),
              mean_length=statistics.mean(r['length'] for r in group),
              mean_gap_percent=statistics.mean(gaps) if gaps else None))
    with (out/'summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=summary[0].keys());w.writeheader();w.writerows(summary)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,5),layout='constrained')
    for method in dict.fromkeys(r['method'] for r in summary):
        group=sorted((r for r in summary if r['method']==method),key=lambda r:r['n'])
        ax.plot([r['n'] for r in group],[r['median_seconds'] for r in group],marker='o',label=method)
    ax.set(xlabel='Количество точек',ylabel='Медианное время, с',yscale='log',title='Время поиска маршрута');ax.legend();ax.grid(alpha=.25)
    fig.savefig(out/'runtime.png',dpi=150);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5),layout='constrained')
    for method in dict.fromkeys(r['method'] for r in summary):
        group=sorted((r for r in summary if r['method']==method and r['mean_gap_percent'] is not None),key=lambda r:r['n'])
        if group: ax.plot([r['n'] for r in group],[r['mean_gap_percent'] for r in group],marker='o',label=method)
    ax.set(xlabel='Количество точек',ylabel='Среднее отклонение от оптимума, %',title='Качество решений на малых задачах');ax.legend();ax.grid(alpha=.25)
    fig.savefig(out/'quality.png',dpi=150);plt.close(fig)
    coords, results = example
    fig,axes=plt.subplots(1,len(results),figsize=(3.5*len(results),4),layout='constrained',squeeze=False)
    for ax,(method,(route,val,_)) in zip(axes[0],results.items()):
        path=route+route[:1];ax.plot([coords[i][0] for i in path],[coords[i][1] for i in path],'-o')
        for i,(x,y) in enumerate(coords):ax.annotate(str(i),(x,y),xytext=(4,4),textcoords='offset points')
        ax.set(title=f'{method}: {val:.3f}',aspect='equal',xlim=(-.05,1.05),ylim=(-.05,1.05))
    fig.savefig(out/'routes.png',dpi=150);plt.close(fig)
    for r in summary: print(r)
    return rows, summary


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sizes',nargs='+',type=int,default=[5,7,9,15,30])
    p.add_argument('--repeats',type=int,default=5)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--steps',type=int,default=2000)
    p.add_argument('--out',type=Path,default=Path(__file__).parent/'results')
    a=p.parse_args();run(a.sizes,a.repeats,a.seed,a.steps,a.out)
