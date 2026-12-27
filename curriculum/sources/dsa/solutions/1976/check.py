import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def connected(rng, n, extra, wmax):
    s = {}
    for v in range(1, n):
        u = rng.randrange(v)
        s[(u, v)] = rng.randint(1, wmax)
    for _ in range(extra):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            s[(min(a, b), max(a, b))] = rng.randint(1, wmax)
    return [[a, b, w] for (a, b), w in s.items()]


def gen(rng):
    n = rng.randint(1, 7)
    return (n, connected(rng, n, rng.randint(0, n), 3))


def big():
    import random
    r = random.Random(1976)
    full = [[i, j, 1] for i in range(200) for j in range(i + 1, 200)]
    return [(200, full), (200, connected(r, 200, 5000, 10 ** 9)), (200, connected(r, 200, 5000, 2))]


run(__file__, method="countPaths", gen=gen, edge=[(1, []), (2, [[1, 0, 10]]), (3, [[0, 1, 1], [1, 2, 1], [0, 2, 2]])], big=big)
