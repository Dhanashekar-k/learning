import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def dag(rng, V, m, wmax):
    perm = list(range(V))
    rng.shuffle(perm)
    out = []
    for _ in range(m):
        if V < 2:
            break
        i, j = sorted(rng.sample(range(V), 2))
        out.append([perm[i], perm[j], rng.randint(1, wmax)])
    return out


def gen(rng):
    V = rng.randint(1, 7)
    edges = dag(rng, V, rng.randint(0, 10), 9)
    return (V, len(edges), edges)


def big():
    import random
    r = random.Random(507)
    V = 10 ** 5
    edges = [[i, i + 1, r.randint(1, 100)] for i in range(V - 1)] + [[i, min(V - 1, i + r.randint(2, 50)), r.randint(1, 10 ** 4)] for i in range(V - 1)]
    return [(V, len(edges), edges)]


run(__file__, method="shortestPath", gen=gen, edge=[(1, 0, []), (3, 1, [[1, 2, 5]])], big=big)
