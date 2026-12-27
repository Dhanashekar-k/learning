import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    V = rng.randint(1, 5)
    edges = [[i, rng.randrange(i), rng.randint(1, 9)] for i in range(1, V)]
    for _ in range(rng.randint(0, 4)):
        if V > 1:
            a, b = rng.sample(range(V), 2)
            edges.append([a, b, rng.randint(1, 9)])
    return (V, edges)


def big():
    import random
    r = random.Random(517)
    V = 1000
    edges = [[i, r.randrange(i), r.randint(1, 10 ** 4)] for i in range(1, V)] + [[r.randrange(V), r.randrange(V), r.randint(1, 10 ** 4)] for _ in range(10 ** 5)]
    edges = [e for e in edges if e[0] != e[1]]
    return [(V, edges)]


run(__file__, method="spanningTree", gen=gen, edge=[(1, []), (2, [[0, 1, 5]])], big=big)
