import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    nums = [rng.randint(1, 6) for _ in range(n)]
    return (nums, rng.randint(1, n))


EDGE = [([1], 1), ([2], 1), ([2, 4, 6], 1), ([1, 1, 1], 1), ([1, 1, 1], 3), ([10 ** 5, 99999, 10 ** 5], 1)]


def big():
    import random
    r = random.Random(257)
    n = 5 * 10 ** 4
    a = [r.randint(1, 10 ** 5) for _ in range(n)]
    return [(a, 1), (a, 100), ([2] * (n // 2) + [1] + [2] * (n // 2 - 1), 1), ([1] * n, n // 2)]


run(__file__, method="numberOfSubarrays", gen=gen, edge=EDGE, big=big)
