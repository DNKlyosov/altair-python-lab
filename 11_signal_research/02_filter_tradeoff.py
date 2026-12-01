"""Фильтрация: подавление шума и потеря полезного сигнала при усреднении."""
import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

FS=256


def moving_average(signal,window):
    # Циклическое усреднение на периодическом учебном сигнале.
    if window<1 or window%2==0 or window>len(signal): raise ValueError('Нужно нечётное окно')
    return sum(np.roll(signal,k) for k in range(-(window//2),window//2+1))/window


def rmse(a,b):
    return float(np.sqrt(np.mean((a-b)**2)))


if __name__=='__main__':
    out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
    t=np.arange(FS)/FS;clean=np.sin(2*np.pi*5*t)+.5*np.sin(2*np.pi*23*t)
    noisy=clean+.8*np.random.default_rng(42).normal(size=FS)
    rows=[]
    for w in range(1,42,2):
        rows.append((w,rmse(moving_average(noisy,w),clean),rmse(moving_average(clean,w),clean)))
    best=min(rows,key=lambda r:r[1]); print('Лучшее окно на данном сигнале:',best)
    with (out/'filter.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['window','rmse_noisy','distortion_clean']);w.writerows(rows)
    x,a,b=zip(*rows);plt.plot(x,a,'o-',label='Ошибка восстановления');plt.plot(x,b,'--',label='Искажение чистого сигнала');plt.xlabel('Окно, отсчёты');plt.ylabel('RMSE');plt.legend();plt.grid();plt.tight_layout();plt.savefig(out/'filter_tradeoff.png',dpi=150);plt.close()
    plt.plot(t,clean,label='Эталон');plt.plot(t,noisy,alpha=.35,label='С шумом');plt.plot(t,moving_average(noisy,best[0]),label='Фильтр');plt.xlim(0,.5);plt.legend();plt.tight_layout();plt.savefig(out/'filter_signal.png',dpi=150);plt.close()
