import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def graph(rng, n, m, wmax):
    edges = {}
    for _ in range(m):
        u, v = rng.randint(1, n), rng.randint(1, n)
        if u != v:
            edges[(u, v)] = rng.randint(0, wmax)
    return [[u, v, w] for (u, v), w in edges.items()]


def gen(rng):
    n = rng.randint(1, 6)
    return (graph(rng, n, rng.randint(0, 14), 5), n, rng.randint(1, n))


EDGE = [([], 1, 1), ([[1, 2, 1]], 2, 2), ([[1, 2, 0], [2, 3, 0]], 3, 1), ([[1, 2, 5], [1, 3, 1], [3, 2, 1]], 3, 1)]


def big():
    import random
    r = random.Random(743)
    dense = [[u, v, r.randint(0, 100)] for u in range(1, 101) for v in range(1, 101) if u != v][:6000]
    chain = [[i, i + 1, 100] for i in range(1, 100)]
    return [(graph(r, 100, 6000, 100), 100, 1), (dense, 100, 1), (chain, 100, 1)]


run(__file__, method="networkDelayTime", gen=gen, edge=EDGE, big=big)
