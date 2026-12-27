import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    V, edges = args
    if sorted(out) != list(range(V)):
        return False
    pos = {v: i for i, v in enumerate(out)}
    return all(pos[a] < pos[b] for a, b in edges)


def dag(rng, V, m):
    perm = list(range(V))
    rng.shuffle(perm)
    edges = set()
    for _ in range(m):
        i, j = sorted(rng.sample(range(V), 2)) if V > 1 else (0, 0)
        if i != j:
            edges.add((perm[i], perm[j]))
    return [list(e) for e in edges]


def gen(rng):
    V = rng.randint(1, 7)
    return (V, dag(rng, V, rng.randint(0, 10)))


def big():
    import random
    r = random.Random(502)
    V = 10 ** 5
    return [(V, dag(r, V, 2 * 10 ** 5)), (V, [[i, i + 1] for i in range(V - 1)])]


run(__file__, method="topoSort", gen=gen, edge=[(1, []), (3, [])], big=big, validate=valid)
