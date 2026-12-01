"""Метод Монте-Карло: вероятность найти частоту при разных уровнях шума."""
import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

FS=128
F0=13


def peak(signal, fs=FS):
    spectrum=np.abs(np.fft.rfft(signal))
    return float(np.fft.rfftfreq(len(signal),1/fs)[1+np.argmax(spectrum[1:])])


def trials(sigma,repeats=100,seed=42):
    rng=np.random.default_rng(seed)
    clean=np.sin(2*np.pi*F0*np.arange(FS)/FS)
    return [peak(clean+sigma*rng.normal(size=FS)) for _ in range(repeats)]


if __name__=='__main__':
    out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
    rows=[];summary=[]
    for sigma in (0,.25,.5,1,2,3,4,6,8):
        found=trials(sigma)
        success=float(np.mean(np.array(found)==F0))
        rows.extend((sigma,i,f,f==F0) for i,f in enumerate(found));summary.append((sigma,success))
        print(sigma,success)
    with (out/'fft_trials.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['sigma','trial','peak_hz','correct']);w.writerows(rows)
    plt.plot(*zip(*summary),'o-');plt.xlabel('Стандартное отклонение шума');plt.ylabel('Доля правильных оценок');plt.ylim(-.02,1.02);plt.grid();plt.tight_layout();plt.savefig(out/'fft_accuracy.png',dpi=150);plt.close()
