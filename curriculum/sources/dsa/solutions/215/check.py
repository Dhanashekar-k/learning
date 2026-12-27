import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(-4, 4) for _ in range(n)], rng.randint(1, n))


EDGE = [([1], 1), ([2, 2, 2], 2), ([-1, -1], 2), ([10 ** 4, -10 ** 4], 2), ([7, 6, 5, 4, 3, 2, 1], 7)]


def big():
    import random
    r = random.Random(215)
    n = 10 ** 5
    a = [r.randint(-10 ** 4, 10 ** 4) for _ in range(n)]
    return [(a, 1), (a, n), (a, n // 2), ([5] * n, 777), (list(range(n)), 3)]


run(__file__, method="findKthLargest", gen=gen, edge=EDGE, big=big)
