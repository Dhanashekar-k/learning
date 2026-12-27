import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 4), rng.randint(1, 4)
    pos = [[rng.randrange(m), rng.randrange(n)] for _ in range(rng.randint(1, 10))]
    return (m, n, pos)


def big():
    import random
    r = random.Random(305)
    cells = [[i, j] for i in range(100) for j in range(100)]
    r.shuffle(cells)
    return [(100, 100, cells)]


run(__file__, method="numIslands2", gen=gen, edge=[(1, 1, [[0, 0]]), (2, 2, [[0, 0], [0, 0]])], big=big)
