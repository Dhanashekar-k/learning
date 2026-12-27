import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def dag(rng, n, m):
    perm = list(range(n))
    rng.shuffle(perm)
    s = set()
    for _ in range(m):
        a, b = rng.randrange(n), rng.randrange(n)
        if a < b:
            s.add((perm[a], perm[b]))
    return [list(e) for e in s]


def gen(rng):
    n = rng.randint(2, 8)
    return (n, dag(rng, n, rng.randint(1, 2 * n)))


def big():
    import random
    r = random.Random(1557)
    return [(10 ** 5, dag(r, 10 ** 5, 10 ** 5)), (10 ** 5, [[i, i + 1] for i in range(10 ** 5 - 1)])]


run(__file__, method="findSmallestSetOfVertices", gen=gen, edge=[(2, [[0, 1]]), (3, [[0, 1]]), (4, [[1, 0], [2, 0], [3, 0]])],
    big=big, norm=sorted)
