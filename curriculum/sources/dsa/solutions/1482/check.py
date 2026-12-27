import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 9)
    return ([rng.randint(1, 12) for _ in range(n)], rng.randint(1, 4), rng.randint(1, 3))


EDGE = [([1], 1, 1), ([1], 2, 1), ([5, 5], 1, 2), ([10 ** 9, 10 ** 9], 1, 1), ([1, 10, 3, 10, 2], 3, 2), ([3, 1, 3], 10 ** 6, 1)]


def big():
    import random
    r = random.Random(349)
    n = 10 ** 5
    b = [r.randint(1, 10 ** 9) for _ in range(n)]
    return [(b, 1000, 50), (b, 1, n), (b, n, 1), (b, 10 ** 6, 10 ** 5)]


run(__file__, method="minDays", gen=gen, edge=EDGE, big=big)
