import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    w = [rng.randint(1, 9) for _ in range(n)]
    return (w, rng.randint(1, n))


EDGE = [([10], 1), ([1, 1, 1, 1], 4), ([5, 5, 5], 1), ([500, 1, 500], 2), ([1, 2, 3, 1, 1], 4)]


def big():
    import random
    r = random.Random(271)
    n = 5 * 10 ** 4
    w = [r.randint(1, 500) for _ in range(n)]
    return [(w, 1), (w, n), (w, 37)]


run(__file__, method="shipWithinDays", gen=gen, edge=EDGE, big=big)
