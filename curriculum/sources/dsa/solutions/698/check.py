import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 7)
    return ([rng.randint(1, 6) for _ in range(n)], rng.randint(1, min(n, 3)))


def big():
    import random
    r = random.Random(698)
    hard = [r.randint(1, 10 ** 4) for _ in range(16)]
    return [(hard, 4), ([10 ** 4] * 15 + [9999], 4), ([1] * 16, 8)]


run(__file__, method="canPartitionKSubsets", gen=gen, edge=[([1], 1), ([1, 2, 3, 4], 3), ([5, 5], 2)], big=big, limit=3.0)
