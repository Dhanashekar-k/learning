import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(-4, 4) for _ in range(n)], rng.randint(1, n))


EDGE = [([1], 1), ([9, 8, 7, 6], 2), ([1, 2, 3, 4], 4), ([4, 4, 4, 1], 2), ([-10 ** 4, 10 ** 4], 1), ([5, 5, 5], 3)]


def big():
    import random
    r = random.Random(367)
    n = 10 ** 5
    a = [r.randint(-10 ** 4, 10 ** 4) for _ in range(n)]
    return [(a, 1000), (a, 1), (a, n), (list(range(n, 0, -1)), 50000), (list(range(n)), 3)]


run(__file__, method="maxSlidingWindow", gen=gen, edge=EDGE, big=big)
