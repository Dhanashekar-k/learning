import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    return ([rng.randint(1, 6) for _ in range(n)], rng.randint(1, 4))


EDGE = [([7], 5), ([1, 100], 99), ([100, 1], 99), ([1, 1, 1], 1), ([5, 5, 6, 6], 1), ([1, 2, 3, 4, 5], 1)]


def big():
    import random
    r = random.Random(37)
    return [([r.randint(1, 100) for _ in range(200)], 1), ([1, 100] * 100, 99), ([50] * 200, 1)]


run(__file__, method="countKDifference", gen=gen, edge=EDGE, big=big)
