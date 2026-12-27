import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    p = rng.random() * 0.5
    return ([[1 if rng.random() < p else 0 for _ in range(n)] for _ in range(n)],)


EDGE = [([[0]],), ([[1]],), ([[0, 0], [0, 1]],), ([[0, 1], [1, 0]],), ([[0] * 6 for _ in range(6)],)]


def big():
    import random
    r = random.Random(1091)
    open_grid = [[0] * 100 for _ in range(100)]
    rnd = [[1 if r.random() < 0.3 else 0 for _ in range(100)] for _ in range(100)]
    rnd[0][0] = rnd[99][99] = 0
    walls = [[1 if (i % 4 == 1 and j != 99) or (i % 4 == 3 and j != 0) else 0 for j in range(100)] for i in range(100)]
    return [(open_grid,), (rnd,), (walls,)]


run(__file__, method="shortestPathBinaryMatrix", gen=gen, edge=EDGE, big=big)
