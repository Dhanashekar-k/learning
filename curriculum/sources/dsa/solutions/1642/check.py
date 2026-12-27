import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 9)
    return ([rng.randint(1, 10) for _ in range(n)], rng.randint(0, 12), rng.randint(0, 3))


EDGE = [([1], 0, 0), ([1, 2], 0, 0), ([5, 4, 3], 0, 0), ([1, 10 ** 6], 10 ** 9, 0), ([1, 5, 1, 5], 0, 5)]


def big():
    import random
    r = random.Random(1642)
    n = 10 ** 5
    h = [r.randint(1, 10 ** 6) for _ in range(n)]
    return [(h, 10 ** 9, 1000), (h, 0, n), (h, 10 ** 9, 0), (list(range(1, n + 1)), n // 2, n // 4)]


run(__file__, method="furthestBuilding", gen=gen, edge=EDGE, big=big)
