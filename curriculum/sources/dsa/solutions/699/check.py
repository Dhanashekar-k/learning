import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([[rng.randint(1, 10), rng.randint(1, 4)] for _ in range(rng.randint(1, 8))],)


def big():
    import random
    r = random.Random(699)
    return [([[r.randint(1, 10 ** 8), r.randint(1, 10 ** 6)] for _ in range(1000)],), ([[1, 10 ** 6] for _ in range(1000)],)]


run(__file__, method="fallingSquares", gen=gen, edge=[([[1, 5]],), ([[100, 100], [200, 100]],), ([[1, 2], [3, 2], [2, 2]],)], big=big)
