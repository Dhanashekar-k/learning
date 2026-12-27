import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def instance(rng, n):
    edges = set()
    labels = list(range(1, n + 1))
    rng.shuffle(labels)
    for v in range(1, n):
        u = rng.randrange(v)
        a, b = labels[u], labels[v]
        edges.add((min(a, b), max(a, b)))
    while True:
        a, b = rng.sample(range(1, n + 1), 2)
        e = (min(a, b), max(a, b))
        if e not in edges:
            edges.add(e)
            break
    out = [list(e) for e in edges]
    rng.shuffle(out)
    return out


def gen(rng):
    return (instance(rng, rng.randint(3, 9)),)


EDGE = [([[1, 2], [1, 3], [2, 3]],), ([[1, 2], [2, 3], [1, 3]],), ([[2, 3], [1, 2], [1, 3]],)]


def big():
    import random
    r = random.Random(684)
    chain = [[i, i + 1] for i in range(1, 1000)] + [[1, 1000]]
    return [(instance(r, 1000),), (chain,)]


run(__file__, method="findRedundantConnection", gen=gen, edge=EDGE, big=big)
