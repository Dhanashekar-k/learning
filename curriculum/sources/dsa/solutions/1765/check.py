import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    g = [[1 if rng.random() < 0.2 else 0 for _ in range(n)] for _ in range(m)]
    g[rng.randrange(m)][rng.randrange(n)] = 1
    return (g,)


def big():
    n = 1000
    one = [[0] * n for _ in range(n)]
    one[0][0] = 1
    import random
    r = random.Random(1765)
    many = [[1 if r.random() < 0.001 else 0 for _ in range(n)] for _ in range(n)]
    many[500][500] = 1
    return [(one,), (many,)]


run(__file__, method="highestPeak", gen=gen, edge=[([[1]],), ([[1, 1], [1, 1]],), ([[1, 0, 0, 0, 0]],)], big=big, limit=3.0)
