import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 9)
    nums = [rng.randint(1, 5) for _ in range(n)]
    return (nums, rng.randint(1, sum(nums) + 3))


EDGE = [([1], 1), ([1], 2), ([5, 2, 3], 10), ([1, 1], 3), ([3, 2, 20, 1, 1, 3], 10), ([1, 1, 1], 1), ([10 ** 4] * 3, 10 ** 9)]


def big():
    import random
    r = random.Random(211)
    n = 10 ** 5
    a = [r.randint(1, 10 ** 4) for _ in range(n)]
    return [(a, sum(a[:300]) + sum(a[-200:])), (a, 10 ** 9), ([1] * n, n // 2), ([1] * n, n), (a, 1)]


run(__file__, method="minOperations", gen=gen, edge=EDGE, big=big)
