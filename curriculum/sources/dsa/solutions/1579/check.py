import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 4)
    edges = []
    for _ in range(rng.randint(0, 9)):
        if n > 1:
            u, v = rng.sample(range(1, n + 1), 2)
            edges.append([rng.randint(1, 3), u, v])
    return (n, edges)


def big():
    import random
    r = random.Random(1579)
    n = 10 ** 5
    edges = [[3, i, i + 1] for i in range(1, n, 2)] + [[r.randint(1, 3), r.randint(1, n), r.randint(1, n)] for _ in range(n // 2)]
    edges = [e for e in edges if e[1] != e[2]]
    return [(n, edges)]


run(__file__, method="maxNumEdgesToRemove", gen=gen, edge=[(1, []), (2, [[1, 1, 2]])], big=big)
