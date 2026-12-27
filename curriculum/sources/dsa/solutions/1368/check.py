import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 5), rng.randint(1, 5)
    return ([[rng.randint(1, 4) for _ in range(n)] for _ in range(m)],)


def big():
    import random
    r = random.Random(1368)
    return [([[r.randint(1, 4) for _ in range(100)] for _ in range(100)],), ([[2] * 100 for _ in range(100)],)]


run(__file__, method="minCost", gen=gen, edge=[([[4]],), ([[1, 2], [4, 3]],), ([[2, 2, 2], [2, 2, 2]],)], big=big)
