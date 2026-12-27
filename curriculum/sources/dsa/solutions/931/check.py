import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    return ([[rng.randint(-9, 9) for _ in range(n)] for _ in range(n)],)


def big():
    import random
    r = random.Random(931)
    return [([[r.randint(-100, 100) for _ in range(100)] for _ in range(100)],)]


run(__file__, method="minFallingPathSum", gen=gen, edge=[([[5]],), ([[1, 2], [3, 4]],), ([[-1, -1], [-1, -1]],)], big=big)
