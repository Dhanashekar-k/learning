import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 4)
    hi = rng.choice([1, 2, 3])
    return ([[rng.randint(1, hi) for _ in range(n)] for _ in range(n)],)


EDGE = [([[1]],), ([[1, 1], [1, 1]],), ([[1, 2], [3, 4]],), ([[1, 2], [2, 1]],), ([[100000, 1], [1, 100000]],),
        ([[1, 2], [1, 2]],)]


def big():
    import random
    r = random.Random(53)
    n = 200
    rand = [[r.randint(1, 10 ** 5) for _ in range(n)] for _ in range(n)]
    same = [[7] * n for _ in range(n)]
    sym = [[min(i, j) + 1 for j in range(n)] for i in range(n)]      # symmetric: every row equals its column
    return [(rand,), (same,), (sym,)]


run(__file__, method="equalPairs", gen=gen, edge=EDGE, big=big)
