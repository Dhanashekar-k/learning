import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 5)
    return ([[rng.randint(1, 30), rng.randint(1, 30)] for _ in range(2 * n)],)


def big():
    import random
    r = random.Random(1029)
    return [([[r.randint(1, 1000), r.randint(1, 1000)] for _ in range(100)],)]


run(__file__, method="twoCitySchedCost", gen=gen, edge=[([[1, 2], [3, 4]],), ([[5, 1], [1, 5]],), ([[7, 7], [7, 7]],)], big=big)
