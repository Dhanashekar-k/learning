import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(map(tuple, out))


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.randint(0, 3) for _ in range(n)] for _ in range(m)],)


EDGE = [([[1]],), ([[2, 2], [2, 2]],), ([[1, 1], [1, 0]],), ([[0, 0, 0], [0, 9, 0], [0, 0, 0]],)]


def big():
    import random
    r = random.Random(417)
    return [([[r.randint(0, 10 ** 5) for _ in range(200)] for _ in range(200)],), ([[7] * 200 for _ in range(200)],),
            ([[i + j for j in range(200)] for i in range(200)],)]


run(__file__, method="pacificAtlantic", gen=gen, edge=EDGE, big=big, norm=norm)
