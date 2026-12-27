import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def graph_for(rng, n, m, bip):
    side = [rng.randint(0, 1) for _ in range(n)]
    s = set()
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b and (not bip or side[a] != side[b]):
            s.add((min(a, b), max(a, b)))
    g = [[] for _ in range(n)]
    for a, b in s:
        g[a].append(b)
        g[b].append(a)
    for row in g:
        rng.shuffle(row)
    return g


def gen(rng):
    n = rng.randint(1, 10)
    return (graph_for(rng, n, rng.randint(0, 2 * n), rng.random() < 0.6),)


def big():
    import random
    r = random.Random(785)
    return [(graph_for(r, 100, 2000, True),), (graph_for(r, 100, 2000, False),)]


EDGE = [([[]],), ([[1], [0], [3], [2]],), ([[], [2, 3], [1, 3], [1, 2]],), ([[1], [0, 2], [1]],)]

run(__file__, method="isBipartite", gen=gen, edge=EDGE, big=big)
