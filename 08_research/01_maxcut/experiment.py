"""Запуск воспроизводимого эксперимента и экспорт результатов."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from maxcut import N, EDGES, exact, local, landscape, qaoa_p1, sweep


def run(steps=61, shots=1024, seed=42, out=Path('results')):
    if steps < 2 or shots < 1 or seed < 0:
        raise ValueError('steps >= 2, shots >= 1, seed >= 0')
    out.mkdir(parents=True, exist_ok=True)
    states,costs=landscape()
    optimum,bits=exact()
    loc,loc_bits,history=local((0,)*N)
    gammas,betas,grid,gamma,beta=sweep(costs,steps=steps)
    probs=qaoa_p1(gamma,beta,costs)
    counts=np.random.default_rng(seed).multinomial(shots,probs/probs.sum())
    best_sample=int(costs[counts>0].max())
    p_opt=float(probs[costs==optimum].sum())
    summary={'n':N,'edges':EDGES,'steps_per_axis':steps,'parameter_evaluations':steps**2,
             'seed':seed,'shots':shots,'exact_optimum':optimum,'exact_bits':bits,
             'local_value':loc,'local_bits':loc_bits,'local_history':history,
             'local_gap_percent':100*(optimum-loc)/optimum,
             'qaoa_gamma':gamma,'qaoa_beta':beta,
             'qaoa_expected_cut':float(probs@costs),'qaoa_optimal_probability':p_opt,
             'sample_mean_cut':float(counts@costs/shots),'sample_best_cut':best_sample,
             'sample_optimal_frequency':float(counts[costs==optimum].sum()/shots),
             'uniform_expected_cut':float(costs.mean()),'uniform_optimal_probability':float((costs==optimum).mean())}
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    with (out/'distribution.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['bits','cut','probability','count'])
        w.writerows((''.join(map(str,b)),int(c),float(p),int(k)) for b,c,p,k in zip(states,costs,probs,counts))
    with (out/'parameter_sweep.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['gamma','beta','expected_cut'])
        w.writerows((float(g),float(b),float(grid[i,j])) for i,b in enumerate(betas) for j,g in enumerate(gammas))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,5),layout='constrained')
    mesh=ax.pcolormesh(gammas,betas,grid,shading='nearest')
    ax.scatter(gamma,beta,marker='x',label='Лучшее значение на сетке')
    ax.set(xlabel='γ, рад',ylabel='β, рад',title='QAOA p=1: математическое ожидание веса разреза')
    ax.legend(); fig.colorbar(mesh,ax=ax,label='E[C]'); fig.savefig(out/'parameter_sweep.png',dpi=150); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4),layout='constrained')
    levels=np.unique(costs)
    ax.bar(levels-.18,[probs[costs==v].sum() for v in levels],width=.36,label='QAOA')
    ax.bar(levels+.18,[(costs==v).mean() for v in levels],width=.36,label='Равномерное распределение')
    ax.set(xlabel='Вес разреза',ylabel='Вероятность',title='Распределение качества решений');ax.legend()
    fig.savefig(out/'cut_distribution.png',dpi=150);plt.close(fig)
    # Один и тот же граф: сравнение найденных разбиений, а не только чисел.
    angles = np.linspace(np.pi/2, np.pi/2-2*np.pi, N, endpoint=False)
    coords = np.column_stack((np.cos(angles), np.sin(angles)))
    fig,axes = plt.subplots(1,2,figsize=(10,5),layout='constrained')
    for ax,partition,title in zip(axes,(bits,loc_bits),(f'Полный перебор: {optimum}',f'Локальный поиск: {loc}')):
        for i,j,w in EDGES:
            x,y = coords[[i,j]].T
            crossed = partition[i] != partition[j]
            ax.plot(x,y,linewidth=1+w*.3,linestyle='-' if crossed else ':',alpha=.8 if crossed else .25)
            pos=coords[i]*.67+coords[j]*.33
            ax.text(*pos,str(w),fontsize=8,bbox=dict(facecolor='white',edgecolor='none',alpha=.8,pad=1))
        for i,(x,y) in enumerate(coords):
            ax.scatter(x,y,s=650,marker='o' if partition[i]==0 else 's',color=f'C{partition[i]}',zorder=3)
            ax.text(x,y,str(i),ha='center',va='center',color='white',fontweight='bold',zorder=4)
        ax.set(title=title,aspect='equal',xlim=(-1.25,1.25),ylim=(-1.25,1.25));ax.axis('off')
    fig.suptitle('MaxCut: круг — группа 0, квадрат — группа 1; пунктир — ребро вне разреза')
    fig.savefig(out/'partitions.png',dpi=150);plt.close(fig)
    return summary


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--steps',type=int,default=61);p.add_argument('--shots',type=int,default=1024)
    p.add_argument('--seed',type=int,default=42);p.add_argument('--out',type=Path,default=Path(__file__).parent/'results')
    a=p.parse_args(); print(json.dumps(run(a.steps,a.shots,a.seed,a.out),ensure_ascii=False,indent=2))
