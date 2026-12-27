import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def make(rng, m, n):
    M = [[0] * n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            M[i][j] = max(M[i - 1][j] if i else 0, M[i][j - 1] if j else 0) + rng.randint(0, 3)
    return M


def gen(rng):
    M = make(rng, rng.randint(1, 5), rng.randint(1, 5))
    return (M, rng.randint(-1, M[-1][-1] + 1))


def big():
    import random
    r = random.Random(240)
    M = make(r, 300, 300)
    return [(M, M[-1][0] + 1), (M, -5)]


run(__file__, method="searchMatrix", gen=gen, edge=[([[5]], 5), ([[1, 2, 3]], 0)], big=big)
