import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    p = rng.random()
    nums = [1 if rng.random() < p else 0 for _ in range(n)]
    return (nums, rng.randint(0, n))


EDGE = [([0], 0), ([0], 1), ([1], 0), ([0, 0, 0], 0), ([1, 1, 1], 0), ([1, 0, 1], 1), ([0, 1, 0, 1, 0], 5)]


def big():
    import random
    r = random.Random(103)
    n = 10 ** 5
    a = [r.randint(0, 1) for _ in range(n)]
    return [(a, 0), (a, 1000), ([0] * n, 0), ([0] * n, n), ([1, 0] * (n // 2), n // 3)]


run(__file__, method="longestOnes", gen=gen, edge=EDGE, big=big)
