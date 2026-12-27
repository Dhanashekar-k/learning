import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    p = rng.random()
    nums = [1 if rng.random() < p else 0 for _ in range(n)]
    return (nums, rng.randint(0, n))


EDGE = [([1], 1), ([1], 0), ([0], 0), ([0], 1), ([0, 0, 0, 0, 0], 0), ([1, 1, 1], 4), ([0, 1, 0], 1), ([1, 0, 1, 0, 1], 0)]


def big():
    import random
    r = random.Random(199)
    n = 3 * 10 ** 4
    a = [r.randint(0, 1) for _ in range(n)]
    return [(a, 0), (a, 100), ([0] * n, 0), ([1] * n, n // 2), ([0] * (n // 2) + [1] + [0] * (n // 2 - 1), 1)]


run(__file__, method="numSubarraysWithSum", gen=gen, edge=EDGE, big=big)
