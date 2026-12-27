import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    c = [rng.randint(1, 12) for _ in range(rng.randint(1, 6))]
    return (c, rng.randint(1, sum(c) + 3))


EDGE = [([1], 1), ([2, 5], 11), ([10 ** 7], 1), ([1, 1, 1], 10 ** 12), ([10 ** 7], 10 ** 7), ([3, 3], 2)]


def big():
    import random
    r = random.Random(409)
    c = [r.randint(1, 10 ** 7) for _ in range(10 ** 5)]
    return [(c, 10 ** 5), (c, 1), (c, 10 ** 12), ([10 ** 7] * 10 ** 5, 10 ** 12)]


run(__file__, method="maximumCandies", gen=gen, edge=EDGE, big=big)
