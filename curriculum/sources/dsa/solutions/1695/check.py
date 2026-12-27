import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(1, 5) for _ in range(n)],)


EDGE = [([1],), ([7, 7, 7],), ([1, 2, 3, 4],), ([1, 2, 1, 3],), ([10 ** 4, 1, 10 ** 4],), ([5, 2, 1, 2, 5, 2, 1, 2, 5],)]


def big():
    import random
    r = random.Random(149)
    n = 10 ** 5
    return [([r.randint(1, 10 ** 4) for _ in range(n)],), ([(i % 10 ** 4) + 1 for i in range(n)],), ([3] * n,)]


run(__file__, method="maximumUniqueSubarray", gen=gen, edge=EDGE, big=big)
