import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    g = [[1 if rng.random() < 0.5 else 0 for _ in range(n)] for _ in range(m)]
    g[0][0] = g[m - 1][n - 1] = 0
    return (g,)


def big():
    import random
    r = random.Random(2290)
    g = [[1 if r.random() < 0.5 else 0 for _ in range(316)] for _ in range(316)]
    g[0][0] = g[-1][-1] = 0
    return [(g,)]


run(__file__, method="minimumObstacles", gen=gen, edge=[([[0]],), ([[0, 1], [1, 0]],)], big=big, limit=3.0)
