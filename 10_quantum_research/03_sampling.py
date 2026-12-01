"""Конечное число измерений: распределение ошибки оценки вероятности."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt


def experiment(shots, repeats=200, p=.5, seed=42):
    if shots<1 or repeats<1 or not 0<=p<=1:
        raise ValueError('Некорректные параметры')
    frequencies=np.random.default_rng(seed).binomial(shots,p,size=repeats)/shots
    rmse=float(np.sqrt(np.mean((frequencies-p)**2)))
    return frequencies,rmse,float(np.sqrt(p*(1-p)/shots))


if __name__=='__main__':
    out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
    rows=[];summary=[]
    for shots in (10,30,100,300,1000,3000,10000):
        freqs,rmse,theory=experiment(shots,seed=42+shots)
        rows.extend((shots,i,p) for i,p in enumerate(freqs));summary.append((shots,rmse,theory))
        print(shots,rmse,theory)
    with (out/'sampling.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['shots','trial','frequency']);w.writerows(rows)
    with (out/'sampling_summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['shots','rmse','theory']);w.writerows(summary)
    n,r,t=zip(*summary);plt.loglog(n,r,'o-',label='Эксперимент');plt.loglog(n,t,'--',label='Теория');plt.xlabel('Число измерений');plt.ylabel('RMSE');plt.legend();plt.grid();plt.tight_layout();plt.savefig(out/'sampling.png',dpi=150);plt.close()
