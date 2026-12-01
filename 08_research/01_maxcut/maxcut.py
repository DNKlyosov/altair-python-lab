"""Взвешенный MaxCut: точный поиск, локальный поиск и QAOA p=1."""
from itertools import product
import numpy as np

N = 6
EDGES = ((0,1,5),(0,2,5),(0,3,5),(0,4,1),(1,2,5),(1,3,4),
         (1,4,5),(1,5,2),(2,3,2),(2,5,1),(3,5,5),(4,5,1))


def cut(bits, edges=EDGES):
    return sum(w for i,j,w in edges if bits[i] != bits[j])


def exact(n=N, edges=EDGES):
    return max((cut(bits, edges), bits) for bits in product((0,1), repeat=n))


def local(start, edges=EDGES):
    """В каждой итерации меняется один бит с наибольшим улучшением."""
    bits = tuple(start)
    history = [cut(bits, edges)]
    while True:
        neighbors = [bits[:i]+(1-bits[i],)+bits[i+1:] for i in range(len(bits))]
        scores = [cut(x, edges) for x in neighbors]
        best = max(scores)
        if best <= history[-1]:
            return history[-1], bits, history
        bits = neighbors[scores.index(best)]
        history.append(best)


def landscape(n=N, edges=EDGES):
    states = np.array(list(product((0,1), repeat=n)), dtype=int)
    costs = np.array([cut(bits, edges) for bits in states], dtype=float)
    return states, costs


def qaoa_p1(gamma, beta, costs, n=N):
    """|+>^n -> exp(-i gamma C) -> exp(-i beta sum X).\n    Порядок индексов: q0 — старший бит. Возвращает вероятности, не shots."""
    if n < 1 or len(costs) != 2**n:
        raise ValueError('Размер спектра не соответствует числу кубитов')
    psi = np.exp(-1j*gamma*np.asarray(costs))/np.sqrt(2**n)
    mix = np.array([[np.cos(beta), -1j*np.sin(beta)],
                    [-1j*np.sin(beta), np.cos(beta)]])
    tensor = psi.reshape((2,)*n)
    for qubit in range(n):
        tensor = np.moveaxis(tensor, qubit, 0)
        tensor = np.tensordot(mix, tensor, axes=1)
        tensor = np.moveaxis(tensor, 0, qubit)
    return np.abs(tensor.reshape(-1))**2


def sweep(costs, n=N, steps=61):
    """Сеточный поиск параметров по математическому ожиданию C."""
    if steps < 2:
        raise ValueError('Нужно не менее двух точек на ось')
    gammas = np.linspace(0, 2*np.pi, steps, endpoint=False)
    betas = np.linspace(0, np.pi, steps, endpoint=False)
    values = np.empty((steps,steps))
    for i,beta in enumerate(betas):
        for j,gamma in enumerate(gammas):
            values[i,j] = qaoa_p1(gamma,beta,costs,n) @ costs
    i,j = np.unravel_index(values.argmax(), values.shape)
    return gammas, betas, values, float(gammas[j]), float(betas[i])
