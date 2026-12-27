import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def graph(rng, n, m, wmax):
    s = {}
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            s[(min(a, b), max(a, b))] = rng.randint(1, wmax)
    return [[a, b, w] for (a, b), w in s.items()] or [[0, 1, rng.randint(1, wmax)]]


def gen(rng):
    n = rng.randint(2, 7)
    return (n, graph(rng, n, rng.randint(1, 2 * n), 9), rng.randint(1, 12))


def big():
    import random
    r = random.Random(1334)
    full = [[i, j, r.randint(1, 10 ** 4)] for i in range(100) for j in range(i + 1, 100)]
    return [(100, full, 10 ** 4), (100, graph(r, 100, 300, 100), 500)]


run(__file__, method="findTheCity", gen=gen, edge=[(2, [[0, 1, 5]], 1), (3, [[0, 1, 1]], 1), (3, [[0, 1, 1], [1, 2, 1]], 1)], big=big)
