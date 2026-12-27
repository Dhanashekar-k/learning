import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 7)
    m = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.3:
                m[i][j] = m[j][i] = 1
    return (m,)


def big():
    import random
    r = random.Random(528)
    n = 500
    m = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    for _ in range(600):
        i, j = r.randrange(n), r.randrange(n)
        m[i][j] = m[j][i] = 1
    return [(m,)]


run(__file__, method="numProvinces", gen=gen, edge=[([[1]],), ([[1, 1], [1, 1]],)], big=big)
