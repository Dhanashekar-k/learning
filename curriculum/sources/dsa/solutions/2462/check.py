import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(1, 6) for _ in range(n)], rng.randint(1, n), rng.randint(1, n))


def big():
    import random
    r = random.Random(2462)
    n = 10 ** 5
    a = [r.randint(1, 10 ** 5) for _ in range(n)]
    return [(a, n, 1), (a, 50000, 50000), (a, n // 2, 1000)]


EDGE = [([5], 1, 1), ([3, 1, 3], 2, 1), ([10, 1, 1, 10], 2, 1), ([2, 2, 2, 2], 4, 2)]

run(__file__, method="totalCost", gen=gen, edge=EDGE, big=big)
