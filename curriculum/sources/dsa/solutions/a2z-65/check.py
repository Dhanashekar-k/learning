import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    mat = args[0]
    m, n = len(mat), len(mat[0])
    i, j = out
    def at(a, b):
        return mat[a][b] if 0 <= a < m and 0 <= b < n else -1
    if not (0 <= i < m and 0 <= j < n):
        return False
    v = mat[i][j]
    return v > at(i - 1, j) and v > at(i + 1, j) and v > at(i, j - 1) and v > at(i, j + 1)


def make(rng, m, n):
    vals = rng.sample(range(1, 10 * m * n + 1), m * n)
    return ([vals[i * n:(i + 1) * n] for i in range(m)],)


def gen(rng):
    return make(rng, rng.randint(1, 5), rng.randint(1, 5))


def big():
    import random
    return [make(random.Random(1901), 500, 500)]


run(__file__, method="findPeakGrid", gen=gen, edge=[([[7]],), ([[1, 2, 3]],)], big=big, validate=valid)
