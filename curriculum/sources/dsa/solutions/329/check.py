import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 4), rng.randint(1, 4)
    return ([[rng.randint(0, 6) for _ in range(n)] for _ in range(m)],)


def big():
    import random
    r = random.Random(329)
    snake = [[0] * 200 for _ in range(200)]
    v = 0
    for i in range(200):                       # boustrophedon: one increasing path through all 40000 cells
        cols = range(200) if i % 2 == 0 else range(199, -1, -1)
        for j in cols:
            snake[i][j] = v
            v += 1
    rand = [[r.randint(0, 2 ** 31 - 1) for _ in range(200)] for _ in range(200)]
    return [(snake,), (rand,)]


run(__file__, method="longestIncreasingPath", gen=gen, edge=[([[1]],), ([[1, 1], [1, 1]],), ([[1, 2], [4, 3]],)], big=big, limit=2.0)
