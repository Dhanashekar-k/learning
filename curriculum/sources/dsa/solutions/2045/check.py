import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def connected(rng, n, extra):
    s = set()
    for v in range(2, n + 1):
        u = rng.randint(1, v - 1)
        s.add((u, v))
    for _ in range(extra):
        a, b = rng.randint(1, n), rng.randint(1, n)
        if a != b:
            s.add((min(a, b), max(a, b)))
    return [list(e) for e in s]


def gen(rng):
    n = rng.randint(2, 7)
    return (n, connected(rng, n, rng.randint(0, n)), rng.randint(1, 5), rng.randint(1, 5))


def big():
    import random
    r = random.Random(2045)
    path = [[i, i + 1] for i in range(1, 10 ** 4)]
    return [(10 ** 4, connected(r, 10 ** 4, 10 ** 4), 1000, 1000), (10 ** 4, path, 7, 3)]


run(__file__, method="secondMinimum", gen=gen, edge=[(2, [[1, 2]], 3, 2), (3, [[1, 2], [2, 3], [1, 3]], 2, 10)], big=big)
