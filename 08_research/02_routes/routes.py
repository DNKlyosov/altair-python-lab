"""Симметричная евклидова задача коммивояжёра; все маршруты замкнуты."""
from itertools import permutations
from math import hypot, exp
from random import Random


def points(n, seed):
    if n < 3:
        raise ValueError('Нужно не менее трёх точек')
    rng = Random(seed)
    return [(rng.random(), rng.random()) for _ in range(n)]


def distances(coords):
    return [[hypot(x-u, y-v) for u, v in coords] for x, y in coords]


def length(route, d):
    return sum(d[a][b] for a, b in zip(route, route[1:]+route[:1]))


def exact(d):
    """Фиксируем начало и исключаем обратные копии маршрутов."""
    n = len(d)
    if not 3 <= n <= 9:
        raise ValueError('Полный перебор предназначен для 3–9 точек')
    candidates = ((0,)+tail for tail in permutations(range(1, n))
                  if tail[0] < tail[-1])
    return min(candidates, key=lambda route: length(route, d))


def nearest(d):
    route = [0]
    remaining = set(range(1, len(d)))
    while remaining:
        nxt = min(remaining, key=lambda j: (d[route[-1]][j], j))
        route.append(nxt)
        remaining.remove(nxt)
    return tuple(route)


def two_opt(d, start=None):
    """Первое строгое улучшение; разворот участка между двумя рёбрами."""
    route = list(nearest(d) if start is None else start)
    while True:
        changed = False
        for i in range(1, len(route)-1):
            for j in range(i+1, len(route)):
                a,b,c,e = route[i-1],route[i],route[j],route[(j+1)%len(route)]
                delta = d[a][c]+d[b][e]-d[a][b]-d[c][e]
                if delta < -1e-12:
                    route[i:j+1] = reversed(route[i:j+1])
                    changed = True
                    break
            if changed:
                break
        if not changed:
            return tuple(route)


def anneal(d, seed, steps=2000):
    """Имитация отжига: иногда принимаем ухудшения, храним лучшее решение."""
    if steps < 1:
        raise ValueError('steps должен быть положительным')
    rng = Random(seed)
    route = nearest(d)
    value = length(route,d)
    best,best_value = route,value
    for k in range(steps):
        i,j = sorted(rng.sample(range(1,len(d)),2))
        candidate = route[:i]+route[i:j+1][::-1]+route[j+1:]
        v = length(candidate,d)
        t = 0.2 * (0.001/0.2)**(k/max(1,steps-1))
        if v <= value or rng.random() < exp((value-v)/t):
            route,value = candidate,v
            if v < best_value:
                best,best_value = route,value
    return best
