import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    return ([[rng.randint(0, 9) for _ in range(n)] for _ in range(m)],)


def big():
    import random
    r = random.Random(64)
    return [([[r.randint(0, 200) for _ in range(200)] for _ in range(200)],)]


run(__file__, method="minPathSum", gen=gen, edge=[([[5]],), ([[1, 2, 3]],), ([[1], [2], [3]],)], big=big)
