"""Состояние Белла: деполяризация, ошибка измерения и два базиса."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt

H=np.array([[1,1],[1,-1]])/np.sqrt(2)


def probabilities(p, readout=0., phase=1, basis='Z'):
    if not 0<=p<=1 or not 0<=readout<=1 or phase not in (-1,1) or basis not in ('X','Z'):
        raise ValueError('Некорректные параметры')
    # rho = (1-p)|Phi><Phi| + p I/4: глобальная модель двух кубитов.
    psi=np.array([1,0,0,phase],dtype=float)/np.sqrt(2)
    rho=(1-p)*np.outer(psi,psi)+p*np.eye(4)/4
    if basis=='X':
        u=np.kron(H,H);rho=u@rho@u.T
    # Независимое инвертирование каждого зарегистрированного бита.
    confusion=np.array([[1-readout,readout],[readout,1-readout]])
    probs=np.maximum(np.kron(confusion,confusion)@np.diag(rho),0)
    return probs/probs.sum()


def correlation(probs):
    return float(probs @ np.array([1,-1,-1,1]))


if __name__=='__main__':
    out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
    rows=[]
    rng=np.random.default_rng(42)
    for e in (0.,.05,.15):
        for p in np.linspace(0,1,21):
            for basis in ('Z','X'):
                for phase in (1,-1):
                    probs=probabilities(p,e,phase,basis)
                    counts=rng.multinomial(1000,probs/probs.sum())
                    rows.append((p,e,basis,phase,*probs,correlation(probs),correlation(counts/1000),*counts))
        group=[r for r in rows if r[1]==e and r[2]=='X' and r[3]==1]
        plt.plot([r[0] for r in group],[r[8] for r in group],label=f'Ошибка регистрации {e:.0%}')
    with (out/'bell_noise.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['p','readout','basis','phase','p00','p01','p10','p11','correlation_exact','correlation_sample','count00','count01','count10','count11']);w.writerows(rows)
    print('Phi+ в X:',probabilities(0,basis='X'),'Phi- в X:',probabilities(0,phase=-1,basis='X'))
    plt.xlabel('Параметр деполяризации');plt.ylabel('Корреляция в X');plt.legend();plt.grid();plt.tight_layout();plt.savefig(out/'bell_noise.png',dpi=150);plt.close()
