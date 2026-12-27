import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(0, 6) for _ in range(n)],)


EDGE = [([5],), ([1, 1],), ([1, 2],), ([0, 10 ** 6, 0],), ([7, 3, 7, 3, 3],), ([1, 2, 3, 4, 1],)]


def big():
    import random
    r = random.Random(191)
    n = 10 ** 5
    return [(list(range(n)),), ([r.randint(0, 10 ** 6) for _ in range(n)],), (list(range(n - 1)) + [0],), ([4] * n,)]


run(__file__, method="minimumCardPickup", gen=gen, edge=EDGE, big=big)
