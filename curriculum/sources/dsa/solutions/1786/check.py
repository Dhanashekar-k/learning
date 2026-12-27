import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def conn(rng, n, extra, wmax):
    pairs = {}
    for i in range(2, n + 1):
        j = rng.randint(1, i - 1)
        pairs[(j, i)] = rng.randint(1, wmax)
    for _ in range(extra):
        a, b = sorted(rng.sample(range(1, n + 1), 2))
        pairs.setdefault((a, b), rng.randint(1, wmax))
    return [[a, b, w] for (a, b), w in pairs.items()]


def gen(rng):
    n = rng.randint(2, 7)
    return (n, conn(rng, n, rng.randint(0, 6), 5))


def big():
    import random
    r = random.Random(1786)
    n = 2 * 10 ** 4
    return [(n, conn(r, n, 2 * 10 ** 4, 10 ** 5))]


run(__file__, method="countRestrictedPaths", gen=gen, edge=[(2, [[1, 2, 5]])], big=big)
