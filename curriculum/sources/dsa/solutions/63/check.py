import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    return ([[1 if rng.random() < 0.2 else 0 for _ in range(n)] for _ in range(m)],)


def big():
    import random
    r = random.Random(63)
    g = [[1 if r.random() < 0.05 else 0 for _ in range(100)] for _ in range(100)]
    g[0][0] = g[99][99] = 0
    return [(g,)]


run(__file__, method="uniquePathsWithObstacles", gen=gen, edge=[([[1]],), ([[0]],)], big=big)
