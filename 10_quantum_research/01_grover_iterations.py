"""Гровер: численная эволюция амплитуд и аналитический эталон."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt


def probability(n, marked, iterations):
    # n кубитов -> 2**n амплитуд. Один помеченный индекс.
    if not 1<=n<=16 or not 0<=marked<2**n or iterations<0:
        raise ValueError('Некорректные параметры')
    state=np.full(2**n,1/np.sqrt(2**n))
    for _ in range(iterations):
        state[marked]*=-1                  # фазовый оракул
        state=2*state.mean()-state         # инверсия относительно среднего
    return float(abs(state[marked])**2)


def theoretical(n,k):
    theta=np.arcsin(1/np.sqrt(2**n))
    return float(np.sin((2*k+1)*theta)**2)


if __name__=='__main__':
    out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
    rows=[]
    for n in (2,4,6,8):
        ks=range(int(np.pi*np.sqrt(2**n)/2)+2)
        ps=[probability(n,2**n-1,k) for k in ks]
        theory=[theoretical(n,k) for k in ks]
        assert np.allclose(ps,theory)
        k_opt=int(np.floor(np.pi/(4*np.arcsin(1/np.sqrt(2**n)))))
        print(n,'кубитов; первая область максимума: k =',k_opt,'P =',probability(n,0,k_opt))
        rows.extend((n,k,p,t) for k,p,t in zip(ks,ps,theory))
        plt.plot(list(ks),ps,'o-',markersize=3,label=f'{n} кубитов')
    with (out/'grover.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['qubits','iterations','probability','theory']);w.writerows(rows)
    plt.xlabel('Итерации');plt.ylabel('Вероятность успеха');plt.legend();plt.grid();plt.tight_layout();plt.savefig(out/'grover.png',dpi=150);plt.close()
