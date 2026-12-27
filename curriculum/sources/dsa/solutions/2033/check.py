import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    x = rng.randint(1, 4)
    m, n = rng.randint(1, 3), rng.randint(1, 3)
    r = rng.randint(0, x - 1)
    same = rng.random() < 0.7
    grid = [[(rng.randint(0, 6) * x + (r if same else rng.randint(0, x - 1))) or x for _ in range(n)] for _ in range(m)]
    return (grid, x)


def big():
    import random
    r = random.Random(2033)
    grid = [[r.randint(0, 2499) * 4 + 3 for _ in range(316)] for _ in range(316)]
    return [(grid, 4), ([[r.randint(1, 10 ** 4) for _ in range(316)] for _ in range(316)], 1)]


run(__file__, method="minOperations", gen=gen, edge=[([[5]], 3), ([[1, 2], [3, 4]], 2), ([[2, 8]], 3)], big=big)
