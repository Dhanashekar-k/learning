import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([[rng.randint(1, 9), rng.randint(1, 4)] for _ in range(rng.randint(1, 13))],)


def big():
    import random
    r = random.Random(2140)
    n = 10 ** 5
    return [([[r.randint(1, 10 ** 5), r.randint(1, 10 ** 5)] for _ in range(n)],), ([[10 ** 5, 1] for _ in range(n)],)]


run(__file__, method="mostPoints", gen=gen, edge=[([[5, 1]],), ([[1, 100], [2, 1], [3, 1]],)], big=big)
