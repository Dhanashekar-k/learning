import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-5, 5) for _ in range(rng.randint(1, 14))], rng.randint(-3, 3))


def big():
    import random
    r = random.Random(1218)
    n = 10 ** 5
    return [([r.randint(-10 ** 4, 10 ** 4) for _ in range(n)], 3), ([i % 20001 - 10 ** 4 for i in range(n)], 1),
            ([7] * n, 0)]


run(__file__, method="longestSubsequence", gen=gen, edge=[([3], 5), ([2, 2, 2], 0), ([5, 3, 1], -2)], big=big)
