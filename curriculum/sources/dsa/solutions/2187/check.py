import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 5)
    return ([rng.randint(1, 8) for _ in range(n)], rng.randint(1, 25))


EDGE = [([2], 1), ([1], 1), ([3, 3, 3], 3), ([1, 2, 3], 5), ([7], 3)]


def big():
    import random
    r = random.Random(277)
    n = 10 ** 5
    t = [r.randint(1, 10 ** 7) for _ in range(n)]
    return [(t, 10 ** 7), ([10 ** 7] * n, 10 ** 7), ([1] + [10 ** 7] * (n - 1), 10 ** 7)]


run(__file__, method="minimumTime", gen=gen, edge=EDGE, big=big)
