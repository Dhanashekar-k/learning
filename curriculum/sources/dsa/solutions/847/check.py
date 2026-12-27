import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def connected(rng, n, extra):
    s = set()
    for v in range(1, n):
        s.add((rng.randrange(v), v))
    for _ in range(extra):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            s.add((min(a, b), max(a, b)))
    g = [[] for _ in range(n)]
    for a, b in s:
        g[a].append(b)
        g[b].append(a)
    return g


def gen(rng):
    n = rng.randint(1, 6)
    return (connected(rng, n, rng.randint(0, n)),)


def big():
    import random
    r = random.Random(847)
    path = [[1]] + [[i - 1, i + 1] for i in range(1, 11)] + [[10]]
    return [(connected(r, 12, 0),), (connected(r, 12, 40),), (path,)]


run(__file__, method="shortestPathLength", gen=gen, edge=[([[]],), ([[1], [0]],), ([[1, 2, 3], [0], [0], [0]],)], big=big)
